# dress him: trousers, boots, shirt, cowl. Cloth is cut from offset copies of his skin, made a little too big, and dropped on him
from common import *
import bmesh,time,sys
from mathutils.bvhtree import BVHTree
reset();C=bpy.context;D=bpy.data;b=np.load('base.npz');V1,F1,U1=b['V2'].astype(float),b['F2'],b['U2'].astype(float)
def sel(o): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
def adj(n,F):
    from scipy.sparse import coo_matrix,diags
    e=np.concatenate([F[:,[i,(i+1)%F.shape[1]]] for i in range(F.shape[1])]);A=coo_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),(n,n)).tocsr();A.data[:]=1;return diags(1/np.maximum(np.asarray(A.sum(1)).ravel(),1))@A
def normals(v,F):
    n=np.zeros_like(v);g=np.cross(v[F[:,2]]-v[F[:,0]],v[F[:,3]]-v[F[:,1]]) if F.shape[1]==4 else np.cross(v[F[:,1]]-v[F[:,0]],v[F[:,2]]-v[F[:,0]])
    for k in range(F.shape[1]):np.add.at(n,F[:,k],g)
    return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
def light(o,r=.3): # a thinned copy for later layers to rest on
    p=o.copy();p.data=o.data.copy();C.scene.collection.objects.link(p);p.name='under';sel(p);m=p.modifiers.new('d','DECIMATE');m.ratio=r;bpy.ops.object.convert(target='MESH');p.modifiers.new('c','COLLISION');p.collision.thickness_outer=.003;p.collision.cloth_friction=12;return p
def body(name='body',thick=.004):
    v,f=b['V1'].astype(float),b['F1'];k=(v[:,2]<1.56)&~((abs(v[:,0])>.31)&(v[:,2]>.5));k&=~((v[:,2]<.27));f=f[k[f].all(1)];i=np.unique(f);mp=np.zeros(len(v),int);mp[i]=np.arange(len(i));o=mesh(name,v[i],mp[f]);print('collider',len(i),flush=True);o.modifiers.new('c','COLLISION');o.collision.thickness_outer=thick;o.collision.cloth_friction=8;o.collision.damping=.7;return o
def cut(keep,off,smooth):
    F=F1[keep[F1].all(1)];ix=np.unique(F);mp=-np.ones(len(V1),int);mp[ix]=np.arange(len(ix));A=adj(len(V1),F1);v=V1.copy();
    for _ in range(smooth):v=v*.4+(A@v)*.6
    v=v+normals(V1,F1)*off;return v[ix],mp[F],U1[keep[F1].all(1)],ix
def loops(F):
    e={}
    for f in F:
        for k in range(4):e[(f[k],f[(k+1)%4])]=1
    n={a:c for a,c in e if (c,a) not in e};out=[]
    while n:
        s=next(iter(n));l=[s];c=n.pop(s)
        while c!=s and c in n:l.append(c);c=n.pop(c)
        out.append(l)
    return out
def extend(v,F,U,loop,rows,step): # grow an open edge row by row; step(points,row)->points
    v=list(map(np.array,v));F=F.tolist();U=U.tolist();prev=loop;P=np.array([v[i] for i in loop])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.roll(P,-1,0)-P,axis=1))]
    for r in range(rows):
        Q=step(P,r);st=len(v);v+=list(Q);n=len(loop);d=np.linalg.norm(Q-P,axis=1).mean()
        for k in range(n):
            k2=(k+1)%n;F.append([prev[k2],prev[k],st+k,st+k2]);U.append([[s[k+1]*.5+3,r*.004+3],[s[k]*.5+3,r*.004+3],[s[k]*.5+3,(r+1)*.004+3],[s[k+1]*.5+3,(r+1)*.004+3]])
        prev=[st+k for k in range(n)];P=Q
    return np.array(v),np.array(F),np.array(U)
def obj(name,v,F,U):
    o=mesh(name,v,F);l=o.data.uv_layers.new(name='UVMap');l.data.foreach_set('uv',np.asarray(U,np.float32).ravel());return o
def sim(o,frames,pin,mass=.3,bend=.5,grow=.06,stiff=15,q=5,gap=.004):
    sel(o);g=o.vertex_groups.new(name='pin')
    for i,w in enumerate(pin):
        if w>0:g.add([i],float(w),'REPLACE')
    c=o.modifiers.new('cloth','CLOTH');s=c.settings;s.quality=q;s.mass=mass;s.tension_stiffness=stiff;s.compression_stiffness=stiff;s.shear_stiffness=4;s.bending_stiffness=bend;s.air_damping=1.5;s.vertex_group_mass='pin';s.shrink_min=-grow
    cs=c.collision_settings;cs.distance_min=gap;cs.use_self_collision=True;cs.self_distance_min=.004;cs.collision_quality=3;c.point_cache.frame_end=frames;t=time.time()
    for f in range(1,frames+1):C.scene.frame_set(f)
    me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get()));o.modifiers.clear();o.data=me;print(o.name,len(me.vertices),'simulated',round(time.time()-t),'s',flush=True)
