"""Write the solid cells of each agent's grid as exposed square faces and a standard GLB."""
import numpy as np,json,struct,hashlib,sys,os
from pathlib import Path
from scipy.ndimage import gaussian_filter
from PIL import Image
from check import ROOT,EXT
OUT=ROOT/'public'/'models'
def export(lang):
    d=ROOT/lang
    data=(d/'grid.bin').read_bytes()
    cells=np.frombuffer(data,'<u8').reshape(38,52,112).transpose(2,0,1)[:,:,::-1]
    assert cells.max()<=0xffffff
    occ=cells!=0
    blocks=np.argwhere(occ)
    print(lang,len(blocks),blocks.min(0),blocks.max(0))
    assert len(blocks)>0
    field=np.pad(occ.astype('int16'),3)
    # Each quad has four vertices counter-clockwise when viewed from outside.
    vert=[];faces=[];inks=[];aos=[];inds=[];norms=[]
    for axis in range(3):
        for sign in (-1,1):
            n=np.eye(3,dtype='int16')[axis]*sign
            a=np.eye(3,dtype='int16')[(axis+1)%3]
            b=np.eye(3,dtype='int16')[(axis+2)%3]*sign
            mask=occ & (np.roll(field,-sign,axis=axis)[3:-3,3:-3,3:-3]==0)
            p=np.argwhere(mask).astype('int16')
            colors=cells[tuple(p.T)]
            ink=np.stack([(colors>>s)&255 for s in [16,8,0]],axis=1).astype('uint8')
            uvs=[(-1,-1),(1,-1),(1,1),(-1,1)]
            pos=[];ao=[]
            def sample(delta):return field[tuple((p+3+n+delta).T)]
            for u,v in uvs:
                pos.append(p+(1+n+a*u+b*v)//2)
                s1,s2,sc=sample(a*u),sample(b*v),sample(a*u+b*v)
                val=np.where((s1*s2)==1,3,s1+s2+sc)
                ao.append(val)
            quad=np.stack(pos,axis=1)
            light=np.stack(ao,axis=1)
            flip=light[:,0]+light[:,2]<light[:,1]+light[:,3]
            ix=np.where(flip[:,None],np.array([[0,1,3,1,2,3]]),np.array([[0,1,2,0,2,3]]))
            inds.append(ix+(np.arange(len(p))[:,None]+sum(map(len,vert)))*4)
            vert.append(quad);norms.append(np.tile(n,(len(p),1)))
            faces.append(np.full(len(p),axis*2+int(sign>0)))
            aos.append(light);inks.append(ink)
    xyz=np.concatenate(vert);inks=np.concatenate(inks);norms=np.concatenate(norms)
    idx=np.concatenate(inds).astype('<u4')
    faceid=np.concatenate(faces)
    ao=np.concatenate(aos)
    # Browser record per face: positions[4][3], RGB, face direction, corner occlusion[4].
    packed=np.column_stack([xyz.reshape((-1,12)),inks,faceid,ao]).astype('u1')
    (OUT/(lang+'.mesh')).write_bytes(packed.tobytes())
    # Soft ground contact from the actual footprint at several heights, independent of the viewing angle.
    shadow=np.zeros((176,116))
    for height,spread,alpha,shift in [(38,6,.22,(2,-2)),(13,3.1,.30,(1,0)),(6,1.9,.40,(0,0)),(2,.8,.56,(0,0))]:
        band=np.pad(occ[:,:height,:].any(axis=1).astype(float),32)
        val=gaussian_filter(np.roll(band,shift,(0,1)),spread)*alpha
        shadow=1-(1-shadow)*(1-val)
    a=(np.clip(shadow.T,0,1)*255).round().astype('uint8')
    im=np.empty((*a.shape,4),np.uint8);im[:,:,:3]=[25,20,24];im[:,:,3]=a
    Image.fromarray(im).save(OUT/(lang+'-shadow.png'))
    # Mesh in metres, 4 cm per cell. GLB stores the original sRGB palette in linear vertex colors.
    pos=((xyz.reshape(-1,3)-[56,0,26])*.04).astype('<f4')
    norm=np.repeat(norms,4,axis=0).astype('<f4')
    col=inks.astype(float)/255
    col=np.where(col<=.04045,col/12.92,((col+.055)/1.055)**2.4)
    col=np.repeat(col,4,axis=0).astype('<f4')
    gltf={'asset':{'version':'2.0','generator':'Voxel Garage'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':lang.title()+' coupe','mesh':0}],
          'meshes':[{'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'COLOR_0':2},'indices':3,'material':0}]}],
          'materials':[{'pbrMetallicRoughness':{'metallicFactor':0,'roughnessFactor':.65}}],
          'accessors':[],'bufferViews':[]}
    chunks=[];off=0
    for i,array in enumerate([pos,norm,col,idx.reshape(-1)]):
        chunk=array.tobytes()
        gltf['bufferViews'].append({'buffer':0,'byteOffset':off,'byteLength':len(chunk),'target':34963 if i==3 else 34962})
        acc={'bufferView':i,'componentType':5125 if i==3 else 5126,'count':len(array),'type':'SCALAR' if i==3 else 'VEC3'}
        if i==0:acc.update(min=array.min(axis=0).tolist(),max=array.max(axis=0).tolist())
        gltf['accessors'].append(acc)
        chunks.append(chunk);off+=len(chunk)
    gltf['buffers']=[{'byteLength':off}]
    header=json.dumps(gltf,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    payload=struct.pack('<4sII',b'glTF',2,28+len(header)+off)+struct.pack('<I4s',len(header),b'JSON')+header+struct.pack('<I4s',off,b'BIN\x00')+b''.join(chunks)
    (OUT/(lang+'.glb')).write_bytes(payload)
    meta=dict(voxels=len(blocks),colors=len(np.unique(cells[occ])),faces=len(xyz),grid_sha256=hashlib.sha256(data).hexdigest(),bounds=[blocks.min(0).tolist(),blocks.max(0).tolist()])
    (d/'geometry.json').write_text(json.dumps(meta,indent=2))
if __name__=='__main__':
    for lang in sys.argv[1:] or EXT:export(lang)
