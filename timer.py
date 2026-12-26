"""Invoked once inside a private bwrap environment. No per-trial sandbox setup cost."""
import os,json,time,random,hashlib,subprocess,mmap
from pathlib import Path
N=112*38*52*8
config=json.loads(Path("config.json").read_text())
names=config['names']
kind=config['suite']
cpu=sorted(os.sched_getaffinity(0))[len(os.sched_getaffinity(0))//2]
os.sched_setaffinity(0,{cpu})
runs=[]
rng=random.Random(317029)
# For each workload, six consecutive rounds balance slot and previous competitor.
def orders():
    seq=names.copy()
    rng.shuffle(seq)
    ords=[[seq[(base+i)%6] for i in (0,1,5,2,4,3)] for base in range(6)]
    rng.shuffle(ords)
    return ords
with open('/tmp/output','w+b',buffering=0) as out:
    for block in range(7):
        which=kind.copy()
        rng.shuffle(which)
        seq={s:orders() for s in kind}
        for r in range(6):
            for s in (which if r%2==0 else list(reversed(which))):
                for slot,lang in enumerate(seq[s][r]):
                    exe='/job/'+s+'-'+lang
                    out.seek(0)
                    out.truncate()
                    cmd=[exe]
                    t0=time.perf_counter_ns()
                    rc=subprocess.call(cmd,stdout=out)
                    dt=time.perf_counter_ns()-t0
                    assert rc==0 and out.tell()==N,(rc,out.tell(),exe)
                    with mmap.mmap(out.fileno(),N,access=mmap.ACCESS_READ) as m:
                        digest=hashlib.sha256(m).hexdigest()
                    assert digest==config['hashes'][s][lang],(s,lang,digest)
                    runs.append(dict(test=s,language=lang,round=6*(block-1)+r+1,position=slot+1,ns=dt,hash=digest))
print(json.dumps(dict(cpu=cpu,seed=317029,per_output=N,warmups=6,rounds=36,runs=runs)))