ss=lambda a,b_,x:np.clip((x-a)/(b_-a),0,1)**2*(3-2*np.clip((x-a)/(b_-a),0,1))
sh=np.array([.19,.02,1.33]);ax=np.array([.38738626,-.22037577,-.89519071]);armt=(np.abs(V1)*[1,0,0]+V1*[0,1,1]-sh)@ax;arm=(abs(V1[:,0])>.195)&(V1[:,2]>.6)&(V1[:,2]<1.3)
Bd=body()
# ---- patterns on an even weave
def apply(o,*ms):
    sel(o)
    for t_,k in ms:
        m=o.modifiers.new(t_,t_)
        for a,v in k.items():setattr(m,a,v)
    bpy.ops.object.convert(target='MESH');return C.object
def join(l):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.select_set(True)
    C.view_layer.objects.active=l[0];bpy.ops.object.join();return C.object
def slicepl(o,co,no):
    bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=co,plane_no=no,clear_outer=True);
    bmesh.ops.dissolve_degenerate(bm,edges=bm.edges[:],dist=.003);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(o.data);bm.free()
def tube(name,rings):
    k=len(rings[0]);n=len(rings);o=mesh(name,[p for r in rings for p in r],[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n-1) for i in range(k)]);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.holes_fill(bm,edges=bm.edges[:]);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();return o
def hullr(P,c,g):
    q=P-c;return np.array([ (q@np.array([math.cos(x),math.sin(x)])).max() for x in g]) # support function: bridges every hollow
G=np.linspace(0,2*np.pi,72,endpoint=False);CS=np.stack([np.cos(G),np.sin(G)],1)
def rings(sel_,zs,c,extra):
    R=[]
    for z in zs:
        q=V1[sel_&(abs(V1[:,2]-z)<.008)][:,:2];h=hullr(q,c(z),G);r=np.array([min(h[j]/max(CS[i]@CS[j],1e-3) for j in range(72) if CS[i]@CS[j]>.2) for i in range(72)]);R.append(r)
    R=np.array(R)
    for _ in range(5):R[1:-1]=(R[:-2]+2*R[1:-1]+R[2:])/4
    return [[(c(z)[0]+CS[i,0]*(R[j,i]+extra(z,G[i])),c(z)[1]+CS[i,1]*(R[j,i]+extra(z,G[i])),z) for i in range(72)] for j,z in enumerate(zs)]
def uvs(o,fn): # wound round the limb it covers; a triangle that crosses the seam is unwrapped whole
    me=o.data;l=me.uv_layers.get('UVMap') or me.uv_layers.new(name='UVMap');co=np.array([v.co for v in me.vertices])
    for p in me.polygons:
        u=np.array(fn(co[list(p.vertices)],np.array(p.center)));W_=u[:,2].mean();a=u[:,0];a=np.where(a-a[0]>np.pi,a-2*np.pi,np.where(a-a[0]<-np.pi,a+2*np.pi,a))
        for li,x,y in zip(p.loop_indices,a*W_,u[:,1]):l.data[li].uv=(x,y)
def P_(o):return np.array([v.co for v in o.data.vertices])
# ---- trousers
hips=~arm;zs=np.linspace(1.03,.83,12);t0=tube('hip',rings(hips,zs,lambda z:np.array([0,-.01]),lambda z,a:.013));legs=[]
for s_ in(1,-1):
    side=~arm&(V1[:,0]*s_>.0);cx=lambda z,s_=s_:np.array([s_*np.interp(z,[.30,.47,.75,.88],[.158,.131,.098,.088]),np.interp(z,[.30,.47,.75,.88],[.050,.008,-.02,-.012])]);legs.append(tube('leg',rings(side,np.linspace(.90,.30,30),cx,lambda z,a:.016+.012*np.interp(z,[.3,.40,.55,.8],[.5,1.3,.9,.4]))))
t=join([t0]+legs);t.name='trousers';apply(t,('REMESH',dict(mode='VOXEL',voxel_size=.0135)),('SMOOTH',dict(iterations=6)));t=C.object;slicepl(t,(0,0,.318),(0,0,-1));slicepl(t,(0,0,1.012),(0,0,1))
def tuv(c,m):
    s_=1 if m[0]>0 else -1
    if m[2]>.86:return [(math.atan2(p[0],-(p[1]+.01)),p[2],.15) for p in c]
    return [(math.atan2(p[0]-s_*.115,-(p[1]+.0)),p[2],.085) for p in c]
uvs(t,tuv);z=P_(t)[:,2];pin=np.clip(ss(.965,.99,z)+.55*ss(.35,.33,z),0,1);print('trousers',len(z),flush=True);sim(t,50,pin,.34,7,.065,15)
T_=light(t,.6);bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/body/w1.blend')
# ---- shirt
tor=(abs(V1[:,0])<.195)&~arm;zs=np.r_[np.linspace(.70,.95,14),np.linspace(.965,1.36,24)];Tp=P_(t)
def ex(z,a):
    skirt=np.interp(z,[.70,.80,.90,.965],[.052,.036,.022,.010]);waist=-.002*np.exp(-((z-.985)/.02)**2);top=np.interp(z,[.985,1.03,1.09,1.2,1.36],[.008,.034,.036,.022,.012]);f=(.017*math.sin(a*7+1)+.010*math.sin(a*12+2))*np.interp(z,[.70,.93],[1,.2]) if z<.95 else .006*math.sin(a*8)*np.interp(z,[1.0,1.08,1.25],[0,1,.2]);return (skirt if z<.965 else top)+waist+f
