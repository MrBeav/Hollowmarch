# belt, pouch and strap; weights; fold shading; one binary for the game
from common import *
import bmesh,json,struct
from mathutils.bvhtree import BVHTree
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
bpy.ops.wm.open_mainfile(filepath='/home/claude/art/body/w3.blend');C=bpy.context;D=bpy.data
for o in list(D.objects):
    if o.name.split('.')[0] in('body','under'):D.objects.remove(o)
with D.libraries.load('/home/claude/art/body/boots.blend') as (f,t):t.objects=f.objects
for o in t.objects:
    if o and o.type=='MESH':C.scene.collection.objects.link(o)
def sel(o): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
def apply(o,*ms):
    sel(o)
    for t,k in ms:
        m=o.modifiers.new(t,t)
        for a,v in k.items():setattr(m,a,v)
    bpy.ops.object.convert(target='MESH');return C.object
ss=lambda a,b_,x:np.clip((x-a)/(b_-a),0,1)**2*(3-2*np.clip((x-a)/(b_-a),0,1))
def pts(o):return np.array([v.co for v in o.data.vertices])
def tri(o):
    me=o.data;me.calc_loop_triangles();lt=me.loop_triangles;return np.array([t.vertices for t in lt]),np.array([t.loops for t in lt])
def lap(o,k,f=.5):apply(o,('SMOOTH',dict(iterations=k,factor=f)))
S=D.objects['shirt'];T=D.objects['trousers'];K=D.objects['cowl'];[apply(q,('SMOOTH',dict(iterations=2)),('SUBSURF',dict(levels=1))) for q in(S,T,K)]
def bvh(o):me=o.data;return BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons])
Sb=bvh(S)
def hit(a,z,off=0):
    d=V((math.sin(a),-math.cos(a),0));h=Sb.ray_cast(V((0,-.01,z))+d*.6,-d)
    return h[0]+d*off,d
def newmesh(name,v,f):return mesh(name,v,f)
# ---- belt
n=120;rad=[]
for i in range(n):
    a=i/n*2*math.pi;r=max((hit(a,z)[0]-V((0,-.01,z))).length for z in(.965,.98,.995,1.005));rad.append(r)
rad=np.array(rad)
for _ in range(5):rad=np.maximum((np.roll(rad,1)+2*rad+np.roll(rad,-1))/4,rad-.0015)
vs=[];prof=[(-.021,.000),(-.022,.0035),(-.019,.0056),(.019,.0056),(.022,.0035),(.021,.000)]
for i in range(n):
    a=i/n*2*math.pi
    for z,e in prof:vs.append((math.sin(a)*(rad[i]+e),-.01-math.cos(a)*(rad[i]+e),.985+z+.004*math.sin(a+.6)))
m_=len(prof);belt=newmesh('belt',vs,[(i*m_+j,((i+1)%n)*m_+j,((i+1)%n)*m_+j+1,i*m_+j+1) for i in range(n) for j in range(m_-1)])
def onbelt(a,e=0):k=a/(2*math.pi)*n;i=int(k)%n;r=rad[i];return V((math.sin(a)*(r+e),-.01-math.cos(a)*(r+e),.985+.004*math.sin(a+.6))),V((math.sin(a),-math.cos(a),0))
def put(o,p,d):o.matrix_world=mathutils.Matrix.Translation(p)@d.to_track_quat('Z','Y').to_matrix().to_4x4();sel(o);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);o.data.shade_smooth();return o
p,d=onbelt(.0,.009)
bpy.ops.mesh.primitive_torus_add(major_radius=.034,minor_radius=.0042,major_segments=28,minor_segments=10);u=C.object;u.data.transform(mathutils.Matrix.Diagonal((.92,1.0,1,1)));u.name='metal_b1';put(u,p,d)
bpy.ops.mesh.primitive_cylinder_add(radius=.003,depth=.066,vertices=10);u=C.object;u.name='metal_b2';u.data.transform(mathutils.Matrix.Rotation(math.pi/2,4,'Y'));put(u,p+d*.003,d)
# the loose end, passed under and hanging
vs=[];L=16
for i in range(L+1):
    q=i/L;x=.032+.028*ss(0,.25,q);z=1.004-.17*ss(.12,1,q)-.02*q;y0=onbelt(math.atan2(x,.13),.011+.004*math.sin(q*3))[0].y;pp=Sb.ray_cast(V((x,-.6,z)),V((0,1,0)))[0]
    y=min(y0 if q<.3 else 9,(pp.y if pp else y0)-.0075);w=.015*(1-.55*ss(.9,1,q))
    for sx,sy in((-w,0),(-w,-.003),(w,-.003),(w,0)):vs.append((x+sx*(1-.7*(1-ss(0,.2,q))),y+sy,z+(sx*.9 if q<.12 else 0)))
