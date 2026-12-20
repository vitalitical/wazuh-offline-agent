import hashlib, pathlib, sys, tempfile, shutil, os
root=pathlib.Path(__file__).resolve().parent
block=65536

def build(src, dest, rows):
    dest.mkdir(parents=True,exist_ok=True)
    if len(rows)!=8: raise ValueError('Expected eight packages')
    with tempfile.TemporaryDirectory(dir=dest) as work:
        tmp=pathlib.Path(work)
        cases=[]
        with (tmp/'agents.bin').open('wb') as out:
            for i,(digest,name) in enumerate(rows):
                raw=(src/name).read_bytes()
                if hashlib.sha256(raw).hexdigest()!=digest:
                    raise ValueError('SHA256 mismatch: '+name)
                start=out.tell()//block
                out.write(raw);out.write(bytes((-len(raw))%block))
                tag=['u16','u18','u20','u22','u24','e7','e8','e9'][i]
                cases.append(f'  {tag}) start={start} blocks={out.tell()//block-start} size={len(raw)} sha={digest} pkg={name} ;;')
                print('SHA256 PASS',name)
        bundle=hashlib.sha256((tmp/'agents.bin').read_bytes()).hexdigest()
        body=(root/'install.in').read_text().replace('#PACKAGE_TABLE','\n'.join(cases)).replace('@BUNDLE@',bundle)
        (tmp/'install.sh').write_text(body)
        (tmp/'install.sh').chmod(0o755)
        for name in ('agents.bin','install.sh'):os.replace(tmp/name,dest/name)
        print('BUNDLE SHA256',bundle)
if __name__=='__main__':
    src=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else pathlib.Path.home()/'Main/projects/wazuh-offline-agent/release'
    build(src,root/'dist',[x.split() for x in (root/'packages.lock').read_text().splitlines()])
