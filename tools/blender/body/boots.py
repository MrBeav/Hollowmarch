# boots grown from his feet, a belt with buckle and pouch, a stub of neck, and a plain shape for the shadow
from common import *
import bmesh
reset();C=bpy.context;D=bpy.data;b=np.load('base.npz');V2,F2=b['V2'].astype(float),b['F2']
def sel(o): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
def apply(o,*ms):
    sel(o)
    for t,k in ms:
        m=o.modifiers.new(t,t)
        for a,v in k.items():setattr(m,a,v)
    bpy.ops.object.convert(target='MESH');return C.object
ss=lambda a,b_,x:np.clip((x-a)/(b_-a),0,1)**2*(3-2*np.clip((x-a)/(b_-a),0,1))
L=(V2[:,0]>.02)&(V2[:,2]<.44);f=F2[L[F2].all(1)];i=np.unique(f);mp=np.zeros(len(V2),int);mp[i]=np.arange(len(i));leg=mesh('leg',V2[i],mp[f])
bm=bmesh.new();bm.from_mesh(leg.data);bmesh.ops.holes_fill(bm,edges=[e for e in bm.edges if e.is_boundary]);bm.to_mesh(leg.data);bm.free()
apply(leg,('REMESH',dict(mode='VOXEL',voxel_size=.0045)),('SMOOTH',dict(iterations=30,factor=.6)))
co=np.array([v.co for v in leg.data.vertices]);n=np.array([v.normal for v in leg.data.vertices]);z=co[:,2]
dirf=np.array([.066,-.15,0.]);dirf/=np.linalg.norm(dirf);sd=np.array([-dirf[1],dirf[0],0.]);ank=np.array([.172,.052,0]);t=(co-ank)@dirf;w=(co-ank)@sd;toe=ss(.05,.15,t)*ss(.11,.05,z)
co=co+n*(.0135+.004*ss(.10,.24,z)+.006*ss(.27,.37,z))[:,None]+np.array([0,0,1.])*(.010*toe)[:,None]+dirf*(.010*toe)[:,None]
# creases at the ankle, slouch in the shaft
cr=np.exp(-((z-.125)/.035)**2);co+=n*((.0042*np.sin(z*210+w*25)*cr+.0028*np.sin(z*120+w*18+t*14)*ss(.14,.2,z)*ss(.33,.27,z)))[:,None]
co[:,2]=np.maximum(co[:,2],.026);bt=mesh('bootL',co,[list(p.vertices) for p in leg.data.polygons])
bm=bmesh.new();bm.from_mesh(bt.data);bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.385),plane_no=(0,0,1),clear_outer=True);bm.to_mesh(bt.data);bm.free();apply(bt,('SMOOTH',dict(iterations=2,factor=.5)))
co=np.array([v.co for v in bt.data.vertices])
def ring(z,k=64,band=.006): # outline of the boot at a height, as polar radius about its own centre
    q=co[abs(co[:,2]-z)<band][:,:2];c=(q.min(0)+q.max(0))/2;a=np.arctan2(q[:,1]-c[1],q[:,0]-c[0]);r=np.linalg.norm(q-c,axis=1);g=np.linspace(-np.pi,np.pi,k,endpoint=False);R=np.array([r[abs(np.angle(np.exp(1j*(a-x))))<.12].max() for x in g]);R=(np.roll(R,1)+2*R+np.roll(R,-1))/4;return c,g,R
def band(name,rows): # rows of (z, extra radius)
    vs=[];k=64
    for z,e,zr in rows:c,g,R=ring(zr);vs+=[(c[0]+(r+e)*math.cos(x),c[1]+(r+e)*math.sin(x),z) for x,r in zip(g,R)]
    n=len(rows);return mesh(name,vs,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n-1) for i in range(k)])
