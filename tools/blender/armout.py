from common import *
from pose import *
import json,struct,sys
from mathutils.bvhtree import BVHTree
r=Rig();u=np.load('uv.npz');F=u['F'];UV=u['uv'];H=u['hand'];NN=u['N'];J=r.J;nm=lambda v:v/np.linalg.norm(v);w,e,sh=J['wrist'],J['elbow'],J['shoulder']
rng=np.random.default_rng(2);bv=BVHTree.FromPolygons(r.V2.tolist(),F.tolist());Vx=r.V2
C=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1)
parts=[]
def top4(W):
    i=np.argsort(-W,1)[:,:4];q=np.take_along_axis(W,i,1);q/=q.sum(1,keepdims=True);b=np.round(q*255).astype(int);b[:,0]+=255-b.sum(1);return i.astype(np.uint8),b.astype(np.uint8)
def add(name,P,N,T,W,I,col=None):
    ix,iw=top4(W);parts.append((name,C(P-w).astype('<f4'),C(N).astype('<f4'),T.astype('<f4'),ix,iw,(np.clip(col,0,1)*255).astype(np.uint8) if col is not None else np.full((len(P),4),255,np.uint8),np.array(I,dtype='<u4').ravel()))
def skin(name,fs):
    key={};P=[];I=[]
    for f in fs:
        q=[]
        for k in range(4):
            t=(int(F[f][k]),round(float(UV[f][k][0]),6),round(float(UV[f][k][1]),6))
            if t not in key:key[t]=len(P);P.append(t)
            q.append(key[t])
        I+=[q[0],q[1],q[2],q[0],q[2],q[3]]
    v=np.array([p[0] for p in P]);
    # which finger, and how far along, so the shader can redden the stump of a lost one
    W=r.W2[v];col=np.zeros((len(v),4));fi=np.stack([W[:,4+3*i:7+3*i].sum(1) for i in range(5)],1);col[:,0]=(np.argmax(fi,1)+1)*(fi.max(1)>.3)/8
    out=np.stack([W[:,5+3*i]+W[:,6+3*i] for i in range(5)],1);col[:,1]=np.take_along_axis(out,np.argmax(fi,1)[:,None],1)[:,0]
    t=(Vx[v]-w)@nm(w-e);col[:,2]=np.clip(1-abs(t+.022)/.03,0,1);col[:,3]=1 # b: closeness to the wrist cut
    add(name,Vx[v],NN[v],np.array([[p[1],1-p[2]] for p in P]),W,I,col)
skin('fore',np.where(~H&(((Vx[F].mean(1)-e)@nm(sh-e))<.105))[0]);skin('hand',np.where(H)[0])
def loop(fs):
    e_={}
    for f in fs:
        for k in range(4):e_[(F[f][k],F[f][(k+1)%4])]=1
    b={a_:c for a_,c in e_ if (c,a_) not in e_}
    ls=[]
    while b:
        s=next(iter(b));l=[s];c=b.pop(s)
        while c!=s and c in b:l.append(c);c=b.pop(c)
        ls.append(l)
    return ls