newmesh('belt_end',vs,[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(L) for j in range(4)])
# pouch on his right, vial loops on his left
def box(name,size,p,d,bev=.012,sub=2,pinch=None):
    bpy.ops.mesh.primitive_cube_add(size=1);u=C.object;u.name=name;u.data.transform(mathutils.Matrix.Diagonal((*size,1)));bm=bmesh.new();bm.from_mesh(u.data);bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True)
    if pinch:
        for v in bm.verts:pinch(v.co)
    bm.to_mesh(u.data);bm.free();apply(u,('BEVEL',dict(width=bev,segments=3,limit_method='ANGLE')),('SUBSURF',dict(levels=1)));return put(C.object,p,d)
p,d=onbelt(-1.02,.030)
def pch(c):k=ss(-.06,.05,c.y);c.x*=1.10-.2*k;c.z*=1.12-.45*k;c.z+=.004*math.sin(c.x*70)
box('leather_p1',(.098,.115,.046),p-V((0,0,.055)),d,.014,1,pch)
def flap(c):
    c.z+=.0;k=ss(-.02,-.05,c.y);c.x*=1-.28*k
q=box('leather_p2',(.106,.082,.010),p+d*.0255-V((0,0,.030)),d,.004,1,flap);bpy.ops.mesh.primitive_uv_sphere_add(radius=.0068,segments=14,ring_count=8);u=C.object;u.name='metal_p';put(u,p+d*.033-V((0,0,.056)),d)
vi=[]
for j,a in enumerate((.62,.86,1.10)):
    p,d=onbelt(a,.0245);vi.append((p-V((0,0,.018)),a))
    for h in(-.004,.018):
        k=18;vs=[]
        for i in range(k+1):
            t=-2.2+4.4*i/k;s_=V((math.cos(a),math.sin(a),0))
            for r,z in((.0262,-.006),(.0290,-.006),(.0290,.006),(.0262,.006)):vs.append(p+s_*math.sin(t)*r*1.02+d*math.cos(t)*r+V((0,0,h+z-.012)))
        newmesh(f'leather_v{j}{h}',vs,[(i*4+q_,i*4+(q_+1)%4,(i+1)*4+(q_+1)%4,(i+1)*4+q_) for i in range(k) for q_ in range(4)])
# strap across the chest, from the right shoulder to the left hip and round the back
path=[]
def surf_(o,d_):h=Sb.ray_cast(V(o),V(d_));return (h[0],h[1]) if h[0] else (None,None)
N=150;vs=[];cs=[]
for i in range(N):
    a=i/N*2*math.pi # the plane through right shoulder and left hip
    e1=V((-.60,0,.80)).normalized();e2=V((0,-1,0));dd=e1*math.cos(a)+e2*math.sin(a);o=V((.028,-.005,1.215));h=surf_(o+dd*.7,-dd)
    cs.append((h[0],h[1]) if h[0] else cs[-1])
P=np.array([c[0] for c in cs]);Nn=np.array([c[1] for c in cs])
R_=np.linalg.norm(P-np.array([.028,-.005,1.215]),axis=1);U_=(P-np.array([.028,-.005,1.215]))/R_[:,None]
for _ in range(6):R_=np.maximum((np.roll(R_,1)+2*R_+np.roll(R_,-1))/4,R_-.002)
P=np.array([.028,-.005,1.215])+U_*R_[:,None]
for i in range(N):
    t=V(P[(i+1)%N]-P[i-1]).normalized();o=V(U_[i]);sd=t.cross(o).normalized();on=sd.cross(t).normalized();on=on if on.dot(o)>0 else -on
    for w,e in((-.0165,.001),(-.0165,.0085),(-.014,.0105),(.014,.0105),(.0165,.0085),(.0165,.001)):vs.append(V(P[i])+sd*w+on*e)
