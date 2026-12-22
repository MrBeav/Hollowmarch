# Hair, and a map of cuts: each has an id so the game can open them one at a time.
from common import *
from pose import *
import cairocffi as cairo,json,sys
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
r=Rig();u=np.load('uv.npz');F=u['F'];UV=u['uv'];nm=lambda v:v/np.linalg.norm(v);J=r.J;bv=BVHTree.FromPolygons(r.V2.tolist(),F.tolist());w,e=J['wrist'],J['elbow'];n,U,a=r.n,r.u,r.a;lerp=lambda p,q,t:p+(q-p)*t
hv=u['hand']
def tex(p): # surface point -> (uv, normal, face)
    q,nn,i,d=bv.find_nearest(V(p));P=[r.V2[k] for k in F[i]];t=UV[i]
    for tri in((0,1,2),(0,2,3)):
        A,B,C=[P[k] for k in tri];M=np.stack([B-A,C-A],1);s,*_=np.linalg.lstsq(M,np.array(q)-A,rcond=None)
        if s.min()>-.02 and s.sum()<1.02:return t[tri[0]]+(t[tri[1]]-t[tri[0]])*s[0]+(t[tri[2]]-t[tri[0]])*s[1],np.array(nn),i,np.array(q)
    return t.mean(0),np.array(nn),i,np.array(q)
def walk(p,d,L,step=.0008,turn=None,grav=None):
    out=[];q=np.array(p)
    for k in range(int(L/step)):
        t,nn,i,q=tex(q);out.append((t,q,hv[i]));
        if turn is not None:d=turn(d,q,nn,k*step/L)
        d=nm(d-nn*(d@nn));q=q+d*step
    return out
def strokes(path): # break where the unwrap jumps
    seg=[[path[0][0]]]
    for (a_,_,_),(b_,_,_) in zip(path,path[1:]):
        if np.linalg.norm(a_-b_)>.02:seg.append([])
        seg[-1].append(b_)
    return [s for s in seg if len(s)>1]
