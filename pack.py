from check import ROOT,EXT
from pathlib import Path
import zipfile,shutil
p=ROOT/'public'
shutil.copyfile(ROOT/'measurements.csv',p/'measurements.csv')
dest=ROOT/'dist'
dest.mkdir(exist_ok=True)
def valid(x):return x.is_file() and '__pycache__' not in x.parts and x.name!='builds.zip'
with zipfile.ZipFile(p/'builds.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
    for fld in [*EXT,'control','templates','public','film']:
        for x in sorted((ROOT/fld).rglob('*')):
            if valid(x) and (fld!='film' or x.suffix in ('.ttf','.py') or x.name in ('preview.png','cameras.csv')):
                z.write(x,Path('car-six')/x.relative_to(ROOT))
    for name in ['benchmark.py','check.py','compiler.py','control.py','timer.py','measure.py','export_mesh.py','pack.py','preview.py','serve.py','verify.py','offline.cjs','check-ui.cjs','PROMPTS.md','tests/test_benchmark.py','fresh_run.py','brief.txt','measurements.csv','timing.json','README.md','requirements.txt']:
        z.write(ROOT/name,'car-six/'+name)
with zipfile.ZipFile(p/'builds.zip') as z:
    assert z.testzip() is None
    assert len([x for x in z.namelist() if x.endswith('.glb')])==6
    print(len(z.namelist()),'files')
shutil.copyfile(p/'builds.zip',dest/'Six-Blue-Coupes-Source.zip')
shutil.copyfile(ROOT/'measurements.csv',dest/'Six-Blue-Coupes-Results.csv')

