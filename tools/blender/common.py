import bpy,math,numpy as np,mathutils
V=mathutils.Vector
def reset(): bpy.ops.wm.read_factory_settings(use_empty=True)
def mesh(name,v,f,smooth=True):
    m=bpy.data.meshes.new(name);m.from_pydata([tuple(map(float,p)) for p in v],[],[tuple(map(int,q)) for q in f]);m.update();o=bpy.data.objects.new(name,m);bpy.context.scene.collection.objects.link(o)
    if smooth: m.shade_smooth()
    return o
def bones():
    d=np.load('/home/claude/art/bones.npy',allow_pickle=True).item();out={}
    for k,(v,f) in d.items():
        v=v.astype(float)-np.array([-0.0245,.2,.062]);out[k.split('|')[1]]=(k.split('|')[0],v,f)
    return out
def stage(shots,path,res=(900,900),samples=24,world=.25,key=250):
    S=bpy.context.scene;S.render.engine='CYCLES';S.cycles.samples=samples;S.cycles.use_denoising=False;S.render.resolution_x,S.render.resolution_y=res;S.view_settings.view_transform='AgX'
    w=bpy.data.worlds.new('w');S.world=w;w.color=(world,)*3
    c=bpy.data.cameras.new('c');co=bpy.data.objects.new('c',c);S.collection.objects.link(co);S.camera=co;L=[]
    for e,s in((key,.5),(key*.35,1.2)):
        l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=s;o=bpy.data.objects.new('l',l);S.collection.objects.link(o);L.append(o)
    for i,(pos,tgt,lens) in enumerate(shots):
        pos,tgt=V(pos),V(tgt);co.location=pos;c.lens=lens;co.rotation_euler=(tgt-pos).to_track_quat('-Z','Y').to_euler();d=(pos-tgt);r=d.cross(V((0,0,1))).normalized()
        D=d.length
        for o,p in zip(L,(tgt+d*.7-r*D*.6+V((0,0,D*.5)),tgt-d*.5+r*D*.8+V((0,0,D*.4)))):
            o.location=p;o.rotation_euler=(tgt-p).to_track_quat('-Z','Y').to_euler();o.data.energy=(key if o is L[0] else key*.5)*(D/2.5)**2
        S.render.filepath=path%i;bpy.ops.render.render(write_still=True)
