"""Local Docker Desktop lab only. Python 3.9+, no external modules."""
from pathlib import Path
import argparse,getpass,json,os,re,secrets,subprocess,sys,time
import verify_run
ROOT=Path(__file__).resolve().parent
DIST=ROOT/'dist'
RUN='wal'+secrets.token_hex(5)
LOG=ROOT/'logs'/RUN
M=os.getenv('MANAGER_CONTAINER','single-node-wazuh.manager-1')
CTL='/var/ossec/bin/wazuh-control'
BIN='/var/ossec/bin/'
IMAGES={f'u{i}':os.getenv(f'UBUNTU{i}_IMAGE',f'ubuntu:{i}.04') for i in range(16,26,2)}
IMAGES.update({f'r{i}':os.getenv(f'RHEL{i}_IMAGE',f'registry.access.redhat.com/ubi{i}/ubi:latest') for i in range(7,11)})
class Blocked(Exception):pass
def log(*args):
    s=' '.join(map(str,args))
    print(s,flush=True)
    with (LOG/'run.log').open('a') as f: print(s,file=f)
def docker(*args,stdin=None,timeout=180,allow=False):
    r=subprocess.run(['docker',*args],input=stdin,text=True,capture_output=True,timeout=timeout)
    if r.returncode and not allow:
        raise RuntimeError('docker '+args[0]+' rc='+str(r.returncode)+' '+(r.stdout+r.stderr)[-1400:])
    return r.stdout if not allow else r
def x(c,*args,stdin=None,**kw):
    return docker('exec',*(['-i'] if stdin is not None else []),c,*args,stdin=stdin,**kw)
def sh(c,script,*args,**kw):return x(c,'bash','-euo','pipefail','-c',script,'lab',*args,**kw)
def mgr(command,*args,**kw):return x(M,BIN+command,*args,**kw)
def wait(label,func,seconds=150):
    end=time.monotonic()+seconds
    while True:
        v=func()
        if v:return v
        if time.monotonic()>=end:raise RuntimeError(label+' timeout')
        time.sleep(3)
def aid(name,active=True):
    rows=mgr('agent_control','-l')
    for line in rows.splitlines():
        match=re.search(r'ID:\s*(\d+),\s*Name:\s*([^,]+),',line)
        if match and match[2]==name and int(match[1])>0 and (not active or line.strip().endswith(', Active')):
            return match[1]
def connected(c,name):
    return "status='connected'" in sh(c,'cat /var/ossec/var/run/wazuh-agentd.state 2>/dev/null || :') and aid(name)
def snapshot(c):
    return sh(c,r"""
export LC_ALL=C
if command -v dpkg-query >/dev/null; then
  dpkg-query -W -f='${Package} ${Architecture} ${Version} ${Status}\n' | sort
else
  rpm -qa --qf '%{NAME} %{ARCH} %{VERSION}-%{RELEASE}\n' | sort
fi
""").splitlines()
def inventory(c,base):
    data=snapshot(c)
    agents=[r for r in data if r.startswith('wazuh-agent ')]
    if len(agents)!=1 or '4.14.11' not in agents[0] or [r for r in data if r not in agents]!=base:
        raise RuntimeError('unexpected package delta '+str(sorted(set(data)^set(base))[:15]))
    log('PACKAGE INVENTORY: PASS',agents[0])
def check_libs(c):
    diff=docker('diff',c).splitlines()
    found=[r for r in diff if re.match(r'^[ACD] /(?:usr/)?lib(?:64)?/(?:[^/]+/)*[^/]*\.so(?:\.|$)|^[ACD] /etc/ld\.so\.(?:conf|preload)(?:$|[./])',r)]
    if found:raise RuntimeError('global library delta: '+str(found[:10]))
    return diff
def check_clean(c,base):
    if snapshot(c)!=base:raise RuntimeError('package inventory after removal differs')
    paths=sh(c,r"""
for f in /var/ossec /etc/ossec-init.conf /etc/ossec-init.conf.* /etc/init.d/wazuh-agent /usr/libexec/wazuh-agent /etc/systemd/system/*wazuh* /usr/lib/systemd/system/*wazuh* /lib/systemd/system/*wazuh* /etc/default/wazuh-agent /etc/sysconfig/wazuh-agent /var/run/wazuh*; do
  if [[ -e $f || -L $f ]]; then echo "$f"; fi
done
for f in /etc/passwd /etc/group; do grep -E '^(wazuh|ossec|ossecr|ossecm):' "$f" || [[ $? == 1 ]]; done
for f in /proc/[0-9]*/comm; do
  if read -r cmd < "$f" 2>/dev/null && [[ $cmd == wazuh-* ]]; then echo "$cmd"; fi
done
""")
    if paths:raise RuntimeError('residual files/accounts/processes: '+paths[:500])
