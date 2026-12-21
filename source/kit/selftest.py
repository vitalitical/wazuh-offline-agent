"""No root, no installation, synthetic data only. Run on the Mac or Linux."""
from build import build,root
from pathlib import Path
import tempfile,subprocess,os,hashlib
import matrix
def run(*args,must=True):
    env=dict(os.environ)
    r=subprocess.run(['bash',*args],env=env,text=True,capture_output=True)
    if bool(r.returncode)==must:raise ValueError((args,r.stdout,r.stderr))
    return r.stdout+r.stderr
with tempfile.TemporaryDirectory() as tmp:
    tmp=Path(tmp)
    dst=tmp/'out'
    rows=[]
    for i,row in enumerate((root/'packages.lock').read_text().splitlines()):
        name=row.split()[1]
        payload=os.urandom(65536+i*23451)
        (tmp/name).write_bytes(payload)
        rows.append((hashlib.sha256(payload).hexdigest(),name))
    build(tmp,dst,rows)
    inst=dst/'install.sh'
    run('-n',inst)
    test=dst/'extract-test.sh'
    code=inst.read_text().replace('$(uname -m)','x86_64')
    code=code[:code.index('ID= VERSION_ID=')]+'ID=$2 VERSION_ID=$3\n'+code[code.index('choose "$ID"'):]
    # macOS has shasum rather than sha256sum
    code=code.replace('sha256sum <','shasum -a 256 <')
    test.write_text(code)
    for i,(o,v) in enumerate([('ubuntu',f'{v}.04') for v in range(16,26,2)]+[('rhel',f'{v}.1') for v in range(7,11)]):
        actual=run(test,'--verify',o,v)
        assert 'INTEGRITY: PASS' in actual and rows[min(i,7)][1] in actual
    for osid, majors in [('rocky',(8,9,10)),('almalinux',(8,9,10)),('ol',(7,8,9,10)),('centos',(7,))]:
        for major in majors:
            for version in (str(major), f'{major}.1'):
                assert rows[min(major,9)-2][1] in run(test,'--verify',osid,version)
    for osid, version in [('centos','8'),('rocky','7'),('ol','11')]:
        run(inst,'--map',osid,version,must=False)
    run(inst,'--map','rhel','6.10',must=False)
    run(inst,'--map','ubuntu','26.04',must=False)
    run(inst,'--map','debian','12',must=False)
    if os.uname().sysname=='Linux':
        fake=tmp/'fake'
        fake.mkdir()
        dispatcher="""#!/bin/bash
case ${0##*/} in
  dpkg-deb)
    if [[ $3 == Package ]]; then echo wazuh-agent; else echo 'libc6 (>= 2.39), debconf, passwd, procps, zlib1g, libzstd1'; fi ;;
  dpkg-query)
    [[ $2 != wazuh-agent ]] || exit 1
    if [[ $3 == wazuh-agent ]]; then echo 'install ok installed'; else echo 'install ok installed 2.39'; fi ;;
  dpkg)
    case "$1" in --compare-versions) /usr/bin/dpkg "$@" ;; --no-act|-i) : ;; *) exit 2 ;; esac ;;
  rpm)
    case "$1" in
      -q) test -f "$MOCK/done" ;;
      -qp) echo wazuh-agent-4.14.11 ;;
      -i) [[ $2 == --test ]] ;;
      -ivh) touch "$MOCK/done" ;;
      *) exit 2 ;;
    esac ;;
  ctl)
    if [[ $1 == status ]]; then
        for d in execd agentd syscheckd logcollector modulesd; do echo "wazuh-$d is running..."; done
    fi ;;
esac
"""
        for cmd in ['dpkg','dpkg-deb','dpkg-query','rpm','ctl']:
            stub=fake/cmd
            stub.write_text(dispatcher)
            stub.chmod(0o755)
        mock=code.replace('export PATH=/usr/sbin:/usr/bin:/sbin:/bin',f'export MOCK={fake} PATH={fake}:/usr/bin:/bin').replace('$EUID','0').replace('/var/ossec/bin/wazuh-control',str(fake/'ctl')).replace('/var/ossec',str(fake/'absent')).replace('/etc/ossec-init.conf',str(fake/'absent2')).replace('/run/systemd/system',str(fake/'absent3')).replace('ID=$2 VERSION_ID=$3','ID=$2 VERSION_ID=$3; set -- "$1"')
        for osid,version in [('ubuntu','24.04'),('rhel','9')]:
            test.write_text(mock)
            assert 'START: PASS' in run(test,'192.0.2.10',osid,version)
        test.write_text(code)
        print('MOCK DEB/RPM INSTALLER: PASS')
    with (dst/'agents.bin').open('ab') as f:f.write(b'X')
    assert 'bundle SHA256' in run(test,'--verify','rhel','9',must=False)
    print('ROUTING, EXTRACTION, REJECTION AND CORRUPTION TESTS: PASS (synthetic only)')
    compile(matrix.API,'api','exec')
    matrix.sh=lambda *a,**kw:'{"agent":{"id":"034"},"rule":{"id":"554"},"syscheck":{"path":"/tmp/test"}}'
    assert matrix.event('034','554','/tmp/test') and not matrix.event('035','554','/tmp/test')
    assert not matrix.event('034','550','/tmp/test') and not matrix.event('034','554','/tmp/wrong')
    print('ALERT CORRELATION: PASS (synthetic only)')

