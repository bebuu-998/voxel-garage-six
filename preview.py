from PIL import Image,ImageDraw
import numpy as np,hashlib
def preview(d):
    data=(d/'grid.bin').read_bytes()
    a=np.frombuffer(data,'<u8').reshape(38,52,112).transpose(2,0,1).astype(np.int64)
    assert 0<=a.min() and a.max()<=0xffffff
    c=np.stack([(a>>b)&255 for b in (16,8,0)],axis=-1)
    bg=(231,234,239)
    pic=Image.new("RGB",(1140,582),bg)
    pen=ImageDraw.Draw(pic)
    def ortho(axis,at,size,inv=False):
        ac=np.flip(a,axis=axis) if inv else a
        v=np.take_along_axis(ac,np.argmax(ac>0,axis=axis,keepdims=True),axis=axis).squeeze(axis)
        v=np.stack([(v>>b)&255 for b in (16,8,0)],axis=-1)
        if axis==2:v=v.transpose(1,0,2)[::-1]
        if axis==1:v=v.transpose(1,0,2)[::-1]
        if axis==0:v=v[::-1]
        v[~v.any(axis=-1)]=bg
        pic.paste(Image.fromarray(v.astype('uint8')).resize(size,0),at)
    ortho(2,(0,355),(560,190))
    ortho(1,(575,318),(560,260),True)
    for rev in (False,True):
        mat=np.array([[.78,0,-.626],[-.228,-.932,-.284]])
        v=a[::-1,:,::-1] if rev else a
        pts=[]
        for i,diff in enumerate((-1,1,-1)):
            pad=np.pad(v,1)
            nei=np.roll(pad,-diff,axis=i)[1:-1,1:-1,1:-1]
            pos=np.argwhere((v>0)&(nei==0))
            clr=v[tuple(pos.T)]
            rgb=(np.stack([(clr>>b)&255 for b in (16,8,0)],axis=-1)*[.82,1.04,.94][i]).clip(0,255).astype(int)
            uv=np.eye(3)[[j for j in range(3) if j!=i]]
            center=pos+[.5,.5,.5]+np.eye(3)[i]*diff*.5
            corners=(center[:,None,:]+np.array([[-.5,-.5],[-.5,.5],[.5,.5],[.5,-.5]])@uv-[56,16,26])@mat.T*4.39+[285+(570 if rev else 0),156]
            pts.extend(zip(center@[-.583,.365,-.727],corners.round().astype(int).reshape((-1,8)).tolist(),rgb.tolist()))
        for _,q,col in sorted(pts,key=lambda r:r[0]):pen.polygon(q,fill=tuple(col))
    pic.save(d/'preview.png')
    return {'occupied':int(np.count_nonzero(a)),'palette':int(len(np.unique(a[a>0]))),'grid':hashlib.sha256(data).hexdigest()}