def uninstall(c,base,tag):
    try:
        output=x(c,'bash','/kit/install.sh','--purge')
        log(output.strip())
        if 'LOCAL PACKAGE PURGE: PASS' not in output:raise RuntimeError('purge did not complete')
    finally:
        diff=docker('diff',c).splitlines()
        (LOG/(tag+'.diff')).write_text('\n'.join(diff)+'\n')
    check_libs(c)
    check_clean(c,base)
    remaining=[l for l in diff if l.startswith('A ') and re.search('wazuh|ossec',l,re.I)]
    if remaining:raise RuntimeError('additional residue '+str(remaining[:15]))
    log('CLEAN REMOVAL: PASS')
# Credentials are sent only via stdin to the manager container's own loopback API.
API="""
import sys, json, http.client, ssl, base64
u,p,agent=json.load(sys.stdin)
def get(path,auth,method='GET'):
    ctx=ssl.create_default_context(cafile='/var/ossec/api/configuration/ssl/server.crt')
    ctx.check_hostname=False
    if hasattr(ssl,'VERIFY_X509_PARTIAL_CHAIN'):ctx.verify_flags |= ssl.VERIFY_X509_PARTIAL_CHAIN
    if hasattr(ssl,'VERIFY_X509_STRICT'):ctx.verify_flags &= ~ssl.VERIFY_X509_STRICT
    h=http.client.HTTPSConnection('127.0.0.1',55000,timeout=6,context=ctx)
    h.request(method,path,headers={'Authorization':auth})
    r=h.getresponse()
    if r.status!=200:raise RuntimeError('API HTTP '+str(r.status)+' '+path)
    return r.read()
token=get('/security/user/authenticate?raw=true','Basic '+base64.b64encode((u+':'+p).encode()).decode(),'POST').decode().strip()
if agent:
    counts={}
    for key in ['os','hardware','packages','processes']:
        path = '/syscollector/'+agent+'/'+key
        if key in ('packages','processes'):
            path += '?limit=1'
        result=json.loads(get(path,'Bearer '+token))
        d=result.get('data',{})
        counts[key]=d.get('total_affected_items',0) if not result.get('error') and d.get('affected_items') else 0
    print(json.dumps(counts))
else:print('ok')
"""
def syscollector(agent):
    raw=x(M,'/var/ossec/framework/python/bin/python3','-c',API,stdin=json.dumps([*credentials,agent]),timeout=45)
    if not agent:return raw.strip()=='ok'
    data=json.loads(raw)
    return data if len(data)==4 and min(data.values())>0 else None
def config(group,rev):
    path='/tmp/'+group
    body=f"""<agent_config>
  <localfile><location>{path}/rev{rev}.log</location><log_format>syslog</log_format></localfile>
  <syscheck><disabled>no</disabled><directories realtime="yes" check_all="yes">{path}/fim</directories></syscheck>
</agent_config>
"""
    sh(M,r"""
d=/var/ossec/etc/shared/$1
test -d "$d"
t=$(mktemp /var/ossec/etc/.wa-check.XXXXXXXX)
trap 'rm -f "$t"' EXIT
cat > "$t"
chown root:wazuh "$t"
chmod 640 "$t"
/var/ossec/bin/verify-agent-conf -f "$t"
mv -f "$t" "$d/agent.conf"
""",group,stdin=body)

def ready(c,name,g,rev,offset):
    new=sh(c,'tail -n "+$1" /var/ossec/logs/ossec.log',str(offset+1))

    target = f"/tmp/{g}/fim"

    lines = new.splitlines()

    watch = [
        i for i,line in enumerate(lines)
        if "(6016)" in line and target in line
    ]

    if not watch:
        return False

    subsequent = lines[watch[-1]+1:]

    return (
        f"Analyzing file: '/tmp/{g}/rev{rev}.log'" in new
        and any("(6009)" in line for line in subsequent)
        and any("(6012)" in line for line in subsequent)
        and connected(c,name)
    )

def event(agent,rule,marker):
    rows=sh(M,'tail -n 12000 /var/ossec/logs/alerts/alerts.json | grep -F -- "$1" || [[ $? == 1 ]]',marker)
    for row in rows.splitlines():
        try:d=json.loads(row)
        except ValueError:continue
        if d.get('agent',{}).get('id')!=agent or str(d.get('rule',{}).get('id'))!=rule:continue
        if rule=='5710' and marker in d.get('full_log',''):return True
        if rule!='5710' and d.get('syscheck',{}).get('path')==marker:return True
