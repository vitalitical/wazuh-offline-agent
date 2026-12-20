"""Check an exact run, including hashes of the two local distribution files."""
from pathlib import Path
import hashlib,json,sys
ROOT=Path(__file__).resolve().parent
TARGETS=('u16','u18','u20','u22','u24','r7','r8','r9','r10')
KEYS={t+'/'+m for t in TARGETS for m in ('offline','e2e')}
def hashes():
    result={}
    for n in ['dist/install.sh','dist/agents.bin','packages.lock','matrix.py','verify_run.py']:
        digest=hashlib.sha256()
        with (ROOT/n).open('rb') as src:
            for chunk in iter(lambda:src.read(1048576),b''):digest.update(chunk)
        result[n]=digest.hexdigest()
    return result
def validate(results,initial,current):
    if initial!=current:raise ValueError('Changed files since test start')
    if set(results)!=KEYS:raise ValueError('Expected the full 9 x 2 matrix from one run')
    bad=[k for k in sorted(KEYS) if results[k]!='PASS']
    if bad:raise ValueError('Not passed: '+', '.join(bad))
def verify(folder):
    validate(json.loads((folder/'results.json').read_text()),json.loads((folder/'hashes.json').read_text()),hashes())
    print('FULL MATRIX: PASS 18/18 | files match this run | '+folder.name)
if __name__=='__main__':
    if len(sys.argv)!=2:sys.exit('usage: python3 verify_run.py logs/<run>')
    try:verify(Path(sys.argv[1]))
    except (ValueError,OSError) as e:sys.exit('NOT VERIFIED: '+str(e))