if __name__=='__main__':
    rng=np.random.default_rng(5);Z=4096
    S=cairo.ImageSurface(cairo.FORMAT_ARGB32,Z,Z);c=cairo.Context(S);c.set_line_cap(cairo.LINE_CAP_ROUND)
    fa=nm(e-w);k=0;ids=np.arange(len(r.V2));N_=u['N']
    X=r.V2;t=(X-w)@fa;dens=np.clip((t+.045)/.09,0,1)*np.clip((N_@nm(n+U*.35)+.45)/.8,0,1);dens*=1-r.W2[:,4:].sum(1);dens[t<-.055]=0
    fingers=np.zeros(len(X))
    for i in range(4):fingers+=r.W2[:,7+3*i]*(N_@n>.75)*.35
    dens=np.clip(dens+fingers,0,1)
    for i in rng.choice(ids,5200,p=dens/dens.sum()):
        p=X[i]+rng.normal(0,.0012,3);d=nm(-fa+(-U)*rng.uniform(.1,.9)+rng.normal(0,.22,3));L=rng.uniform(.004,.0125)*(.5 if t[i]<-.01 else 1);tw=rng.normal(0,.09)
        pa=walk(p,d,L,.0012,lambda d,q,nn,s:d+np.cross(nn,d)*tw)
        for s in strokes(pa) if len(pa)>1 else []:
            for j in range(len(s)-1):
                f=j/(len(s)-1);c.set_source_rgba(.055,.035,.022,.62*(1-f*.75));c.set_line_width(1.5*(1-f*.6));c.move_to(s[j][0]*Z,(1-s[j][1])*Z);c.line_to(s[j+1][0]*Z,(1-s[j+1][1])*Z);c.stroke()
    S.write_to_png('hair.png');print('hair')
    # --- wounds -------------------------------------------------------------
    Z=2048;im=np.zeros((Z,Z,4),np.uint8)
    # (start point, outward direction to find the surface, slash direction, length, half width mm, curve, drip count)
    def surf(p,d):
        m=r.V2[np.linalg.norm(r.V2-p,axis=1)<.05];q=m-p;d=nm(d);g=(q@d)>0;q,m=q[g],m[g];return m[np.linalg.norm(q-np.outer(q@d,d),axis=1).argmin()]
    kn=lambda f:J[f+'1']
    spec=[(lerp(w,kn('middle'),.35),n+U*.3,a*.7-U,.040,1.5,.25,2),(lerp(w,e,.30),n+U*.6,a-U*.9,.075,2.1,-.2,4),(lerp(w,e,.55),n*.6+U,a*.5-U*.6+n*.8,.060,1.7,.3,3),
      (kn('index')-a*.005,n+U*.5,a+U*.1,.026,1.1,.1,1),(lerp(w,e,.12),n-U*.1,U+a*.25,.046,1.6,.2,3),(lerp(w,e,.75),n+U*.3,a+U*.7,.085,2.4,-.25,5),
      (lerp(w,kn('ring'),.6),n,a+U*.8,.032,1.2,-.3,2),(J['thumb2'],r.nt,nm(J['thumb3']-J['thumb2'])+a*.3,.022,1.,.2,1),(lerp(w,e,.42),n-U*.8,a+U*.5,.070,1.8,.2,3),
      (kn('middle')+a*.002,n,U+a*.2,.034,1.1,.15,2),(lerp(w,e,.62),-n+U*.7,a+U*.4,.065,1.9,-.2,3),(lerp(w,e,.90),n+U*.9,a*.8-U*.3+n*.3,.07,2.2,.2,4),
      (lerp(J['index1'],J['index2'],.45),n+U*.2,U*-.8+a,.018,.9,.1,1),(lerp(w,e,.2),-n*.4+U,a+n*.7,.055,1.6,.2,3)]
    fall=nm(a*.9-n*.15-U*.25) # blood runs toward the hand and round the underside
    R=np.zeros((Z,Z));B=np.zeros((Z,Z));A_=np.zeros((Z,Z));I=np.zeros((Z,Z),np.uint8);own=np.full((Z,Z),1e9);meta=[]
    mpp=None
    def dist(paths,mx): # per pixel distance (px), fraction along; paths = list of (uv polyline, s0,s1)
        import cv2
        D=np.full((Z,Z),1e9,'f');T_=np.zeros((Z,Z),'f')
        for s,s0,s1 in paths:
            q=np.stack([s[:,0]*Z,(1-s[:,1])*Z],1);lo=np.maximum(q.min(0)-mx,0).astype(int);hi=np.minimum(q.max(0)+mx+1,Z).astype(int);yy,xx=np.mgrid[lo[1]:hi[1],lo[0]:hi[0]]
            tr=cKDTree(q);d,ix=tr.query(np.stack([xx.ravel(),yy.ravel()],1));d=d.reshape(xx.shape);f=(s0+(s1-s0)*ix/max(len(q)-1,1)).reshape(xx.shape);sl=np.s_[lo[1]:hi[1],lo[0]:hi[0]];m=d<D[sl];D[sl][m]=d[m];T_[sl][m]=f[m]
        return D,T_
    def dense(path):
        o=[];k0=0
        for s in strokes(path):
            s=np.array(s);t_=np.linspace(0,len(s)-1,len(s)*6);o.append((np.stack([np.interp(t_,np.arange(len(s)),s[:,i]) for i in(0,1)],1),k0/len(path),min(1,(k0+len(s))/len(path))));k0+=len(s)
        return o
    from scipy.ndimage import gaussian_filter
    ns=lambda s,seed:(lambda g:(g-g.min())/(g.max()-g.min()))(gaussian_filter(np.random.default_rng(seed).normal(size=(Z,Z)),s,mode='wrap'))
    n1,n2,n3=ns(2.2,1),ns(7,2),ns(26,3);wob=ns(5,4)*2-1
    for i,(p,d,sd,L,hw,cv,dr) in enumerate(spec):
        s0=surf(p,d);pa=walk(s0-nm(sd)*L*.5,sd,L,.0008,lambda d_,q,nn,s:d_+np.cross(nn,d_)*cv*.05*np.sin(s*3.1+.3))
        P3=[q[1] for q in pa];uvl=sum(np.linalg.norm(x[0]-y[0]) for x,y in zip(pa,pa[1:]) if np.linalg.norm(x[0]-y[0])<.02)*Z;ppm=uvl/(L*1000) # px per mm
        D,T=dist(dense(pa),int(26*ppm));D=D+wob*.35*ppm;w_=hw*ppm*np.maximum(np.sin(np.clip(T,0,1)*np.pi),0)**.6*(.8+.4*n2)+1e-3
        cut=np.clip(1-D/w_,0,1);lip=np.exp(-((D-w_*1.25)/(.8*ppm))**2)
        smear=np.clip(1-(D-w_)/(ppm*(3+7*n3)),0,1)*np.clip((n1*.5+n2*.8-.28)*2.2,0,1)
        br=np.clip(1-(D-w_)/(ppm*13),0,1)**1.5*(.4+.6*n3)
        for k in range(dr):
            f=(k+.5+rng.uniform(-.3,.3))/dr;st=P3[int(np.clip(f,.05,.95)*len(P3))-1];ln_=L*rng.uniform(.35,1.05)
            dp=walk(st,fall,ln_,.0008,lambda d_,q,nn,s:d_*.8+fall*.25+np.cross(nn,d_)*rng.normal(0,.12))
            DD,TT=dist(dense(dp),int(6*ppm));ww=ppm*rng.uniform(.6,1.2)*(1.15-TT*.5+.55*np.exp(-((TT-.97)/.05)**2));drip=np.clip(1.6-DD/ww*1.1,0,1);smear=np.maximum(smear,drip);D=np.minimum(D,DD)
        m=(D<ppm*15)&(D/ppm<own);own[m]=D[m]/ppm;I[m]=(i+1)
        hgt=.5+.28*lip-.5*cut
        z=np.where(m);R[z]=np.where(cut+lip>.01,hgt,.5)[z];B[z]=np.maximum(smear,np.clip(cut*3,0,1))[z];A_[z]=np.clip(cut*1.5,0,1)[z]*.75+np.clip(br,0,1)[z]*.25
        c0,nn=tex(s0)[3],tex(s0)[1];meta.append(dict(p=[round(float(x),4) for x in s0],L=L));print(i,'ppm',round(ppm,2))
    R[I==0]=.5
    import cv2
    # R height, G blood, B (gash core*.75 + bruise*.25), id separately
    cv2.imwrite('wound.png',np.dstack([A_*255,B*255,R*255]).astype(np.uint8));cv2.imwrite('woundid.png',I*16)
    json.dump(meta,open('wounds.json','w'))