from unittest.mock import patch
import verify_run
def process(status,output):
    return subprocess.CompletedProcess([],status,output,'')
def refused(fn,exc):
    try:fn()
    except exc:return
    raise RuntimeError('negative case unexpectedly accepted')
required=['analysisd','remoted','authd','db','apid']
def report(items):
    return 'wazuh-clusterd not running...\n'+'\n'.join('wazuh-'+d+' is running...' for d in items)
with patch.object(matrix,'log'):
    for rc in (0,1):
        with patch.object(matrix,'mgr',return_value=process(rc,report(required))):
            matrix.check_manager()
    for missing in required:
        with patch.object(matrix,'mgr',return_value=process(1,report([d for d in required if d!=missing]))):
            refused(matrix.check_manager,matrix.Blocked)
    with patch.object(matrix,'mgr',return_value=process(125,report(required))):
        refused(matrix.check_manager,matrix.Blocked)
def meta(arch):
    return process(0,'[{"Architecture":"'+arch+'","Os":"linux","Id":"fixture"}]')
with patch.object(matrix,'docker',return_value=meta('amd64')) as command:
    assert matrix.local_image('ubuntu:24.04')['Architecture']=='amd64'
    assert 'linux/amd64' in command.call_args[0]
with patch.object(matrix,'docker',side_effect=[process(1,''),meta('arm64')]):
    refused(lambda:matrix.local_image('ubuntu:24.04'),matrix.Blocked)
assert set(matrix.IMAGES)==set(verify_run.TARGETS) and len(matrix.IMAGES)==9
results=dict.fromkeys(verify_run.KEYS,'PASS')
verify_run.validate(results,{'test':'1'},{'test':'1'})
for error in ('FAIL','BLOCKED'):
    refused(lambda:verify_run.validate({**results,'u24/offline':error},{},{}),ValueError)
refused(lambda:verify_run.validate(results,{'test':'1'},{'test':'2'}),ValueError)
del results['r9/e2e']
refused(lambda:verify_run.validate(results,{},{}),ValueError)
print('MANAGER STATUS, IMAGE SELECTION AND 18-RESULT GATE: PASS (synthetic only)')

# Exercise the actual purge function, scoped to a temporary test tree.
def purge_cases():
    template=(root/'install.in').read_text()
    fn=template[template.index('purge_agent(){'):template.index('if [[ ${1:-} == --purge')]
    fn=fn.replace('/var/ossec','"$TESTROOT/ossec"').replace('/usr/libexec/wazuh-agent','"$TESTROOT/private"').replace('/run/systemd/system','"$TESTROOT/systemd"')
    fn=fn.replace('sha256sum <','shasum -a 256 <')
    stubs=r"""
set -euo pipefail
TESTROOT=$1
cd "$TESTROOT"
mode=$2
file=fake.rpm
pkg=$file
if [[ $mode == deb ]]; then pkg=fake.deb; fi
fail(){ echo "FAIL: $*" >&2; exit 1; }
rpm(){
    case $1 in
      -qp) echo identity ;;
      -q) if [[ $mode == version ]]; then echo another; else echo identity; fi ;;
      -e)
        touch erased
        case $mode in
          offline) rm ossec/etc/client.keys ;;
          different) mv ossec/etc/client.keys ossec/etc/client.keys.rpmsave; echo wrong >> ossec/etc/client.keys.rpmsave ;;
          link) mv ossec/etc/client.keys orig; ln -s ../../orig ossec/etc/client.keys.rpmsave ;;
          *) mv ossec/etc/client.keys ossec/etc/client.keys.rpmsave ;;
        esac
        rm ossec/bin/wazuh-control
        rmdir ossec/bin ;;
      *) exit 1 ;;
    esac
}
dpkg-deb(){ echo '4.14.11'; }
dpkg-query(){ echo '4.14.11'; }
dpkg(){
    [[ $1 == --purge ]] || exit 1
    rm ossec/etc/client.keys ossec/bin/wazuh-control
    rmdir ossec/etc ossec/bin ossec
}
"""
    for variant in ('deb','offline','match','old','different','link','extra','version'):
        with tempfile.TemporaryDirectory() as tmp:
            tmp=Path(tmp)
            rootdir=tmp/'ossec'
            etc=rootdir/'etc'
            etc.mkdir(parents=True)
            (rootdir/'bin').mkdir()
            ctl=rootdir/'bin/wazuh-control'
            ctl.write_text('#!/bin/sh\ntouch stopped\n')
            ctl.chmod(0o755)
            key=etc/'client.keys'
            key.write_text('dummy-secret')
            saved=etc/'client.keys.rpmsave'
            if variant=='old':saved.write_text('original')
            if variant=='extra':(etc/'unexpected').write_text('keep')
            script=tmp/'check.sh'
            script.write_text(stubs+fn+'\npurge_agent\n')
            ok=variant in ('deb','offline','match')
            response=run(script,tmp,variant,must=ok)
            assert 'dummy-secret' not in response
            if ok:assert not rootdir.exists()
            if variant in ('version','old'):assert key.exists() and not (tmp/'stopped').exists()
            if variant=='old':assert saved.read_text()=='original'
            if variant=='different':assert 'wrong' in saved.read_text()
            if variant=='link':assert saved.is_symlink() and (tmp/'orig').exists()
            if variant=='extra':assert (etc/'unexpected').read_text()=='keep'
    print('LOCAL PURGE: PASS 8/8 (synthetic only)')
purge_cases()
