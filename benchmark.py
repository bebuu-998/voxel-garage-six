"""Run under x86-64 Linux, e.g. wsl -d Ubuntu -- python3 benchmark.py."""
from check import EXT,ROOT,compile_linux,wrap
from compiler import BOX
import hashlib,tempfile,os,sys,json,shutil,statistics,platform,subprocess
from pathlib import Path
from control import write as controls

def benchmark(only_control=False):
    tests=['control'] if only_control else ['creative','control']
    controls()
    cfg=dict(names=list(EXT),suite=tests,hashes={s:{} for s in tests})
    with tempfile.TemporaryDirectory(prefix='coupes-') as tmp:
        d=Path(tmp)
        for s in tests:
            for lang,ext in EXT.items():
                print('Building',s,lang,flush=True)
                dest=d/(s+'-'+lang)
                if s=='creative':
                    folder=ROOT/lang
                    src=folder/('main.'+ext)
                    assert src.read_text()==wrap(lang,(folder/('car.'+ext)).read_text(encoding='utf-8-sig'))
                    expect=(folder/'grid.bin').read_bytes()
                else:
                    src=ROOT/'control'/('main.'+ext)
                    expect=(ROOT/'control/grid.bin').read_bytes()
                assert len(expect)==1770496
                cfg['hashes'][s][lang]=hashlib.sha256(expect).hexdigest()
                ms=compile_linux(lang,src,dest)
                assert isinstance(ms,float),(lang,ms)
        (d/'config.json').write_text(json.dumps(cfg))
        shutil.copyfile(ROOT/'timer.py',d/'timer.py')
        cmd=BOX+['--ro-bind','/usr','/usr','--symlink','usr/lib','/lib','--symlink','usr/lib64','/lib64','--symlink','usr/bin','/bin','--ro-bind',tmp,'/job','--chdir','/job','--setenv','GOMAXPROCS','1','--setenv','PYTHONDONTWRITEBYTECODE','1','--','/usr/bin/python3','/job/timer.py']
        raw=json.loads(subprocess.check_output(cmd,timeout=180))
    raw['platform']=platform.platform()
    raw['processor']=next(line.split(':',1)[1].strip() for line in Path('/proc/cpuinfo').read_text().splitlines() if line.startswith('model name'))
    for s in tests:
        for lang in EXT:
            vals=[r['ns']/1e6 for r in raw['runs'] if r['test']==s and r['language']==lang and r['round']>0]
            assert len(vals)==36
            print(f'{s} {lang} {statistics.median(vals):.4f} ms')
    if not only_control:
        (ROOT/'timing.json').write_text(json.dumps(raw,indent=1))
if __name__=='__main__':benchmark('--control' in sys.argv)