fa=nm(w-e)
def cap(name,fs,sgn):
    ls=[l for l in loop(fs) if abs((Vx[l].mean(0)-w)@fa+.022)<.02];l=max(ls,key=len);R=Vx[l];c=R.mean(0);n=len(l);K=16;P=[];col=[];I=[];sd=rng.uniform(0,6,(6,))
    nz=lambda p,s:np.sin(p@np.array([310,170,90])*s+sd[0])*np.sin(p@np.array([-120,260,210])*s+sd[1])+.5*np.sin(p@np.array([90,-310,380])*s*2.1+sd[2])
    e1=nm(r.u-fa*(r.u@fa));bones=[(c+e1*.0125,.0082),(c-e1*.0135,.0062)]
    for k in range(K+1):
        f=k/K;q=R*(1-f)+c*f;z=(np.sin(min(1,f*2.2)*np.pi/2)*.003+np.array([nz(p,1.) for p in q])*.0016*min(1,f*5)-.0035*np.exp(-((f-.13)/.07)**2)) if k else np.zeros(n)
        flat=(q-c)@fa;q=q-np.outer(flat*min(1,f*3),fa)+np.outer(z*sgn,fa);P.append(q)
        for p in q:
            m=.5+.5*np.sin(nz(p,2.2)*2.2);db=min(np.linalg.norm((p-b)-fa*((p-b)@fa))/rr for b,rr in bones)
            cc=np.array([.30,.045,.035])*(1-m)+np.array([.16,.012,.012])*m
            if f<.05:cc=np.array([.22,.05,.04])
            elif f<.2:cc=cc*.45+np.array([.52,.30,.14])*.55*(.6+.4*m)
            if db<1.35:cc=np.array([.12,.01,.01])
            col.append([*cc,1.])
    for k in range(K):
        for i in range(n):
            a_,b_=k*n+i,k*n+(i+1)%n;q=[a_,b_,b_+n,a_+n];q=q if sgn>0 else q;I+=[q[0],q[2],q[1],q[0],q[3],q[2]]
    P=np.concatenate(P)
    if sgn>0:
        P=list(P)
        for b,rr in bones:
            s0=len(P);e2=np.cross(fa,e1);M=20;prof=[(-.006,1.),(.004,1.),(.0085,.98),(.0088,.86),(.0072,.62),(.002,.5),(.0015,.02)];jag=rng.normal(0,.0016,M);jag=(jag+np.roll(jag,1))*.7
            for zi,(z,q) in enumerate(prof):
                for i in range(M):
                    th=i/M*2*np.pi;P.append(b+(e1*np.cos(th)*1.08+e2*np.sin(th)*.92)*rr*q+fa*(z+(jag[i] if 1<zi<5 else 0)));m=.5+.5*np.sin(th*5+z*900);col.append([*(np.array([.62,.50,.36])*(1-.35*m)+np.array([.3,.02,.02])*.35*m if zi<5 else np.array([.17,.02,.02])),1.])
            for zi in range(len(prof)-1):
                for i in range(M):a_,b_=s0+zi*M+i,s0+zi*M+(i+1)%M;I+=[a_,b_,b_+M,a_,b_+M,a_+M]
        P=np.array(P)
    I=np.array(I).reshape(-1,3);N=np.zeros_like(P);g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]])
    # make the cap face outwards
    if (g[:K*n].sum(0)@fa)*sgn<0:
        I[:2*K*n]=I[:2*K*n][:,::-1];g[:2*K*n]*=-1
    if sgn>0:
        g2=np.cross(P[I[2*K*n:,1]]-P[I[2*K*n:,0]],P[I[2*K*n:,2]]-P[I[2*K*n:,0]]);mid=P[I[2*K*n:]].mean(1);bb=np.array([b for b,_ in bones]);ii=np.argmin(np.linalg.norm(mid[:,None]-bb[None],axis=2),1);o=mid-bb[ii];o-=np.outer(o@fa,fa);first=np.arange(len(g2))%(2*20*6)<40
        if (g2[first]*o[first]).sum()<0:I[2*K*n:]=I[2*K*n:][:,::-1];g[2*K*n:]*=-1
    for k in range(3):np.add.at(N,I[:,k],g)
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;W=np.zeros((len(P),len(r.BN)));W[:,2]=1;q=P-c;add(name,P,N,np.stack([q@e1,q@np.cross(fa,e1)],1)*20,W,I,np.array(col))
cap('stump',np.where(~H)[0],1);cap('handcap',np.where(H)[0],-1)
# tubes that follow the arm: strips of linen round the stump, cords, a rolled sleeve
def frame(ax):x=nm(r.u-ax*(r.u@ax));return x,np.cross(ax,x)
def rad(o,ax,th,x,y):
    d=x*np.cos(th)+y*np.sin(th);h=bv.ray_cast(V(o+d*.12),V(-d));return min(.062,np.linalg.norm(np.array(h[0])-o)) if h[0] else .05
