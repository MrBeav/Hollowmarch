# Cut the left arm from the human base mesh (multires level 2 for the game, level 3 for baking), place joints, weight it.
from common import *
import glob,pickle
from scipy.sparse import coo_matrix,diags
from scipy.sparse.csgraph import connected_components
bpy.ops.wm.open_mainfile(filepath=glob.glob('/home/claude/art/hbm/**/*.blend',recursive=True)[0])
D=bpy.data;C=bpy.context;src=D.objects['GEO-body_male_realistic'];sc=D.scenes.new('S');C.window.scene=sc;src2=src.copy();src2.data=src.data;src2.parent=None;src2.matrix_world.identity();sc.collection.objects.link(src2)
def level(L):
    src2.modifiers[0].levels=L;C.view_layer.update();dg=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(src2.evaluated_get(dg))
    n=len(me.vertices);co=np.zeros(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3).astype(float)
    ed=np.zeros(len(me.edges)*2,'i');me.edges.foreach_get('vertices',ed);ed=ed.reshape(-1,2)
    sh=np.array([.19,.02,1.33]);ax=np.array([.38738626,-.22037577,-.89519071]);k=((co-sh)@ax>.1)&(co[:,0]>.2)&(co[:,2]>.6)
    e=ed[k[ed].all(1)];_,lab=connected_components(coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)),directed=False)
    s=lab==lab[co[:,0].argmax()];ix=np.where(s)[0];mp=-np.ones(n,int);mp[ix]=np.arange(len(ix))
    return co[ix],[[int(mp[v]) for v in p.vertices] for p in me.polygons if s[list(p.vertices)].all()],mp[ed[s[ed].all(1)]]
V3,F3,E3=level(3);V2,F2,E2=level(2);print(len(V3),len(V2),set(map(len,F2)))
R=pickle.load(open('fing.pkl','rb'))
def cl(f,s): r=R[f];xs=[q[0] for q in r];return np.array([np.interp(s,xs,[q[2][i] for q in r]) for i in range(3)])
nm=lambda v:v/np.linalg.norm(v)
a=nm(np.array([.42,-.11,.75])-np.array([.38,-.066,.875]));u=np.array([.42,-.165,.75])-np.array([.425,-.062,.728]);u=nm(u-a*(u@a));n=np.cross(u,a);n=n if n[0]>0 else -n
c0=np.array([.40,-.105,.80])
slab=lambda s:V3[abs((V3-c0)@a+s)<.002].mean(0)
J={};AX={}
J['wrist']=slab(.071);J['elbow']=V3[abs((V3-np.array([.19,.02,1.33]))@np.array([.38738626,-.22037577,-.89519071])-.255)<.004].mean(0)
sh=np.array([.19,.02,1.33]);J['shoulder']=J['elbow']+nm(np.array([.247,.012,1.222])-J['elbow'])*.29
J['twist']=J['wrist']*.55+J['elbow']*.45
for f,(dip,pip,L) in {'index':(.0275,.061,.043),'middle':(.029,.0645,.046),'ring':(.028,.063,.043),'little':(.0235,.0535,.036)}.items():
    p=cl(f,pip);w=cl(f,pip+.016);d=nm(w-p)
    fn=nm(p-cl(f,dip));ln=nm(n-fn*(n@fn))
    J[f+'3']=cl(f,dip)+ln*.001;J[f+'2']=p+ln*.001;J[f+'1']=p+nm(d*.55-a*.45)*L+ln*.0015
    J[f+'t']=cl(f,.008)-nm(cl(f,.02)-cl(f,.008))*.007
    AX[f]=nm(np.cross(fn*-1,ln)) # flips sign below
J['thumb3']=cl('thumb',.036);J['thumb2']=cl('thumb',.068);J['thumbt']=cl('thumb',.008)
J['thumb1']=J['wrist']+a*.017+u*.021-n*.006
for f in AX:
    fd=nm(J[f+'3']-J[f+'2']);ax=nm(np.cross(fd,-n));AX[f]=ax # rotating fd about ax moves it toward -n
