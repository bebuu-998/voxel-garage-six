from pathlib import Path
from textwrap import indent
import sys,struct,json,os,subprocess,tempfile,hashlib,time
ROOT=Path(__file__).resolve().parent
EXT={'rattle':'rt','rust':'rs','blood':'blood','zig':'zig','cpp':'cpp','go':'go'}
NAMES=dict(zip(EXT,('Rattle','Rust','Blood','Zig','C++','Go')))
X,Y,Z=112,38,52
def wrap(lang,body):
    if lang in ('zig','cpp','go'):
        tpl=(ROOT/'templates'/(lang+'.in')).read_text()
        return tpl.replace("BODY",indent(body.strip(),' '*16))
    if lang=='blood':
        template="""namespace car

pub fn run() needs { std.sys.Stdio } fails { std.sys.IoError } {
    let voxels = std.bytes.Bytes.with_capacity(1770496)
    let y: u64 = 0
    while y < 38 {
        let z: u64 = 0
        while z < 52 {
            let x: u64 = 0
            while x < 112 {
                let c: u64 = 0
BODY
                voxels.push_u64_le(c)
                x += 1
            }
            z += 1
        }
        y += 1
    }
    std.sys.Stdio.write_out(voxels.view_of())?
}

pub fn main() -> u8 needs { std.sys.Stdio } {
    try {
        run()?
        0
    } catch {
        std.sys.IoError { .. } => 1,
    }
}
"""
    else:
        template="""use std::io::{self,Write};
fn main() {
    let mut voxels = Vec::with_capacity(1770496);
    let mut y = 0usize;
    while y < 38 {
        let mut z = 0usize;
        while z < 52 {
            let mut x = 0usize;
            while x < 112 {
                let mut c: usize = 0;
BODY
                voxels.extend_from_slice(&c.to_le_bytes());
                x += 1;
            }
            z += 1;
        }
        y += 1;
    }
    io::stdout().write_all(&voxels).unwrap();
}
"""
    return template.replace("BODY",indent(body.strip(),' '*16))

def compile_linux(lang,source=None,save=None):
    from compiler import RUST,RATTLE,BLOOD,BOX,USR
    d=ROOT/lang
    src=source if source else d/('main.'+EXT[lang])
    with tempfile.TemporaryDirectory(prefix='carlab-',dir='/tmp') as tmp:
        f=Path(tmp)
        cache=Path.home()/'.cache/car-six'
        if lang in ('zig','cpp','go'):
            filename='main.'+EXT[lang]
            (f/filename).write_bytes(src.read_bytes())
        if lang=='zig':
            zig=os.environ.get('ZIG',str(cache/'zig-x86_64-linux-0.15.2'/'zig'))
            cmd=[zig,'build-exe','main.zig','-O','ReleaseFast','-target','x86_64-linux','-mcpu','baseline','-femit-bin=prog']
        if lang=='cpp':
            cmd=BOX+USR+['--bind',tmp,'/job','--chdir','/job','--','/usr/bin/clang++-21','-std=c++20','-O3','-nostdlib++','-fno-exceptions','-fno-rtti','main.cpp','-o','/job/prog']
        if lang=='go':
            go=os.environ.get('GO',str(cache/'go'/'bin'/'go'))
            cmd=['env','GOMAXPROCS=3','GOAMD64=v1','CGO_ENABLED=0','GOTOOLCHAIN=local',go,'build','-buildvcs=false','-o','prog','main.go']
        if lang=='rust':
            (f/'main.rs').write_bytes(src.read_bytes())
            cmd=[RUST,'--target','x86_64-unknown-linux-musl','-C','linker=rust-lld','-C','opt-level=3','-A','warnings','main.rs','-o','prog']
        if lang=='rattle':
            (f/'main.rt').write_bytes(src.read_bytes())
            libs='core,os,access,heap,global,alloc,std'
            cmd=BOX+['--ro-bind',RATTLE,'/rattle','--bind',tmp,'/job','--chdir','/job','--','/rattle/bin/rattle','build','--unproved','-O3','--crate-name','car','--output','/job/prog','--library-crates',libs]+[f'{c}=/rattle/lib/{c}.rti' for c in libs.split(',')]+['car=/job/main.rt,core,std']
        if lang=='blood':
            (f/'code').mkdir()
            (f/'code/main.blood').write_bytes(src.read_bytes())
            (f/'code/package.blood').write_bytes((d/'package.blood').read_bytes())
            cmd=BOX+USR+['--ro-bind',BLOOD,'/blood','--bind',tmp,'/job','--chdir','/job/code','--','/blood/blood','build','--release','--opt','3','-o','/job/prog']
        t=time.perf_counter()
        p=subprocess.run(cmd,cwd=tmp,capture_output=True,timeout=120)
        build_ms=(time.perf_counter()-t)*1000
        if p.returncode:
            print((p.stdout+p.stderr).decode(errors='replace')[:2400]);return 1
        if save is not None:
            import shutil
            shutil.copy2(f/'prog',save)
            return build_ms
        cmd=BOX+(USR if lang in ('blood','cpp') else [])+['--ro-bind',tmp+'/prog','/prog','--','/prog']
        r=subprocess.run(cmd,cwd=tmp,capture_output=True,timeout=15)
        if r.returncode or len(r.stdout)!=X*Y*Z*8:
            print('Execution error',r.returncode,len(r.stdout),r.stderr[:900]);return 2
        (d/'grid.bin').write_bytes(r.stdout)
    return 0
def check(lang,internal=False):
    d=ROOT/lang
    src=d/('main.'+EXT[lang])
    body=(d/('car.'+EXT[lang])).read_text(encoding='utf-8-sig')
    src.write_text(wrap(lang,body),encoding='utf8',newline='\n')
    cmd=['python3','check.py',lang,'build']
    if os.name=='nt':cmd=['wsl.exe','-d','Ubuntu','--']+cmd
    p=subprocess.run(cmd,cwd=ROOT,timeout=160)
    event=dict(checked_at=time.time(),sha256=hashlib.sha256(src.read_bytes()).hexdigest(),status=p.returncode)
    if p.returncode==0:
        from preview import preview
        event.update(preview(d))
        print('Compiled',lang,'-',event['occupied'],'voxels,',event['palette'],'colors. Preview in',str(d/'preview.png'))
    if not internal:
        with (d/'checks.jsonl').open('a') as f:f.write(json.dumps(event)+'\n')
    return p.returncode
if __name__=='__main__':
    lang=sys.argv[1]
    assert lang in EXT
    if sys.argv[2:]==['build']:sys.exit(compile_linux(lang))
    sys.exit(check(lang))