Kb=bvh(K);under=[Kb.ray_cast(V(P[i])-V(U_[i])*.03,V(U_[i]),.075)[0] is not None for i in range(N)]
newmesh('leather_strap',vs,[(i*6+j,((i+1)%N)*6+j,((i+1)%N)*6+j+1,i*6+j+1) for i in range(N) if not (under[i] and under[(i+1)%N]) for j in range(5)])
i=int(N*.36);t=V(P[i+1]-P[i-1]).normalized();o=V(U_[i]);bpy.ops.mesh.primitive_torus_add(major_radius=.022,minor_radius=.0027,major_segments=4,minor_segments=8);u=C.object;u.data.transform(mathutils.Matrix.Rotation(math.pi/4,4,'Z'));u.name='metal_s';q=mathutils.Matrix((t.cross(o),t,o)).transposed().to_4x4();u.matrix_world=mathutils.Matrix.Translation(V(P[i])+o*.0125)@q;sel(u);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);u.data.shade_smooth()
# ---- bones and automatic weights on the bare body
b=np.load('base.npz');Bv,Bf=b['V1'].astype(float),b['F1'];man=mesh('man',Bv,Bf)
BN=['pelvis','spine','chest','neck','uL','uR','tL','sL','fL','oL','tR','sR','fR','oR'];PAR=[-1,0,1,2,2,2,0,6,7,8,0,10,11,12]
J=dict(pelvis=(0,.0,.95),spine=(0,.012,1.06),chest=(0,.02,1.20),neck=(0,.005,1.41),uL=(.19,.02,1.33),tL=(.09,.0,.905),sL=(.131,.005,.475),fL=(.172,.052,.085),oL=(.212,-.058,.024))
tail=dict(pelvis=J['spine'],spine=J['chest'],chest=(0,.01,1.40),neck=(0,-.03,1.66),uL=(.300,-.042,1.075),tL=J['sL'],sL=J['fL'],fL=J['oL'],oL=(.236,-.105,.018))
for k in('u','t','s','f','o'):
    J[k+'R']=(-J[k+'L'][0],)+J[k+'L'][1:];tail[k+'R']=(-tail[k+'L'][0],)+tail[k+'L'][1:]
ar=D.armatures.new('a');A=D.objects.new('a',ar);C.scene.collection.objects.link(A);sel(A);bpy.ops.object.mode_set(mode='EDIT')
for n_ in BN+['wL','wR']:
    e=ar.edit_bones.new(n_)
    if n_[0]=='w':s_=1 if n_=='wL' else -1;e.head=(s_*.300,-.042,1.075);e.tail=(s_*.42,-.10,.76);e.parent=ar.edit_bones['u'+n_[1]]
    else:e.head=J[n_];e.tail=tail[n_]
bpy.ops.object.mode_set(mode='OBJECT');bpy.ops.object.select_all(action='DESELECT');man.select_set(True);A.select_set(True);C.view_layer.objects.active=A;bpy.ops.object.parent_set(type='ARMATURE_AUTO')
names=[g.name for g in man.vertex_groups];W=np.zeros((len(Bv),len(BN)))
for v in man.data.vertices:
    for g in v.groups:
        k=names[g.group];k={'wL':'uL','wR':'uR'}.get(k,k);W[v.index,BN.index(k)]+=g.weight
W/=np.maximum(W.sum(1,keepdims=True),1e-6);print('weights',W.sum(0).round())
kd=cKDTree(Bv);ix=lambda n_:BN.index(n_)
def nearW(p,k=10,src=(kd,W)):d_,i_=src[0].query(p,k=k);w=1/(d_+.003)**2;w/=w.sum(1,keepdims=True);return (src[1][i_]*w[...,None]).sum(1)
def smoothW(w,F,n_,k):
    e=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]);A_=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n_,n_)).tocsr();A_.data[:]=1;A_=diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1))@A_
    for _ in range(k):w=.4*w+.6*(A_@w)
    return w