V1b=V1;V1=np.concatenate([V1b,Tp]);tor=np.r_[tor,(Tp[:,2]>.68)];rg=rings(tor,zs,lambda z:np.array([0,-.012]),ex);V1=V1b;body_t=tube('torso',rg)
k=(V1[:,2]>1.05)&(V1[:,2]<1.47)&~(arm&(armt>.21))&(abs(V1[:,0])<.36);k&=~((abs(V1[:,0])>.195)&(V1[:,2]<1.10));v,F,U,ix=cut(k,.017,60);sk=mesh('skin',v,F);bm=bmesh.new();bm.from_mesh(sk.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]);bm.to_mesh(sk.data);bm.free()
sl=[]
for s_ in(1,-1):
    m_=np.array([s_,1,1.]);a_=ax*m_;c_=sh*m_;e1=np.cross(a_,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(a_,e1);R=[]
    for q in np.linspace(-.03,.23,14):R.append([tuple(c_+a_*q+(e1*math.cos(x)*1.05+e2*math.sin(x)*.97)*np.interp(q,[-.03,.05,.12,.23],[.066,.076,.078,.080])) for x in np.linspace(0,2*np.pi,40,endpoint=False)])
    sl.append(tube('slv',R))
s=join([body_t,sk]+sl);s.name='shirt';apply(s,('REMESH',dict(mode='VOXEL',voxel_size=.0135)),('SMOOTH',dict(iterations=7)));s=C.object
slicepl(s,(0,0,.715),(0,0,-1));slicepl(s,(0,0,1.392),(0,-.38,1))
for s_ in(1,-1):
    m_=np.array([s_,1,1.]);a_=ax*m_;c_=sh*m_+a_*.185;bm=bmesh.new();bm.from_mesh(s.data);sd_=[f for f in bm.faces if f.calc_center_median().x*s_>.2 and f.calc_center_median().z>1.0];bmesh.ops.bisect_plane(bm,geom=list({v for f in sd_ for v in f.verts})+list({e for f in sd_ for e in f.edges})+sd_,plane_co=c_,plane_no=a_,clear_outer=True);bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]);bm.to_mesh(s.data);bm.free()
def suv(c,m):
    s_=1 if m[0]>0 else -1;q=m*[s_,1,1]-sh
    if q@ax>.03 and m[0]*s_>.19:
        e1=np.cross(ax,[0,1,0]);e1/=np.linalg.norm(e1);e2=np.cross(ax,e1);return [(math.atan2((p*[s_,1,1]-sh)@e2,(p*[s_,1,1]-sh)@e1),(p*[s_,1,1]-sh)@ax,.078) for p in c]
    return [(math.atan2(p[0],-(p[1]+.012)),p[2],.16) for p in c]
uvs(s,suv);p=P_(s);z=p[:,2];ar=(p*[1,1,1]*0+np.stack([abs(p[:,0]),p[:,1],p[:,2]],1)-sh)@ax
pin=np.maximum.reduce([np.exp(-((z-.985)/.011)**2)*(np.hypot(p[:,0],p[:,1])<.22),ss(1.365,1.39,z-.38*p[:,1]),.75*ss(.150,.182,ar)*(abs(p[:,0])>.2)]);pin[pin<.05]=0;print('shirt',len(z),flush=True);sim(s,60,pin,.28,6,.06,15)
S_=light(s,.6);T_.collision.use=False;bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/body/w2.blend')
# ---- cowl: a broad ring of wool dropped round the neck
nx,ny=84,20;vs=[];fs=[]
for j in range(ny+1):
    q=j/ny
    for i in range(nx):
        a=i/nx*2*math.pi;r=.088+.118*q**1.1+.012*math.sin(a*4+q*4)*q+.006*math.sin(a*9+2)*q;zz=1.462-.055*q+.020*math.sin(q*9.5)*(1-.3*q);vs.append((r*1.12*math.sin(a),-.006-r*.96*math.cos(a)-.020*q*math.cos(a),zz-.030*math.cos(a)*(1-.4*q)))
for j in range(ny):
    for i in range(nx):fs.append((j*nx+i,j*nx+(i+1)%nx,(j+1)*nx+(i+1)%nx,(j+1)*nx+i))
uv=[[[(k_%nx+(1 if (q in(1,2)) and k_%nx==0 else 0)*nx)/nx*1.2,(k_//nx)/ny*.42] for q,k_ in enumerate(f)] for f in fs]
c=obj('cowl',np.array(vs),np.array(fs),uv);sim(c,40,np.array([.12 if j==0 else 0 for j in range(ny+1) for i in range(nx)]),.45,2.0,.08,14)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/body/w3.blend')
