from check import ROOT,EXT,wrap
import hashlib,json,tempfile,sys,subprocess,shutil,struct,os
from pathlib import Path
import numpy as np
def sha(b):return hashlib.sha256(b).hexdigest()
for r in json.loads((ROOT/'public/data.json').read_bytes())['builds']:
    lang=r['id'];ext=r['ext']
    d=ROOT/lang;assets=ROOT/'public'/'models'
    code=(d/('car.'+ext)).read_text(encoding='utf-8-sig')
    assert wrap(lang,code)==(d/('main.'+ext)).read_text()
    assert code==(assets/(lang+'.txt')).read_text()
    assert r['lines']==sum(bool(x.strip()) and not x.lstrip().startswith('//') for x in code.splitlines())
    saved=(d/'grid.bin').read_bytes()
    assert sha(saved)==r['grid_sha256']
    grid=np.frombuffer(saved,'<u8').reshape(38,52,112).transpose(2,0,1)[:,:,::-1]
    assert np.count_nonzero(grid)==r['voxels']
    assert np.count_nonzero(grid[:,0,:])>0
    mesh=np.frombuffer((assets/(lang+'.mesh')).read_bytes(),'u1').reshape(-1,20)
    assert len(mesh)==r['faces']
    assert sum(int(np.count_nonzero(np.diff(np.pad(grid!=0,1),axis=q))) for q in range(3))==len(mesh)
    pts=mesh[:,:12].reshape(-1,4,3).astype('i4')
    normals=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    centers=pts.mean(1)-.5*normals
    assert np.array_equal(grid[tuple(centers.astype(int).T)],mesh[:,12:15].astype('i4')@[65536,256,1])
    glb=(assets/(lang+'.glb')).read_bytes()
    magic,version,size,hlen,fmt=struct.unpack_from('<4sIII4s',glb)
    assert (magic,version,size,fmt)==(b'glTF',2,len(glb),b'JSON')
    header=json.loads(glb[20:20+hlen])
    binary=glb[28+hlen:]
    assert len(binary)==header['buffers'][0]['byteLength']
    def get(i):
        view=header['bufferViews'][i]
        return np.frombuffer(binary,dtype='<u4' if i==3 else '<f4',count=view['byteLength']//4,offset=view['byteOffset'])
    assert np.allclose(get(0).reshape(-1,4,3),(pts-[56,0,26])*.04)
    assert np.array_equal(get(1).reshape(-1,4,3),np.repeat(normals[:,None,:],4,axis=1))
    linear=get(2).reshape(-1,4,3)
    color=np.where(linear<=.0031308,linear*12.92,1.055*(linear**(1/2.4))-.055)
    assert np.all((color*255).round().astype(int)==mesh[:,None,12:15])
    assert len(get(3))==len(mesh)*6 and get(3).max()<len(mesh)*4
    event=json.loads((d/'usage.json').read_bytes())['history'][-1]
    assert all(r[k]==v for k,v in event.items())
    if '--rebuild' in sys.argv:
        with tempfile.TemporaryDirectory(dir=ROOT,prefix='verify-') as tmp:
            tmp=Path(tmp)
            for f in ('check.py','compiler.py'):shutil.copyfile(ROOT/f,tmp/f)
            (tmp/lang).mkdir()
            for f in [('main.'+ext)]+(['package.blood'] if lang=='blood' else []):
                shutil.copyfile(d/f,tmp/lang/f)
            # Keep WSL's working directory outside the folder being cleaned up.
            cmd=(['wsl.exe','-d','Ubuntu','--'] if os.name=='nt' else [])+['python3',tmp.name+'/check.py',lang,'build']
            subprocess.run(cmd,cwd=ROOT,check=True)
            assert (tmp/lang/'grid.bin').read_bytes()==saved
    print('Passed',lang, r['voxels'],'cells,',len(mesh)*2,'triangles,',r['output_tokens'],'output tokens',flush=True)
