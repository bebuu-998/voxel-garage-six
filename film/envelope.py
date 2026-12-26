import numpy as np
from turntable import *
from scipy.spatial import ConvexHull
def envelope():
    tt=np.arange(N)/FPS
    yaw,pitch,scale,cy=np.array([motion(t) for t in tt]).T
    y,p=np.radians(yaw),np.radians(pitch)
    s,c,h,b=np.sin(y),np.cos(y),np.sin(p),np.cos(p)
    def coords(name):
        a=np.frombuffer((PUB/'models'/(name+'.mesh')).read_bytes(),np.uint8).reshape(-1,20)
        pts=a[:,:12].reshape((-1,3)).astype('f8')-np.array([56.,14.65,26.])
        hull=ConvexHull(pts)
        x,j,z=pts[hull.vertices].T
        X=c[:,None]*x+s[:,None]*z
        Y=h[:,None]*(s[:,None]*x-c[:,None]*z)+b[:,None]*j
        Z=b[:,None]*(-s[:,None]*x+c[:,None]*z)+h[:,None]*j
        q=scale[:,None]/(1.-Z/780.)
        U=X*q;V=cy[:,None]-Y*q
        return U,V
    for name in [r['id'] for r in data]:
        U,V=coords(name)
        print(name,'max radius, min Y, max Y',np.max(abs(U)),V.min(),V.max(),'times',[x/FPS for x in [abs(U).max(1).argmax(),V.min(1).argmin(),V.max(1).argmax()]])
        assert np.max(abs(U))<315 and V.min()>100 and V.max()<(511 if name=='rattle' else 550)
if __name__=='__main__':envelope()