cuff=band('cuffL',[(.372,-.004,.37),(.386,.002,.37),(.392,.006,.37),(.388,.0115,.37),(.372,.0125,.365),(.345,.0115,.345),(.322,.0105,.325),(.315,.008,.32),(.317,.001,.32)])
st=[band(f'strapL{j}',[(h-.010,.000,h),(h-.0095,.0042,h),(h-.004,.0052,h),(h+.004,.0052,h),(h+.0095,.0042,h),(h+.010,.0,h)]) for j,h in enumerate((.168,.262))]
# sole: the outline of everything near the ground, pushed out into a welt, with a stacked heel
q=co[co[:,2]<.045][:,:2];from_=ank[:2]+dirf[:2]*.06;a=np.arctan2(*(q-from_).T[::-1]);r=np.linalg.norm(q-from_,axis=1);g=np.linspace(-np.pi,np.pi,96,endpoint=False);R=np.array([r[abs(np.angle(np.exp(1j*(a-x))))<.09].max() for x in g])
for _ in range(3):R=(np.roll(R,1)+2*R+np.roll(R,-1))/4
def slab(name,rows,keep=None):
    vs=[];k=96
    for z,e in rows:
        P=np.stack([from_[0]+(R+e)*np.cos(g),from_[1]+(R+e)*np.sin(g)],1)
        if keep is not None:
            tt=(P-ank[:2])@dirf[:2];ww=(P-ank[:2])@sd[:2];lim=np.abs(ww[abs(tt-keep)<.012]).max();o_=tt>keep;ww[o_]=np.clip(ww[o_],-lim,lim);tt=np.minimum(tt,keep);P=ank[:2]+np.outer(tt,dirf[:2])+np.outer(ww,sd[:2])
        vs+=[(x,y,z) for x,y in P]
    n=len(rows);o=mesh(name,vs,[(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(n-1) for i in range(k)]);bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();bm.faces.new([bm.verts[i] for i in range(k)][::-1]);bm.faces.new([bm.verts[(n-1)*k+i] for i in range(k)]);bm.to_mesh(o.data);bm.free();return o
s1=slab('soleL',[(.014,.002),(.0145,.0055),(.018,.0075),(.026,.0078),(.030,.0062),(.0315,.001)]);s2=slab('heelL',[(0,.000),(.001,.0035),(.013,.0055),(.0155,.003)],.022);s3=slab('foreL',[(.0,-.004),(.002,.0),(.0145,.003)])
def buckle(p,nrm,s,name):
    nrm=V(nrm).normalized();o=[]
    bpy.ops.mesh.primitive_torus_add(major_radius=.013*s,minor_radius=.0021*s,major_segments=4,minor_segments=8);u=C.object;u.data.transform(mathutils.Matrix.Rotation(math.pi/4,4,'Z'));u.data.transform(mathutils.Matrix.Diagonal((1.0,1.15,1,1)));u.name=name;u.matrix_world=mathutils.Matrix.Translation(V(p))@nrm.to_track_quat('Z','Y').to_matrix().to_4x4();o.append(u)
    bpy.ops.mesh.primitive_cylinder_add(radius=.0013*s,depth=.024*s,vertices=8);u=C.object;u.name=name+'pin';u.data.transform(mathutils.Matrix.Rotation(math.pi/2,4,'Y'));u.matrix_world=o[0].matrix_world.copy();o.append(u)
    for u in o:sel(u);bpy.ops.object.transform_apply(location=True,rotation=True,scale=True);u.data.shade_smooth()
for j,h in enumerate((.168,.262)):
    c,g2,R2=ring(h);k=int(np.argmin(abs(np.angle(np.exp(1j*(g2-math.atan2(dirf[1],dirf[0])-.95))))));d=(math.cos(g2[k]),math.sin(g2[k]),0);buckle((c[0]+(R2[k]+.0075)*d[0],c[1]+(R2[k]+.0075)*d[1],h),d,1.0,f'metalL{j}')
D.objects.remove(leg)
for o in list(D.objects):
    if o.type=='MESH' and 'L' in o.name:
        m=o.copy();m.data=o.data.copy();C.scene.collection.objects.link(m);m.name=o.name.replace('L','R');m.data.transform(mathutils.Matrix.Diagonal((-1,1,1,1)));m.data.flip_normals()
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/body/boots.blend')
for o in D.objects:
    if o.type!='MESH':continue
    m=D.materials.new('m');m.use_nodes=True;n=o.name;m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(*((.5,.4,.25) if n.startswith('metal') else (.03,.02,.012) if n[:4] in('sole','heel','fore') else (.12,.06,.03) if n[:4] in('stra','cuff') else (.16,.085,.045)),1);m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.55;o.data.materials.clear();o.data.materials.append(m)
stage([((.75,-.95,.55),(0,0,.17),50),((.2,-1.1,.9),(.18,0,.12),70),((1.1,.5,.3),(.18,0,.17),60)],'/tmp/w%d.png',(560,700),24,.35,60)
print({o.name:len(o.data.vertices) for o in D.objects if o.type=='MESH'})
