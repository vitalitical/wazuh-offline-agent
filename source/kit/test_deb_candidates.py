"""Probe unchanged Ubuntu DEBs on additional amd64 images. Run only in a disposable Docker lab."""
import argparse
import concurrent.futures
import getpass
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import threading
import matrix

ROOT = Path(__file__).resolve().parent
TARGETS = {
    "deb11": ("debian", 11, 20, "debian:bullseye"),
    "deb12": ("debian", 12, 22, "debian:bookworm"),
    "deb13": ("debian", 13, 24, "debian:trixie"),
    "mint20": ("linuxmint", 20, 20, None),
    "mint21": ("linuxmint", 21, 22, None),
    "mint22": ("linuxmint", 22, 24, None),
}
BUNDLE = "abd243caf6383c70badf78859a28956bfed230cb332eb4c4f9b249327f6adec6"
INSTALLERS = {"f457fff176a132072dfe22f7d415d01510353b09aef3481d019a340fa9d3e1ab",
              "657e08b0004d3cc1f778522df745f8430e1a201c170a32636268829707cbfe1f"}
UPSTREAM = "af1dd6e83350ecdb3e9c26a6467e3cc701766bf5519f63b3f213148dd5e8e89d"
STOCK_NAME = "wazuh-agent_4.14.11-1_amd64.deb"
local = threading.local()
upstream_mode = False

def log(*parts):
    key = getattr(local, "key", "setup")
    line = " ".join(map(str, parts))
    with (matrix.LOG / (key + ".log")).open("a") as stream:
        print(line, file=stream)
    print(key, line, flush=True)

def check_os(container, target):
    expected, major, ubuntu, _ = TARGETS[target]
    actual = matrix.sh(container, '. /etc/os-release; echo "$ID $VERSION_ID"').strip().split()
    if len(actual)!=2 or actual[0]!=expected or actual[1].split(".")[0]!=str(major):
        raise matrix.Blocked(f"Image identity mismatch: {actual}")
    mapped=matrix.x(container,"bash","/kit/install.sh","--map",*actual)
    expected_package = STOCK_NAME if upstream_mode else f"wazuh-agent-4.14.11-ubuntu-{ubuntu}.04-amd64.deb"
    if mapped.strip() != "PACKAGE: " + expected_package:
        raise ValueError("Unexpected package: "+mapped)
    log("OS:", *actual, mapped.strip())
    # Read the image baseline before any package management operation.
    log(matrix.sh(container, 'for p in libc6 debconf passwd procps zlib1g libzstd1; do dpkg-query -W "$p" 2>/dev/null || echo "absent $p"; done'))

def sha(file):
    with file.open("rb") as stream:
        h=hashlib.sha256()
        for chunk in iter(lambda:stream.read(1048576),b""):
            h.update(chunk)
        return h.hexdigest()

