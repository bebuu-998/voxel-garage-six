from pathlib import Path
import json,os,csv,sys,hashlib,statistics
from datetime import datetime as dt
from check import ROOT,EXT,NAMES,wrap
import tiktoken
enc=tiktoken.get_encoding('o200k_base')
def count(s):return len(enc.encode_ordinary(s.strip()))
def dump(f,obj):f.write_text(json.dumps(obj,indent=2,ensure_ascii=False),encoding='utf8',newline='\n')
def digest(data):return hashlib.sha256(data).hexdigest()
def extract(source):
    """Print counters from one explicitly provided agent session. No messages are saved."""
    counts=[];start=done=effort=model=None
    with Path(source).open(encoding='utf-8-sig') as f:
        for line in f:
            raw=json.loads(line);pl=raw.get("payload",{})
            k=pl.get("type")
            if raw.get("type")=="turn_context":
                model=pl.get("model");effort=pl.get("effort")
            if k=="task_started":
                if start is not None:raise ValueError("Expected one agent run")
                start=raw["timestamp"]
            if k=="task_complete":done=raw["timestamp"]
            if k=="token_count" and pl.get("info"):
                u=pl["info"]["total_token_usage"]
                snapshot={k:v for k,v in u.items() if k.endswith("_tokens") and type(v) is int}
                if not counts or snapshot!=counts[-1]:counts.append(snapshot)
    if not (counts and start and done and model and effort):raise ValueError("No complete single-agent run")
    print(json.dumps(dict(model=model,effort=effort,history=counts,status="task_complete",started_utc=start,ended_utc=done),indent=2))

def collect():
    out=ROOT/'public';models=out/'models'
    raw=json.loads((ROOT/'timing.json').read_text())
    brief=(ROOT/'brief.txt').read_text(encoding='utf8')
    control=digest((ROOT/'control/grid.bin').read_bytes())
    assert len(raw['runs'])==6*2*(36+6)
    stats=[]
    for lang,ext in EXT.items():
        d=ROOT/lang
        rec=json.loads((d/'usage.json').read_text())
        assert rec['status']=='task_complete'
        elapsed=(dt.fromisoformat(rec['ended_utc'])-dt.fromisoformat(rec['started_utc'])).total_seconds()
        u=rec['history'][-1]
        assert u['input_tokens']+u['output_tokens']==u['total_tokens']
        guide=(d/'GUIDE.txt').read_text(encoding='utf8')
        assert guide.startswith(brief)
        body=(d/('car.'+ext)).read_text(encoding='utf-8-sig')
        main=(d/('main.'+ext)).read_text(encoding='utf8')
        assert main==wrap(lang,body)
        checks=[json.loads(s) for s in (d/'checks.jsonl').read_text().splitlines()]
        success=sum(c['status']==0 for c in checks)
        assert checks[-1]['status']==0 and success<=3 and len(checks)-success<=2
        assert checks[-1]['sha256']==digest(main.encode())
        geom=json.loads((d/'geometry.json').read_text())
        assert geom['grid_sha256']==digest((d/'grid.bin').read_bytes())==checks[-1]['grid']
        assert (models/(lang+'.mesh')).stat().st_size==geom['faces']*20
        (models/(lang+'.txt')).write_text(body,encoding='utf8',newline='\n')
        (models/(lang+'.'+ext)).write_text(main,encoding='utf8',newline='\n')
        s=dict(id=lang,name=NAMES[lang],ext=ext,model=rec['model'],effort=rec['effort'],agent_s=round(elapsed,3),
            **u,code_tokens=count(body),executable_tokens=count(main),guide_tokens=count(guide),
            lines=sum(bool(x.strip()) and not x.lstrip().startswith('//') for x in body.splitlines()),file_lines=len(body.splitlines()),
            success=success,checks=len(checks),**geom)
        for kind,expected in [('creative',geom['grid_sha256']),('control',control)]:
            rows=[x for x in raw['runs'] if x['language']==lang and x['test']==kind]
            assert all(x['hash']==expected for x in rows)
            rows=[x for x in rows if x['round']>0]
            assert [x['round'] for x in rows]==list(range(1,37))
            assert all(sum(x['position']==p for x in rows)==6 for p in range(1,7))
            v=[x['ns']/1e6 for x in rows]
            q=statistics.quantiles(v,method='inclusive')
            for i,t in enumerate(('q1','ms','q3')):s[kind+'_'+t]=round(q[i],6)
        print(s['name'],s['agent_s'],s['output_tokens'],s['code_tokens'],s['lines'],s['creative_ms'],s['control_ms'])
        stats.append(s)
    assert len(set((s['model'],s['effort']) for s in stats))==1
    dump(out/'data.json',dict(builds=stats,brief=brief,processor=raw['processor'],control_sha256=control))
    with (ROOT/'measurements.csv').open('w',encoding='utf8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(stats[0]));w.writeheader();w.writerows(stats)
if __name__=='__main__':
    if sys.argv[1:2]==['--extract-session'] and len(sys.argv)==3:extract(sys.argv[2])
    elif len(sys.argv)==1:collect()
    else:raise SystemExit("Use python measure.py [--extract-session session.jsonl]")