def hem(p,w,z0=.945,z1=.74,m=.82):
    f=ss(z0,z1,p[:,2])*m;l=ss(-.075,.075,p[:,0]);g=np.zeros_like(w);g[:,0]=1-f;g[:,ix('tL')]=f*l;g[:,ix('tR')]=f*(1-l);k=ss(1.0,.955,p[:,2])[:,None];return w*(1-k)+g*k
fd=np.array([.066,-.15,0.]);fd/=np.linalg.norm(fd)
def bootW(p):
    w=np.zeros((len(p),len(BN)));s_=np.where(p[:,0]>0,1.,-1.);q=p.copy();q[:,0]=abs(q[:,0]);t=(q-np.array([.172,.052,0]))@fd;sh=ss(.085,.165,p[:,2]+.12*np.maximum(t,0)*0);to=ss(.095,.150,t)*(1-sh)
    for L_,m in(('L',s_>0),('R',s_<0)):w[m,ix('s'+L_)]=sh[m];w[m,ix('o'+L_)]=to[m];w[m,ix('f'+L_)]=(1-sh-to)[m]
    return w
# ---- collect parts
allm=[o for o in D.objects if o.type=='MESH' and o is not man];parts={}
VV=[];FF=[];o0=0
for o in allm+[man]:
    p=pts(o);F,_=tri(o)
    if o is man:F=F[(p[F].mean(1)[:,2]<1.5)&(abs(p[F].mean(1)[:,0])<.2)&(p[F].mean(1)[:,2]>.4)]
    VV+=p.tolist();FF+=(F+o0).tolist();o0+=len(p)
occ=BVHTree.FromPolygons(VV,FF);rng=np.random.default_rng(1);dirs=rng.normal(size=(40,3));dirs/=np.linalg.norm(dirs,axis=1)[:,None]
def ao(p,n_,far=.13):
    out=np.zeros(len(p))
    for i in range(len(p)):
        o=V(p[i]+n_[i]*.0025);h=0;c=0
        for d_ in dirs:
            k=d_@n_[i]
            if k<.05:continue
            c+=k;r=occ.ray_cast(o,V(d_),far)
            if r[0] is not None:h+=k*(1-r[3]/far)**.5
        out[i]=1-h/max(c,1e-6)
    return out