def probe(target, live):
    local.key=target+("-e2e" if live else "-offline")
    try:
        matrix.test(target,live)
    except matrix.Blocked as e:
        log("BLOCKED",e)
        return "BLOCKED"
    except Exception as e:
        log("FAIL",e)
        return "FAIL"
    return "PASS"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=["prepare","offline","all"])
    parser.add_argument("targets",nargs="+",choices=TARGETS)
    parser.add_argument("--dist",type=Path)
    parser.add_argument("--upstream-deb",type=Path,help="Probe the original upstream DEB instead of the hybrid DEB")
    parser.add_argument("--jobs",type=int,default=2)
    args=parser.parse_args()
    if args.jobs<1: parser.error("--jobs must be positive")
    targets=list(dict.fromkeys(args.targets))
    for t in targets:
        ref=os.getenv(t.upper()+"_IMAGE", TARGETS[t][3])
        if not ref: parser.error("Set "+t.upper()+"_IMAGE to a clean local amd64 image")
        matrix.IMAGES[t]=ref
    if args.mode=="prepare":
        def prepare(t):
            try: matrix.local_image(matrix.IMAGES[t])
            except matrix.Blocked:
                return subprocess.run(["docker","pull","--platform","linux/amd64",matrix.IMAGES[t]]).returncode
            return 0
        with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
            return int(any(list(pool.map(prepare,targets))))
    if not args.dist: parser.error("--dist is required")
    matrix.LOG=Path.cwd()/"deb-test-logs"/matrix.RUN
    matrix.LOG.mkdir(mode=0o700,parents=True)
    matrix.log=log
    matrix.oscheck=check_os
    matrix.docker("info","--format","{{.ServerVersion}}")
    global upstream_mode
    upstream_mode = args.upstream_deb is not None
    results={}
    with tempfile.TemporaryDirectory(dir=matrix.LOG) as scratch:
        matrix.DIST=Path(scratch)
        bundle=matrix.DIST/"agents.bin"
        shutil.copyfile(args.dist/"agents.bin",bundle)
        stock=args.dist/"install.sh"
        if sha(bundle)!=BUNDLE or sha(stock) not in INSTALLERS: raise ValueError("Unexpected release files")
        text=stock.read_text()
        marker='    *) fail "Unsupported OS $os $ver" ;;'
        if text.count(marker)!=1:raise ValueError("Unexpected selector")
        extra=[f"    {o}:{n}|{o}:{n}.*) target=u{u} ;;" for o,n,u,_ in TARGETS.values()]
        if upstream_mode:
            shutil.copyfile(args.upstream_deb,bundle)
            if sha(bundle)!=UPSTREAM: raise ValueError("Unexpected upstream DEB")
            size=bundle.stat().st_size
            text=text.replace(BUNDLE,UPSTREAM)
            extra=[f'    {o}:{n}|{o}:{n}.*) target=stock ;;' for o,n,_,_ in TARGETS.values()]
            needle='  case "$target" in'
            if text.count(needle)!=1:raise ValueError("Unexpected package table")
            text=text.replace(needle,needle+f'\n    stock) start=0 blocks={(size+65535)//65536} size={size} sha={UPSTREAM} pkg={STOCK_NAME} ;;')
            # Delegate original control-field syntax and version checks to dpkg.
            begin=text.index('  requirements=$(dpkg-deb')
            end=text.index('  dpkg --no-act',begin)
            text=text[:begin]+text[end:]
        script=matrix.DIST/"install.sh"
        script.write_text(text.replace(marker,"\n".join(extra+[marker])))
        log("Lab selector",sha(script),"original",sha(stock),"payload",sha(bundle))
        for live in ([False,True] if args.mode=="all" else [False]):
            mode="e2e" if live else "offline"
            pending=targets if not live else [t for t in targets if results[t+"/offline"]=="PASS"]
            if live:
                results.update({t+"/e2e":"SKIPPED_OFFLINE" for t in targets if t not in pending})
                if pending:
                    try:
                        matrix.check_manager()
                        matrix.sh(matrix.M,"test -r /var/ossec/logs/alerts/alerts.json")
                        matrix.credentials=(input("API username [wazuh-wui]: ").strip() or "wazuh-wui",getpass.getpass())
                        if not matrix.syscollector(None):raise RuntimeError("API authentication")
                    except Exception as error:
                        log("Manager preflight failed",error)
                        results.update({t+"/e2e":"BLOCKED" for t in pending})
                        pending=[]
            with concurrent.futures.ThreadPoolExecutor(args.jobs) as pool:
                futures={pool.submit(probe,t,live):t for t in pending}
                for job in concurrent.futures.as_completed(futures):
                    results[futures[job]+"/"+mode]=job.result()
            (matrix.LOG/"results.json").write_text(json.dumps(results,indent=2)+"\n")
    print("SUMMARY",json.dumps(results),"LOGS",matrix.LOG)
    return int(any(v!="PASS" for v in results.values()))

if __name__=="__main__":
    os.umask(0o077)
    sys.exit(main())