def monitor(c,name,agent,g,cycle):
    folder='/tmp/'+g
    sh(c,'mkdir -p "$1/fim"; touch "$1/rev1.log" "$1/rev2.log"',folder)
    for rev in ([1,2] if cycle==1 else [1]):
        offset=int(sh(c,'wc -l < /var/ossec/logs/ossec.log'))
        config(g,rev)
        if rev==1:
            mgr('agent_groups','-a','-i',agent,'-g',g,'-q')
            wait('group membership',lambda:g in mgr('agent_groups','-s','-i',agent))
        wait('agent.conf revision '+str(rev),lambda:ready(c,name,g,rev,offset),240)
        marker=g+'rev'+str(rev)
        sh(c,r"""LC_ALL=C; export LC_ALL
printf '%s %s sshd[12345]: Invalid user %s from 192.0.2.100 port 2222\n' "$(date '+%b %e %T')" "$HOSTNAME" "$1" >> "$2"
""",marker,f'{folder}/rev{rev}.log')
        wait('SSH 5710',lambda:event(agent,'5710',marker),90)
        log('GROUP + CONFIG + LOGCOLLECTOR: PASS',g,'rev',rev)
    p=folder+'/fim/'+g+'.txt'
    for cmd,rule in [('echo first > "$1"','554'),('echo second >> "$1"','550'),('rm -- "$1"','553')]:
        sh(c,cmd,p)
        wait('FIM '+rule,lambda:event(agent,rule,p),90)
        log('FIM',rule,'PASS')
    log('SYSCOLLECTOR: PASS',wait('inventory',lambda:syscollector(agent),180))
    if not connected(c,name):raise RuntimeError('disconnected')
    state=x(c,CTL,'status')
    if any('wazuh-'+d+' is running' not in state for d in ('execd','agentd','syscheckd','logcollector','modulesd')):
        raise RuntimeError('daemon missing after config update')
    sh(c,'rm -f "$1/rev1.log" "$1/rev2.log"; rmdir "$1/fim" "$1"',folder)
def cleanup_identity(name,g,created,expected):
    current=aid(name,False)
    if current:
        if expected and expected!=current:raise RuntimeError('test id changed, manual review')
        if not name.startswith(RUN+'-'):raise RuntimeError('unexpected name')
        mgr('manage_agents','-r',current,stdin='y\n')
        wait('manager removal '+name,lambda:not aid(name,False),40)
    if created:
        if not g.startswith(RUN+'-'):raise RuntimeError('unexpected group')
        members=mgr('agent_groups','-l','-g',g)
        if re.search(r'\b\d{3,}\b',members):raise RuntimeError('check test group members: '+g)
        mgr('agent_groups','-r','-g',g,'-q')
        sh(M,'test ! -e "/var/ossec/etc/shared/$1"',g)
    log('MANAGER TEST RECORD CLEANUP: PASS',name)
def oscheck(c,t):
    vals=sh(c,r"""
if [[ -r /etc/os-release ]]; then
 . /etc/os-release
 echo "$ID:$VERSION_ID"
else
 cat /etc/redhat-release
fi""").strip()
    log('OS:',vals)
    if t[0]=='u':ok=vals=='ubuntu:'+t[1:]+'.04'
    else:ok=re.match(r'^(rhel:|Red Hat Enterprise Linux.*release )'+t[1:]+r'(\.|$)',vals)
    if not ok:raise RuntimeError('image target mismatch '+t)
def check_manager():
    status=mgr('wazuh-control','status',allow=True)
    output=(status.stdout+'\n'+status.stderr).strip()
    if status.returncode not in (0,1):
        raise Blocked('status failed rc='+str(status.returncode)+' '+output[-600:])
    running={line.strip() for line in output.splitlines()}
    required=('analysisd','remoted','authd','db','apid')
    missing=[d for d in required if not any(line in ('wazuh-'+d+' is running...', 'wazuh-'+d+' is running') for line in running)]
    if missing:raise Blocked('not confirmed running: '+', '.join(missing)+' | '+output[-600:])
    log('MANAGER SERVICES: PASS 5/5, status rc='+str(status.returncode))
def local_image(image):
    for flags in [('--platform','linux/amd64'),()]:
        info=docker('image','inspect',*flags,image,allow=True)
        if info.returncode:continue
        meta=json.loads(info.stdout)[0]
        if meta.get('Architecture')=='amd64' and meta.get('Os')=='linux':
            return meta
    raise Blocked('linux/amd64 unavailable: '+image+' | docker pull --platform linux/amd64 '+image)
