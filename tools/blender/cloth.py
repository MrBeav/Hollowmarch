from common import *
import bmesh,random,time
bpy.ops.wm.open_mainfile(filepath='/home/claude/art/skel_baked.blend')
C=bpy.context;D=bpy.data;S=D.objects['skeleton']
for o in list(D.objects):
    if o.type in('LIGHT','CAMERA'):D.objects.remove(o)
def sel(o): bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
p=S.copy();p.data=S.data.copy();C.scene.collection.objects.link(p);p.name='proxy';sel(p)
m=p.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.011;m=p.modifiers.new('s','SMOOTH');m.iterations=4;bpy.ops.object.convert(target='MESH')
p.modifiers.new('c','COLLISION');p.collision.thickness_outer=.006;p.collision.cloth_friction=12;p.collision.damping=.6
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
nx,ny=96,104
h=grid('hood',nx,ny,lambda u,v:((u-.5)*1.02,-.082+v*1.0,1.70+.022*math.cos((u-.5)*7)-.02*max(0,1-v*12)),lambda u,v:(u*1.02,v))
sim(h,75,[(i,1) for i in range(nx+1) if abs(i/nx-.5)<.012],.3,.3)
rag(h,lambda u:min(u.x,1.02-u.x,1-u.y)*1.0,.56,3.)
nx,ny=150,60
def sk(u,v):
    a=u*2*math.pi;r=1+.42*v;w=.016*math.sin(a*13)+.01*math.sin(a*7+1);return ((.15*r+w)*math.sin(a),-.035-(.112*r+w)*math.cos(a),1.005-v*.6)
k=grid('skirt',nx,ny,sk,lambda u,v:(u*1.15,v*.62));bm=bmesh.new();bm.from_mesh(k.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-4);bm.to_mesh(k.data);bm.free()
sim(k,45,[(v.index,1) for v in k.data.vertices if v.co.z>.985],.35,.4)
rag(k,lambda u:.62-u.y,.5,7.)
D.objects.remove(p)
for o,r in((h,.32),(k,.3)):
    sel(o);m=o.modifiers.new('d','DECIMATE');m.ratio=r;bpy.ops.object.convert(target='MESH');o.data.shade_smooth();print(o.name,'tris',sum(len(f.vertices)-2 for f in o.data.polygons))
def ss(a,b,x):t=np.clip((x-a)/(b-a),0,1);return t*t*(3-2*t)
def weights(o,fn):
    co=np.array([v.co for v in o.data.vertices]);w=fn(co);l=o.data.uv_layers.new(name='W')
    ix=np.array([lp.vertex_index for lp in o.data.loops]);l.data.foreach_set('uv',w[ix].astype(np.float32).ravel())
weights(h,lambda c:np.stack([ss(1.38,1.56,c[:,2]),0*c[:,0]],1))
weights(k,lambda c:np.stack([ss(1.0,.62,c[:,2]*1.0)*ss(.05,-.05,c[:,0]),ss(1.0,.62,c[:,2])*ss(-.05,.05,c[:,0])],1))
# belt with buckle and a pouch
vs=[];fs=[];n=96
for i in range(n):
    a=i/n*2*math.pi;w=.004*math.sin(a*5)+.006*math.sin(a*2+1)
    for r,z in((.158,.022),(.166,.024),(.166,-.024),(.158,-.022)): vs.append((r*math.sin(a),-.035-(r-.037)*math.cos(a),1.0+z+w))
for i in range(n):
    for q in range(4):fs.append((i*4+q,i*4+(q+1)%4,((i+1)%n)*4+(q+1)%4,((i+1)%n)*4+q))
mesh('belt',vs,fs)
bpy.ops.mesh.primitive_torus_add(major_radius=.034,minor_radius=.0055,major_segments=4,minor_segments=8,location=(0,-.168,1.0),rotation=(math.pi/2,0,0));b=C.object;b.name='buckle'
for n,c in(('hood',(.05,.035,.028)),('skirt',(.045,.03,.024))):
    m=D.materials.new(n);b=m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
    if b:b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=.95
    D.objects[n].data.materials.clear();D.objects[n].data.materials.append(m)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/dressed.blend')
stage([((.7,-2.3,1.3),(0,0,.88),50),((.3,-.85,1.6),(0,-.02,1.52),55),((-1.4,1.4,1.4),(0,0,1.1),50)],'/tmp/r%d.png',(700,800),24,.05,60)

# ---- export: one object per bone, y-up
bpy.ops.wm.open_mainfile(filepath='/home/claude/art/dressed.blend');D=bpy.data;C=bpy.context;S=D.objects['skeleton']
names=[g.name for g in S.vertex_groups];me=S.data;vg=np.zeros(len(me.vertices),int)
for v in me.vertices:vg[v.index]=v.groups[0].group
at=me.attributes.new('part','INT','FACE');at.data.foreach_set('value',[int(vg[p.vertices[0]]) for p in me.polygons])
for i,nm in enumerate(names):
    o=S.copy();o.data=me.copy();C.scene.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(o.data);l=bm.faces.layers.int['part'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[l]!=i],context='FACES');bm.to_mesh(o.data);bm.free();o.name='b_'+nm;o.vertex_groups.clear();o['part']='b_'+nm
D.objects.remove(S)
for n in('hood','skirt','belt','buckle'):D.objects[n]['part']=n
for o in list(D.objects):
    if o.type!='MESH':D.objects.remove(o)
    else:
        for a in list(o.data.attributes):
            if a.name in('sinew','part'):o.data.attributes.remove(a)
import os;os.makedirs('/home/claude/hollowmarch/game/assets/foe',exist_ok=True)
bpy.ops.export_scene.gltf(filepath='/home/claude/hollowmarch/game/assets/foe/skeleton.glb',export_format='GLB',export_materials='NONE',export_extras=True,export_yup=True,export_apply=True)