nz=lambda p,s,k=0.:np.sin(p@np.array([31,17,9])*s+k)*np.sin(p@np.array([-12,26,21])*s+k*2)+.5*np.sin(p@np.array([9,-31,38])*s*2.1+k*3)
def add(part,o,w,uvs,tint):
    me=o.data;p=pts(o);F,Lp=tri(o);n_=np.array([v.normal for v in me.vertices]);
    if uvs=='box':
        a=np.argmax(abs(n_),1);U=np.where((a==0)[:,None],p[:,[1,2]],np.where((a==1)[:,None],p[:,[0,2]],p[:,[0,1]]))*4.;key=np.arange(len(p));vi_=np.arange(len(p));I=F;uv=U
    else:
        l=np.zeros(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',l);l=l.reshape(-1,2);a3=np.linalg.norm(np.cross(p[F[:,1]]-p[F[:,0]],p[F[:,2]]-p[F[:,0]]),axis=1);q=l[Lp];a2=abs((q[:,1,0]-q[:,0,0])*(q[:,2,1]-q[:,0,1])-(q[:,1,1]-q[:,0,1])*(q[:,2,0]-q[:,0,0]));k=np.sqrt(np.median(a3)/max(np.median(a2),1e-12));l=l*k*uvs
        vid=np.array([x.vertex_index for x in me.loops]);kk=np.concatenate([vid[:,None],np.round(l*2e4)],1);_,first,inv=np.unique(kk,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();vi_=vid[first];uv=l[first];I=inv[Lp]
    g=ao(p,n_);col=np.clip(tint(p,n_,g),0,1);w=np.maximum(w,0);w/=w.sum(1,keepdims=True)
    parts.setdefault(part,[]).append((p[vi_],n_[vi_],uv,w[vi_],col[vi_],I));print(part,o.name,len(vi_),len(I),flush=True)
def cloth(base,grime):
    def f(p,n_,g):
        q=(.30+.70*g**1.25)*(.90+.10*nz(p,1.3));c=np.repeat(q[:,None],4,1);k=np.clip(grime(p)*(.75+.4*nz(p,2.3,1.)),0,1)[:,None];c[:,:3]=c[:,:3]*(1-k)+c[:,:3]*np.array(base)*k;c[:,3]=1;return c
    return f
def dec(o,r):apply(o,('DECIMATE',dict(ratio=r)));o.data.shade_smooth()
p=pts(T);F,_=tri(T);w=smoothW(nearW(p),F,len(p),8);Tw_=(p,w);TW=(cKDTree(p),w)
p=pts(S);F,_=tri(S);w=smoothW(nearW(p),F,len(p),10);h_=smoothW(nearW(p,14,TW),F,len(p),14);k=ss(.965,.865,p[:,2])[:,None]*(np.hypot(p[:,0],p[:,1])<.24)[:,None];w=w*(1-k)+h_*k;k=np.exp(-((p[:,2]-.985)/.024)**2)[:,None]*(np.hypot(p[:,0],p[:,1])<.21)[:,None];g_=np.zeros_like(w);g_[:,0]=1;w=w*(1-k)+g_*k;Sw=(cKDTree(p),w)
add('shirt',S,w,6.,cloth((.42,.33,.25),lambda p:ss(.86,.72,p[:,2])*.9+ss(1.02,.97,p[:,2])*ss(.93,.96,p[:,2])*.7+.22))
p,w=Tw_;add('trousers',T,w,8.,cloth((.55,.45,.36),lambda p:ss(.62,.46,p[:,2])*ss(.40,.46,p[:,2])*.9+.2))
p=pts(K);w=nearW(p,8,Sw);k=ss(1.41,1.47,p[:,2])[:,None]*.6;g_=np.zeros_like(w);g_[:,3]=1;w=w*(1-k)+g_*k;add('cowl',K,w,9.,cloth((.5,.4,.35),lambda p:0*p[:,2]+.25))
mud=lambda p:np.clip(ss(.13,.02,p[:,2])*1.0+ss(.34,.1,p[:,2])*.35,0,1)
def leather(dark=1.):
    def f(p,n_,g):
        q=(.32+.68*g)*(.86+.14*nz(p,1.8))*dark;c=np.repeat(q[:,None],4,1);m=np.clip(mud(p)*(.6+.55*nz(p,3.1)),0,1)[:,None]*.75;c[:,:3]=c[:,:3]*(1-m)+q[:,None]*np.array([.74,.66,.55])*m;c[:,3]=1;return c
    return f
for o in allm:
    n_=o.name
    if n_.startswith('boot'):dec(o,.42);add('boots',o,bootW(pts(o)),'box',leather())
    elif n_[:4] in('cuff','stra'):add('boots',o,bootW(pts(o)),'box',leather(.62 if n_[0]=='s' else .82))
    elif n_[:4] in('sole','heel','fore'):q=pts(o);w=bootW(q);w[:,[ix('sL'),ix('sR')]]=0;add('boots',o,w,'box',leather(.34))
    elif n_.startswith('metal') and n_[5] in 'LR':add('metal',o,bootW(pts(o)),'box',lambda p,n_,g:np.ones((len(p),4)))
    elif n_ in('belt','belt_end') or n_[:9] in('leather_p','leather_v') or n_ in('metal_b1','metal_b2','metal_p'):
        q=pts(o);w=np.zeros((len(q),len(BN)));w[:,0]=1
        if n_[:9]=='leather_v':w[:]=nearW(np.array([vi[int(n_[9])][0]]),90,Sw)
        if n_[:9]=='leather_p' or n_=='metal_p':w=nearW(q,220,Sw)
        if n_=='belt_end':k=ss(.975,.93,q[:,2])[:,None];w=w*(1-k)+nearW(q,10,Sw)*k
        add('metal' if n_[0]=='m' else 'leather',o,w,'box',leather(.75 if n_.startswith('belt') else 1.) if n_[0]!='m' else (lambda p,n_,g:np.ones((len(p),4))))
    elif n_ in('leather_strap','metal_s'):add('leather' if n_[0]=='l' else 'metal',o,nearW(pts(o),12,Sw),'box',leather(.7) if n_[0]=='l' else (lambda p,n_,g:np.ones((len(p),4))))
# neck stub, and a head in a hood for the shadow only
def sub(name,keep,scale=None,r=1.):
    F=Bf[keep[Bf].all(1)];i=np.unique(F);m=np.zeros(len(Bv),int);m[i]=np.arange(len(i));o=mesh(name,Bv[i],m[F]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]);bm.to_mesh(o.data);bm.free();return apply(o,('TRIANGULATE',{}),('DECIMATE',dict(ratio=r)))
o=sub('neck_',(Bv[:,2]>1.36)&(Bv[:,2]<1.475)&(abs(Bv[:,0])<.10),r=.6);w=np.zeros((len(o.data.vertices),len(BN)));w[:,3]=1;add('neck',o,w,'box',lambda p,n_,g:np.concatenate([np.array([.42,.25,.17])*(.25+.75*g[:,None])*(1-.75*ss(.9,1.,n_[:,2:3])),np.ones((len(p),1))],1))
o=sub('head_',Bv[:,2]>1.44,r=.12);q=pts(o);c=np.array([0,-.045,1.58]);q=c+(q-c)*1.13
for v,x in zip(o.data.vertices,q):v.co=x
w=np.zeros((len(q),len(BN)));w[:,3]=1;add('shade',o,w,'box',lambda p,n_,g:np.ones((len(p),4)))
# ---- where he can be cut
Tb=bvh(T);sp=[]
for z_,x_,s_ in[('legs',.105,.74),('legs',-.115,.69),('legs',.13,.575),('legs',-.125,.53),('belly',.06,1.075),('belly',-.075,1.03),('belly',.01,.90),('chest',.095,1.235),('chest',-.085,1.27),('chest',-.115,1.15)]:
    h=(Tb if z_=='legs' else Sb).ray_cast(V((x_,-.7,s_)),V((0,1,0)))[0];sp.append(dict(z=z_,p=[round(h.x,4),round(h.z,4),round(-h.y,4)]))
CC=lambda p:np.stack([p[...,0],p[...,2],-p[...,1]],-1);arm=np.array(tail['uL'])-np.array(J['uL'])
hd=dict(bones=BN,parents=PAR,heads=CC(np.array([J[k] for k in BN],float)).round(5).tolist(),arm=[CC(arm).round(4).tolist(),(CC(arm)*[-1,1,1]).round(4).tolist()],toe=round(float(math.atan2(.066,.15)),4),spots=sp,vials=[dict(p=CC(np.array(p)).round(4).tolist(),a=a,w=[[int(i_),round(float(x_),4)] for i_,x_ in enumerate(nearW(np.array([p]),90,Sw)[0]) if x_>.004]) for p,a in vi],parts=[]);blob=b''
def putb(a):
    global blob
    while len(blob)%4:blob+=b'\0'
    o=len(blob);blob+=a.tobytes();return o
def top4(W_):
    i=np.argsort(-W_,1)[:,:4];q=np.take_along_axis(W_,i,1);q/=q.sum(1,keepdims=True);b_=np.round(q*255).astype(int);b_[:,0]+=255-b_.sum(1);return i.astype(np.uint8),b_.astype(np.uint8)
for n_,l in parts.items():
    P,N,U,W_,Co=[np.concatenate([q[i] for q in l]) for i in range(5)];I=[];o=0
    for q in l:I.append(q[5]+o);o+=len(q[0])
    I=np.concatenate(I).astype('<u4').ravel();nq=np.concatenate([np.round(np.clip(CC(N),-1,1)*32767),np.zeros((len(N),1))],1).astype('<i2');si,sw=top4(W_);U[:,1]*=-1
    hd['parts'].append(dict(name=n_,nv=len(P),ni=len(I),pos=putb(CC(P).astype('<f4')),nor=putb(nq),uv=putb(U.astype('<f4')),si=putb(si),sw=putb(sw),col=putb((Co*255).astype(np.uint8)),idx=putb(I)));print(n_,len(P),len(I)//3)
h=json.dumps(hd,separators=(',',':')).encode();h+=b' '*(-len(h)%4);import os;os.makedirs('/home/claude/hollowmarch/game/assets/body',exist_ok=True);open('/home/claude/hollowmarch/game/assets/body/body.bin','wb').write(struct.pack('<I',len(h))+h+blob);print('bytes',len(h)+len(blob))
D.objects.remove(man);D.objects.remove(A);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/body/done.blend')