def test(t,live):
    image=IMAGES[t]
    meta=local_image(image)
    log('IMAGE',image,meta['Id'])
    label=t+('-e2e' if live else '-offline')
    name=RUN+'-'+label
    net=RUN+'-net-'+t
    netok=linked=False
    c=None
    try:
        ip='192.0.2.10'
        if live:
            docker('network','create','--internal',net)
            netok=True
            docker('network','connect',net,M)
            linked=True
            ip=json.loads(docker('inspect',M))[0]['NetworkSettings']['Networks'][net]['IPAddress']
            if not re.fullmatch(r'[0-9.]+',ip):raise RuntimeError('manager IPv4 unavailable')
        c=docker('run','--detach','--init','--pull','never','--platform','linux/amd64','--user','0',
                 '--network',net if live else 'none','--name',name,'--hostname',name,
                 '--mount',f'type=bind,src={DIST},dst=/kit,readonly','--entrypoint','/bin/bash',
                 image,'-c','exec sleep 86400').strip()
        oscheck(c,t)
        base=snapshot(c)
        if not base or any(r.startswith(('wazuh-agent ','wazuh-manager ')) for r in base):raise RuntimeError('unclean image')
        check_clean(c,base)
        log('CLEAN BASELINE: PASS',len(base))
        for cycle in (1,2):
            ident=name+'-'+str(cycle)
            g=ident+'g'
            created=False
            agent=None
            if live and aid(ident,False):raise RuntimeError('duplicate name')
            log('CYCLE',cycle,ident)
            try:
                out=docker('exec','-e','WAZUH_AGENT_NAME='+ident,c,
                           'bash','/kit/install.sh',ip,timeout=240)
                log(out.strip())
                if 'START: PASS' not in out:raise RuntimeError('no startup result')
                inventory(c,base)
                check_libs(c)
                if live:
                    agent=wait('connection '+ident,lambda:connected(c,ident),180)
                    log('CONNECTED: PASS',ident,agent)
                    sh(M,'test ! -e "/var/ossec/etc/shared/$1"',g)
                    mgr('agent_groups','-a','-g',g,'-q')
                    created=True
                    monitor(c,ident,agent,g,cycle)
                uninstall(c,base,label+'-'+str(cycle))
            except Exception:
                diag=sh(c,"tail -n 1000 /var/ossec/logs/ossec.log 2>/dev/null || :",allow=True)
                (LOG/(ident+'.log')).write_text(diag.stdout)
                raise
            finally:
                if live:
                    if x(c,'test','-x',CTL,allow=True).returncode==0:
                        x(c,CTL,'stop',allow=True)
                    cleanup_identity(ident,g,created,agent)
            log('CYCLE PASS',cycle)
        log('CLEAN REINSTALL: PASS 2/2')
    finally:
        errors=[]
        for args in ([('rm','-f','-v',c)] if c else [])+([('network','disconnect',net,M)] if linked else [])+([('network','rm',net)] if netok else []):
            r=docker(*args,allow=True)
            if r.returncode:errors.append(r.stderr)
        if errors:raise RuntimeError('cleanup '+str(errors))
def main():
    global credentials
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=['offline','e2e','all'])
    parser.add_argument('targets',nargs='*')
    args=parser.parse_args()
    targets=args.targets or list(IMAGES)
    if any(t not in IMAGES for t in targets):parser.error('allowed: '+' '.join(IMAGES))
    if not all((DIST/n).is_file() for n in ['agents.bin','install.sh']):parser.error('run build.py first')
    LOG.mkdir(parents=True,mode=0o700)
    log('RUN',RUN,LOG)
    start_hashes=verify_run.hashes()
    (LOG/'hashes.json').write_text(json.dumps(start_hashes,indent=2))
    log('TEST INPUTS',json.dumps(start_hashes))
    docker('info','--format','{{.ServerVersion}}')
    results={}
    for live in [False,True]:
        mode='e2e' if live else 'offline'
        if args.mode not in (mode,'all'):continue
        if live:
            try:
                check_manager()
                sh(M,'test -r /var/ossec/logs/alerts/alerts.json')
                credentials=(input('API username [wazuh-wui]: ').strip() or 'wazuh-wui',getpass.getpass('API password: '))
                if not syscollector(None):raise RuntimeError('API auth failed')
            except Exception as e:
                log('MANAGER BLOCKED',e)
                for t in targets:results[t+'/e2e']='BLOCKED'
                break
        for t in targets:
            key=t+'/'+mode
            log('====',key,'====')
            try:
                if live and args.mode=='all' and results[t+'/offline']!='PASS':raise Blocked('offline gate')
                test(t,live)
                results[key]='PASS'
            except Blocked as e:
                results[key]='BLOCKED';log(e)
            except Exception as e:
                results[key]='FAIL';log(type(e).__name__,e)
            log(key,results[key])
            (LOG/'results.json').write_text(json.dumps(results,indent=2))
    log('SUMMARY',json.dumps(results))
    (LOG/'results.json').write_text(json.dumps(results,indent=2))
    if args.mode=='all' and set(targets)==set(verify_run.TARGETS):
        try:verify_run.verify(LOG)
        except (ValueError,OSError) as e:
            log('FULL MATRIX: NOT VERIFIED',e)
            return 1
    return 0 if all(v=='PASS' for v in results.values()) else 1
if __name__=='__main__':
    os.umask(0o077)
    sys.exit(main())
