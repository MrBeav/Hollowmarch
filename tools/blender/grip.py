from pose import *
import json
r=Rig();nm=lambda v:v/np.linalg.norm(v)
hand=r.W2[:,3:].sum(1)>.98;X=r.V2[hand];W=r.W2[hand];fs=['index','middle','ring','little']
dom=W.argmax(1);pal=W[:,3]>.75;ph={f:[W[:,4+3*i+k]>.75 for k in range(3)] for i,f in enumerate(['thumb']+fs)}
O=(r.J['middle1']+r.J['ring1'])/2
def solve(rad,al,tilt,tn,squash=.0015):
    d=nm(r.u*np.cos(tilt)+r.a*np.sin(tilt)+r.n*np.sin(tn))
    dist=lambda Y,c:np.linalg.norm((Y-c)-((Y-c)@d)[:,None]*d,axis=1)-rad
    P=X[pal|(W[:,3]>.4)];hi=.07
    while dist(P,O+r.a*al-r.n*hi).min()>-squash and hi>0:hi-=.0004
    c=O+r.a*al-r.n*hi;A={}
    def Y(f,v,k): return r.skin(X[ph[f][k]],W[ph[f][k]],r.mats(r.curl({f:v})))
    def close(f,v,j,ks,mx):
        best=v[j]
        for t in np.linspace(v[j],mx,60):
            w=list(v);w[j]=t
            if min(dist(Y(f,w,k),c).min() for k in ks)<-squash:break
            best=t
        w=list(v);w[j]=best;return w
    fd=lambda f:r.J[f+'2']-r.J[f+'1'];ang=lambda f:np.arctan2(fd(f)@r.u,fd(f)@r.a);sg=1 if (rot(r.n,.1)@r.a)@r.u>0 else -1
    for f,k in zip(fs,(1.05,0,1.0,1.05)):
        sp=sg*(ang('middle')-ang(f))*k
        # fingers fan together as they close: pull their spread toward the middle finger
        v=[0,0,0,sp];v[0]=.15;v=close(f,v,0,(0,),1.5);v=close(f,v,1,(1,),1.75);v=close(f,v,2,(2,),1.15);A[f]=v
    # thumb: search the base joint, close the outer two, prefer pad on the handle and lying along the index/middle fingers
    fin=np.concatenate([r.skin(X[ph[f][k]],W[ph[f][k]],r.mats(r.curl({f:A[f]}))) for f in('index','middle') for k in(1,2)])
    best=None
    for f1 in np.linspace(-.2,1.0,9):
        for s1 in np.linspace(-.9,.9,10):
            for s2 in np.linspace(-.7,.9,9):
                v=[f1,0.05,.05,s1,s2]
                M=lambda v:[Y('thumb',v,k) for k in range(3)]
                y=M(v)
                if min(dist(q,c).min() for q in y)<-squash:continue
                bad=lambda y:min(dist(y[1],c).min(),dist(y[2],c).min())<-squash or np.sqrt(((y[2][::3,None]-fin[None,::3])**2).sum(-1)).min()<.0015
                if bad(y):continue
                for j,mx in((1,.75),(2,.95)):
                    for t in np.linspace(.05,mx,12):
                        w=list(v);w[j]=t
                        if bad(M(w)):break
                        v=w
                y=M(v);t=y[2].mean(0)-c;along=t@d;q=nm(t-along*d);gap=dist(y[2],c).min();gf=np.sqrt(((y[2][::3,None]-fin[None,::3])**2).sum(-1)).min()
                cost=gap*220+min(gf,.03)*60+max(0,.25-q@(-r.n))*2.5+abs(along-.02)*25+.25*(s1**2+s2**2)+.3*max(0,f1-.7)+max(0,-q@nm(r.a))*.0
                if best is None or cost<best[0]:best=(cost,v,gap,gf,along,q@(-r.n))
    A['thumb']=best[1];print('r',rad,'depth',round(hi,4),{f:np.round(v,2).tolist() for f,v in A.items()},'thumb',np.round(best[2:],4))
    print({f:[round(1000*dist(Y(f,A[f],k),c).min(),1) for k in range(3)] for f in A})
    return dict(rad=rad,A={f:list(map(float,v)) for f,v in A.items()},c=c.tolist(),d=d.tolist())
if __name__=='__main__':json.dump([solve(.0135,-.004,.24,0,.0025),solve(.019,-.003,.18,0,.0025)],open('grips.json','w'))
