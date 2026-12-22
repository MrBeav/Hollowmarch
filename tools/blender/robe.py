from common import *
import bmesh,random,time
bpy.ops.wm.open_mainfile(filepath='/home/claude/art/skel_baked.blend')
C=bpy.context;D=bpy.data;S=D.objects['skeleton']
for o in list(D.objects):
    if o.type in('LIGHT','CAMERA'):D.objects.remove(o)
def sel(o): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
p=S.copy();p.data=S.data.copy();C.scene.collection.objects.link(p);p.name='proxy';sel(p)
arm={g.index for g in p.vertex_groups if g.name[0] in 'ulhfgq' and g.name[-1] in 'RL'}
NOARM=True
bm=bmesh.new();bm.from_mesh(p.data);dl=bm.verts.layers.deform.active
full=p.copy();full.data=p.data.copy();C.scene.collection.objects.link(full);full.name='full'
bmesh.ops.delete(bm,geom=[v for v in bm.verts if any(k in arm for k in v[dl].keys())],context='VERTS');bm.to_mesh(p.data);bm.free()
for q in(p,full):
    sel(q);m=q.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.011;m=q.modifiers.new('s','SMOOTH');m.iterations=5;m=q.modifiers.new('d','DECIMATE');m.ratio=.22;bpy.ops.object.convert(target='MESH')
    q.modifiers.new('c','COLLISION');q.collision.thickness_outer=.008;q.collision.cloth_friction=12;q.collision.damping=.6
full.collision.use=False
def grid(name,nx,ny,fn,uv):
    vs=[fn(i/nx,j/ny) for j in range(ny+1) for i in range(nx+1)];fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    o=mesh(name,vs,fs);l=o.data.uv_layers.new(name='UVMap')
    for f in o.data.polygons:
        for li,vi in zip(f.loop_indices,f.vertices):l.data[li].uv=uv((vi%(nx+1))/nx,(vi//(nx+1))/ny)
    return o
def sim(o,frames,pin,mass=.35,bend=.6,selfc=True,shrink=0):
    sel(o);g=o.vertex_groups.new(name='pin')
    for i,w in pin:g.add([i],w,'REPLACE')
    c=o.modifiers.new('cloth','CLOTH');s=c.settings;s.quality=7;s.mass=mass;s.tension_stiffness=18;s.compression_stiffness=18;s.shear_stiffness=6;s.bending_stiffness=bend;s.air_damping=1.2;s.vertex_group_mass='pin';s.shrink_min=shrink
    cs=c.collision_settings;cs.distance_min=.006;cs.use_self_collision=selfc;cs.self_distance_min=.004;cs.collision_quality=3;c.point_cache.frame_end=frames
    t=time.time()
    for f in range(1,frames+1):C.scene.frame_set(f)
    dg=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));o.modifiers.clear();o.data=me;print(o.name,'simulated',round(time.time()-t),'s',flush=True)
def rag(o,hem,holes,seed):
    from mathutils import noise as nz
    bm=bmesh.new();bm.from_mesh(o.data);uv=bm.loops.layers.uv.active;kill=[]
    for f in bm.faces:
        u=sum((l[uv].uv for l in f.loops),V((0,0)))/len(f.loops);d=hem(u);n=nz.fractal(V((u.x*9,u.y*4,seed)),1,2,5);strip=nz.noise(V((u.x*26,u.y*2.5,seed+5)))
        if d<.05+.11*(n+.55)+.12*max(0,strip) or (nz.fractal(V((u.x*6,u.y*6,seed+9)),1,2,4)>holes):kill.append(f)
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    # drop scraps that came loose
    seen=set();parts=[]
    for v in bm.verts:
        if v in seen:continue
        st=[v];seen.add(v);c=[]
        while st:
            a=st.pop();c.append(a)
            for e in a.link_edges:
                b=e.other_vert(a)
                if b not in seen:seen.add(b);st.append(b)
        parts.append(c)
    big=max(parts,key=len);bmesh.ops.delete(bm,geom=[v for c in parts if c is not big for v in c],context='VERTS');bm.to_mesh(o.data);bm.free()
    sel(o)
    for t,k in(('SUBSURF',dict(levels=1)),('SOLIDIFY',dict(thickness=.0028,offset=0))):
        m=o.modifiers.new(t,t)
        for a,b in k.items():setattr(m,a,b)
    bpy.ops.object.convert(target='MESH');o.data.shade_smooth();print(o.name,len(o.data.polygons))