print({k:v.round(3).tolist() for k,v in J.items()});print('a',a.round(3),'u',u.round(3),'n',n.round(3))
# thumb nail normal: flattest dorsal patch near the tip = direction with most agreeing normals
m=bpy.data.meshes.new('q');m.from_pydata(V3.tolist(),[],F3);m.update();N3=np.array([v.normal for v in m.vertices])
td=nm(J['thumbt']-J['thumb3']);q=np.linalg.norm(V3-J['thumbt'],axis=1)<.013
best=max(((N3[q]@nm(d)>.985).sum(),tuple(nm(d))) for d in N3[q][::5] if abs(d@td)<.4);nt=np.array(best[1]);nt=nm(nt-td*(nt@td));print('thumb nail',best,nt.round(3), nt@n,nt@u,nt@a)
AX['thumb']=nm(np.cross(td,-nt))
BN=['upper','fore','twist','hand']+[f+str(i) for f in('thumb','index','middle','ring','little') for i in(1,2,3)]
PAR=[-1,0,1,1]+[p for f in range(5) for p in(3,4+f*3,5+f*3)]
HEAD=[J['shoulder'],J['elbow'],J['twist'],J['wrist']]+[J[b] for b in BN[4:]]
def weights(X,E,scale):
    N=len(X);W=np.zeros((N,len(BN)));A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(N,N)).tocsr();A=diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
    def sm(w,k):
        for _ in range(int(k*scale)):w=.4*w+.6*(A@w)
        return w
    # which finger owns a vertex: nearest finger polyline
    def dseg(p,q):
        d=q-p;t=np.clip(((X-p)@d)/(d@d),0,1);return np.linalg.norm(X-p-t[:,None]*d,axis=1)
    fs=['thumb','index','middle','ring','little'];ds=[]
    for f in fs:
        pts=[J[f+'1'],J[f+'2'],J[f+'3'],J[f+'t']]
        ds.append(np.min([dseg(pts[i],pts[i+1]) for i in range(3)],0))
    own=np.argmin(ds,0)
    left=np.ones(N);
    for i,f in enumerate(fs):
        p=[J[f+'1'],J[f+'2'],J[f+'3'],J[f+'t']];o=own==i
        d1=nm(p[1]-p[0]);b2=nm(nm(p[2]-p[1])+d1);b3=nm(nm(p[3]-p[2])+nm(p[2]-p[1]))
        k0=.004 if f!='thumb' else .006
        s1=o&((X-p[0])@d1>k0)
        if f=='thumb': s1&=ds[0]<.021
        w1=sm(s1.astype(float),14 if f!='thumb' else 26)
        w2=sm((o&((X-p[1])@b2>0)).astype(float),7 if f!='thumb' else 10);w3=sm((o&((X-p[2])@b3>0)).astype(float),6)
        w1=np.maximum(w1,w2);w2=np.maximum(w2,w3)
        W[:,4+i*3]=w1-w2;W[:,5+i*3]=w2-w3;W[:,6+i*3]=w3
    fg=W.sum(1);W/=np.maximum(fg,1)[:,None];fg=np.minimum(fg,1)
    fa=nm(J['wrist']-J['elbow']);t=(X-J['elbow'])@fa;L=np.linalg.norm(J['wrist']-J['elbow'])
    ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    h=ss((t-L+.018)/.036)*(1-fg);tw=ss((t-L*.25)/(L*.6));ua=nm(J['elbow']-J['shoulder']);el=ss(((X-J['elbow'])@nm(ua+fa)+.03)/.06)
    r=1-fg-h;W[:,3]=h;W[:,2]=r*tw*el;W[:,1]=r*(1-tw)*el;W[:,0]=r*(1-el);return W/W.sum(1,keepdims=True)
W2=weights(V2,E2,1);W3=weights(V3,E3,4)
pickle.dump(dict(V2=V2,F2=F2,E2=E2,W2=W2,V3=V3,F3=F3,E3=E3,W3=W3,J=J,AX=AX,BN=BN,PAR=PAR,HEAD=np.array(HEAD),a=a,u=u,n=n,nt=nt),open('rig.pkl','wb'))