def tube(name,sts,M,off,uvs,wt,colf,closed=False):
    P=[];T=[];col=[];Ws=[]
    for si,(o,ax,rs) in enumerate(sts):
        x,y=frame(ax);rr=[rad(o,ax,k/M*2*np.pi,x,y) if rs is None else rs for k in range(M)];rr=np.array(rr);
        for _ in range(2):rr=(rr+np.roll(rr,1)+np.roll(rr,-1))/3
        for k in range(M+1):
            th=k/M*2*np.pi;d=x*np.cos(th)+y*np.sin(th);R_,z=off(si,k/M,rr[k%M]);P.append(o+d*R_+ax*z);T.append(uvs(si,k/M));col.append(colf(si,k/M));Ws.append(wt(P[-1]))
    P=np.array(P);n=len(sts);I=[]
    for s in range(n-1):
        for k in range(M):a_=s*(M+1)+k;I+=[[a_,a_+1,a_+M+2],[a_,a_+M+2,a_+M+1]]
    I=np.array(I);g=np.cross(P[I[:,1]]-P[I[:,0]],P[I[:,2]]-P[I[:,0]]);o0=np.array([s[0] for s in sts]);mid=P[I].mean(1);d=mid-o0[np.minimum(np.arange(len(I))//(2*M),n-1)]
    if (g*d).sum()<0:I=I[:,::-1];g=-g
    N=np.zeros_like(P)
    for k in range(3):np.add.at(N,I[:,k],g)
    for s in range(n):N[s*(M+1)]=N[s*(M+1)+M]=N[s*(M+1)]+N[s*(M+1)+M]
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-12;add(name,P,N,np.array(T),np.array(Ws),I,np.array(col))
one=lambda b:(lambda p,b=b:np.eye(len(r.BN))[b])
L=np.linalg.norm(w-e);S=72;st=[]
for s in range(S):
    t=-.115+s/(S-1)*.105;st.append((w+fa*min(t,-.026),fa,None))
def off(s,f,rr):
    t=-.115+s/(S-1)*.105;saw=((t/.0145+f+.13*np.sin(f*12.6+t*70))%1);b=rr+.0022+.0024*saw**.6;k=max(0,(t+.026)/.016)
    return (b*np.sqrt(max(0,1-min(1,k)**2)) ,min(1,k)*.02*(1+.12*np.sin(f*12)))
def bcol(s,f):
    t=s/(S-1);b=np.clip((t-.55)*2.4+.35*np.sin(f*9)+.2*np.sin(f*23+t*20),0,1);c=np.array([.60,.52,.40])*(1-b)+np.array([.20,.02,.015])*b;return [*c,1]
tube('bandage',st,44,off,lambda s,f:(f*.9,s/(S-1)*.42),one(2),bcol)
def cords(name,ts,R_):
    st=[];q=[]
    for t in ts:
        for k in range(9):a_=k/8*2*np.pi;st.append((w+fa*t,fa,None));q.append((R_*(1.+np.cos(a_))*.95,R_*np.sin(a_)))
    # separate rings: build each on its own
    for i,t in enumerate(ts):
        sub=st[i*9:i*9+9];qq=q[i*9:i*9+9];tube(name,sub,40,lambda s,f,rr:(rr+qq[s][0]-R_*.3,qq[s][1]+.0012*np.sin(f*6.283*2+i*2)),lambda s,f:(f*1.1,s/8*.1),one(2),lambda s,f:[.7,.6,.55,1])
cords('cord',[-.048,-.0535,-.062],.0021)
ua=nm(e-sh);Lu=np.linalg.norm(e-sh);st=[];pr=[]
roll=[(.0,.0025),(-.003,.006),(-.001,.0105),(.006,.0135),(.016,.014),(.026,.0135),(.031,.0105),(.029,.0075),(.032,.0095),(.040,.0125),(.050,.0125),(.056,.0095),(.055,.007)]+[(.06+.012*i,.0085+.0015*np.sin(i*1.7)) for i in range(22)]
for z,o in roll:st.append((e-ua*(.045+z),ua,None));pr.append(o)
def wsl(p):
    return r.W2[np.argsort(np.linalg.norm(Vx-p,axis=1))[:6]].mean(0)
def soff(s,f,rr):
    z=roll[s][0];return rr+pr[s]+.0025+.0016*np.sin(f*6.283*3+z*110)+.0012*np.sin(f*6.283*7+z*300)*(1 if s>3 else .5),0
tube('sleeve',st,64,soff,lambda s,f:(f*2.4,roll[s][0]*8+pr[s]*8),wsl,lambda s,f:[*(np.array([.36,.31,.25])*(.45 if pr[s]<.008 else 1)),1])
# file: json header, then the arrays
hd=dict(bones=r.BN,parents=r.PAR,heads=C(r.HEAD-w).round(6).tolist(),axes={k:C(v).round(5).tolist() for k,v in r.AX.items()},n=C(r.n).round(5).tolist(),a=C(r.a).round(5).tolist(),u=C(r.u).round(5).tolist(),grips=[dict(rad=g['rad'],A=g['A'],c=C(np.array(g['c'])-w).round(6).tolist(),d=C(np.array(g['d'])).round(6).tolist()) for g in json.load(open('grips.json'))],wounds=json.load(open('wounds.json')),parts=[]);blob=b''
def put(a_):
    global blob
    while len(blob)%4:blob+=b'\0'
    o=len(blob);blob+=a_.tobytes();return o
mg={}
for p in parts:mg.setdefault(p[0],[]).append(p)
for n,ps in mg.items():
    A=[np.concatenate([p[i] for p in ps]) for i in range(1,7)];o=0;I=[]
    for p in ps:I.append(p[7]+o);o+=len(p[1])
    I=np.concatenate(I).astype('<u4');nq=np.round(np.clip(A[1],-1,1)*32767).astype('<i2');nq=np.concatenate([nq,np.zeros((len(nq),1),'<i2')],1)
    hd['parts'].append(dict(name=n,nv=len(A[0]),ni=len(I),pos=put(A[0]),nor=put(nq),uv=put(A[2]),si=put(A[3]),sw=put(A[4]),col=put(A[5]),idx=put(I)));print(n,len(A[0]),len(I)//3)
h=json.dumps(hd,separators=(',',':')).encode();h+=b' '*(-len(h)%4);open('/home/claude/hollowmarch/game/assets/arms/arms.bin','wb').write(struct.pack('<I',len(h))+h+blob);print('bytes',len(h)+len(blob))