# robe: hangs from the shoulders to the floor, inside the arms
nx,ny=150,100
def rb(u,v):
    a=u*2*math.pi;S_,C_=math.sin(a),math.cos(a)
    P=[(0,1.485,.068,.062),(.05,1.455,.12,.082),(.09,1.42,.146,.10),(.2,1.28,.158,.128),(.38,1.03,.152,.125),(1,.035,.30,.27)]
    for (a0,z0,x0,y0),(a1,z1,x1,y1) in zip(P,P[1:]):
        if v<=a1 or a1==1:
            t=(v-a0)/(a1-a0);z,rx,ry=z0+(z1-z0)*t,x0+(x1-x0)*t,y0+(y1-y0)*t;break
    f=max(0,v-.3)*(.05*math.sin(a*11+1)+.028*math.sin(a*17))
    return ((rx+f)*S_,-.005-(ry+f)*C_,z)
r=grid('robe',nx,ny,rb,lambda u,v:(u*1.5,v*1.5));bm=bmesh.new();bm.from_mesh(r.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(r.data);bm.free()
sim(r,40,[(v.index,1) for v in r.data.vertices if v.co.z>1.435]+[(v.index,.35) for v in r.data.vertices if 1.0<v.co.z<1.05],.4,.5)
rag(r,lambda u:(1.5-u.y)*1.5,.66,11.)
p.collision.use=False;full.collision.use=True
nx,ny=100,92
h=grid('cowl',nx,ny,lambda u,v:((u-.5)*1.12,-.135+v*.9,1.735+.03*math.cos((u-.5)*7)-.035*max(0,1-v*7)),lambda u,v:(u*1.12,v*.9))
sim(h,62,[(i,1) for i in range(nx+1) if abs(i/nx-.5)<.03],.35,.3)
rag(h,lambda u:min(u.x,1.12-u.x,.9-u.y)*1.2,.6,13.)
# sleeves: wide bells with folds
for s_,R in((-1,'R'),(1,'L')):
    def sl(u,v,s_=s_):
        a=u*2*math.pi;Z=1.455-v*.60;t=v;cx=s_*(.158+.05*t);cy=-.0-.022*t;ra=.07+.012*math.sin(t*6)+.075*max(0,t-.45)**1.3*2;fo=.010*math.sin(a*7+t*3)*(.3+t)+.006*math.sin(a*13+2)*t
        d=(1-t)**6*.6;return (cx+(ra+fo)*math.sin(a)*(1-d),cy-(ra+fo)*math.cos(a)*(1-d*.6),Z-.05*max(0,math.cos(a+math.pi))*max(0,t-.6)*2+.02*(1-t)*0)
    o=grid('slv'+R,64,60,sl,lambda u,v:(u*.6,v*.62));bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(o.data);bm.free();rag(o,lambda u:(.62-u.y)*1.6,.7,17.+s_)
D.objects.remove(p);D.objects.remove(full)
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def weights(o,fn):
    co=np.array([v.co for v in o.data.vertices]);w=fn(co);l=o.data.uv_layers.new(name='W')
    ix=np.array([lp.vertex_index for lp in o.data.loops]);l.data.foreach_set('uv',w[ix].astype(np.float32).ravel())

A=[(r,.4),(h,.36),(D.objects['slvR'],.35),(D.objects['slvL'],.35)]
for o,q in A:
    sel(o);o.modifiers.clear();m=o.modifiers.new('d','DECIMATE');m.ratio=q;bpy.ops.object.convert(target='MESH');o.data.shade_smooth();print(o.name,'tris',sum(len(f.vertices)-2 for f in o.data.polygons))
# two weights fit in one spare uv: robe = (height blend chest->hips->legs, side)
weights(r,lambda c:np.stack([np.clip((1.40-c[:,2])/1.0,0,1),ss(-.07,.07,c[:,0])],1))
weights(h,lambda c:np.stack([ss(1.38,1.56,c[:,2]),0*c[:,0]],1))
for n in('slvR','slvL'):weights(D.objects[n],lambda c:np.stack([ss(1.2,1.04,c[:,2]),0*c[:,0]],1))
for n,c in(('robe',(.05,.045,.045)),('cowl',(.045,.04,.04)),('slvR',(.05,.045,.045)),('slvL',(.05,.045,.045))):
    m=D.materials.new(n);b=m.node_tree.nodes.get('Principled BSDF');b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.95;D.objects[n].data.materials.clear();D.objects[n].data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/robed.blend')
stage([((.8,-2.5,1.2),(0,0,.85),50),((.3,-.9,1.62),(0,-.02,1.5),50),((-1.6,1.6,1.3),(0,0,.95),50)],'/tmp/r%d.png',(700,860),20,.09,80)
for o in list(D.objects):
    if o.name not in('robe','cowl','slvR','slvL'):D.objects.remove(o)
    else:o['part']=o.name
bpy.ops.export_scene.gltf(filepath='/home/claude/hollowmarch/game/assets/foe/robe.glb',export_format='GLB',export_materials='NONE',export_extras=True,export_yup=True,export_apply=True)
