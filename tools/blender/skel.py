from common import *
import bmesh,json,re,sys
reset();B=bones()
def group(n):
    s='R' if n.endswith('_r') or n.startswith('r_') else 'L' if n.endswith('_l') or n.startswith('l_') else ''
    if n=='hat_skull':return 'head'
    if n=='hat_jaw':return 'jaw'
    if n=='hat_cervical':return 'neck'
    if 'clavicle' in n or 'scapula' in n:return 'c'+s
    if 'humerus' in n:return 'u'+s
    if 'ulna' in n or 'radius' in n:return 'l'+s
    if 'thumbprox' in n or 'thumbdist' in n:return 'q'+s
    if 'proxph' in n:return 'f'+s
    if 'midph' in n or 'distph' in n:return 'g'+s
    if re.search(r'mc_|lunate|scaph|pisi|triq|capit|trapez|hamate',n):return 'h'+s
    if 'femur' in n:return 't'+s
    if 'tibia' in n or 'fibula' in n or 'patella' in n:return 's'+s
    if 'talus' in n or n in('r_foot','l_foot'):return 'a'+s
    if 'bofoot' in n:return 'o'+s
    if 'sacrum' in n or 'pelvis' in n or 'lumbar5' in n:return 'hips'
    if 'lumbar' in n or 'thoracic12' in n or 'thoracic11' in n:return 'spine'
    return 'chest'
G={}
for n,(b,v,f) in B.items():
    o=mesh(n,v,f);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5)
    if 'ribcage' in n: # drop the logo: loose pieces sitting flat in front of the breastbone
        seen=set();bm.verts.ensure_lookup_table()
        for s in list(bm.verts):
            if s in seen:continue
            st=[s];comp=[];seen.add(s)
            while st:
                a=st.pop();comp.append(a)
                for e in a.link_edges:
                    c=e.other_vert(a)
                    if c not in seen:seen.add(c);st.append(c)
            P=np.array([c.co for c in comp]);lo,hi=P.min(0),P.max(0)
            for c in comp:c.tag=len(comp)==7836 or len(comp)<=41
        bmesh.ops.delete(bm,geom=[c for c in bm.verts if c.tag],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free();G.setdefault(group(n),[]).append(o)
print({k:len(v) for k,v in G.items()})

J={k:V((p[0]+.0245,p[1]-.2,p[2]-.062)) for k,p in json.load(open('joints.json'))['bodies'].items()}
C=bpy.context;D=bpy.data
def sel(l):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.select_set(True)
    C.view_layer.objects.active=l[0]
nz=D.textures.new('nz','CLOUDS');nz.noise_scale=.018;nz.noise_depth=3
fin=[]
for g,l in G.items():
    for o in l:
        n=len(o.data.vertices)
        if g[0] in 'hqfg' and g!='hips' and g!='head': m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,420/n)
        else: m=o.modifiers.new('s','SUBSURF');m.levels=2 if n<500 and 'thoracic' not in o.name and 'lumbar' not in o.name and n!=0 else 1
        if len(l)>0: 
            m=o.modifiers.new('n','DISPLACE');m.texture=nz;m.strength=.0022 if g[0] not in 'hqfg' or g in('hips','head') else .0006;m.mid_level=.5;m.texture_coords='GLOBAL'
        sel([o]);bpy.ops.object.convert(target='MESH')
    sel(l);
    if len(l)>1:bpy.ops.object.join()
    o=l[0];o.name=g;vg=o.vertex_groups.new(name=g);vg.add(range(len(o.data.vertices)),1,'REPLACE');o.data.shade_smooth();fin.append(o)
print('tris',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in fin),{o.name:len(o.data.polygons) for o in fin})
sel(fin);bpy.ops.object.join();S=C.view_layer.objects.active;S.name='skeleton';me=S.data
dm=S.modifiers.new('d','DECIMATE');dm.ratio=.34;bpy.ops.object.convert(target='MESH');me=S.data;me.shade_smooth();print('final tris',len(me.polygons))
# sinew mask: strongest around the joints and down the spine
co=np.empty(len(me.vertices)*3);me.vertices.foreach_get('co',co);co=co.reshape(-1,3);sw=np.zeros(len(co))
for k,r in (('humerus_r',.07),('humerus_l',.07),('ulna_r',.05),('ulna_l',.05),('lunate_r',.04),('lunate_l',.04),('femur_r',.08),('femur_l',.08),('tibia_r',.06),('tibia_l',.06),('talus_r',.055),('talus_l',.055)):
    d=np.linalg.norm(co-np.array(J[k]),axis=1);sw=np.maximum(sw,np.clip(1.35-d/r,0,1))
sp=np.clip(1.2-np.hypot(co[:,0],co[:,1]-.045)/.05,0,1)*((co[:,2]>.95)&(co[:,2]<1.5));sw=np.maximum(sw,sp*.9)
a=me.attributes.new('sinew','FLOAT','POINT');a.data.foreach_set('value',sw.astype(np.float32))
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=.3,correct_aspect=False,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
mt=D.materials.new('bone');mt.use_nodes=True;N=mt.node_tree.nodes;L=mt.node_tree.links;N.clear()
def nd(t,**k):
    n=N.new(t)
    for a,b in k.items():
        if a[0]=='_':n.inputs[a[1:]].default_value=b
        else:setattr(n,a,b)
    return n
def math_(op,a,b=None,c=None,clamp=False):
    n=nd('ShaderNodeMath',operation=op,use_clamp=clamp)
    for i,x in enumerate((a,b,c)):
        if x is None:continue
        if isinstance(x,(int,float)):n.inputs[i].default_value=x
        else:L.new(x,n.inputs[i])
    return n.outputs[0]
geo=nd('ShaderNodeNewGeometry');P=geo.outputs['Position']
def noise(sc,det=8,rough=.6,dist=0):
    n=nd('ShaderNodeTexNoise',_Scale=sc,_Detail=det,_Roughness=rough,_Distortion=dist);L.new(P,n.inputs['Vector']);return n.outputs[0]
def rng(x,a,b,lo=0,hi=1):
    n=nd('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP');L.new(x,n.inputs[0]);n.inputs[1].default_value=a;n.inputs[2].default_value=b;n.inputs[3].default_value=lo;n.inputs[4].default_value=hi;return n.outputs[0]
def mixc(f,a,b,mode='MIX'):
    n=nd('ShaderNodeMix',data_type='RGBA',blend_type=mode)
    for i,x in((0,f),(6,a),(7,b)):
        if isinstance(x,(int,float)):n.inputs[i].default_value=x
        elif isinstance(x,tuple):n.inputs[i].default_value=(*x,1)
        else:L.new(x,n.inputs[i])
    return n.outputs[2]
big=noise(7,6,.62,.6);mid=noise(38,8,.65);fine=noise(260,8,.7);fib=noise(900,3,.6)
warp=nd('ShaderNodeVectorMath',operation='ADD');nw=nd('ShaderNodeTexNoise',_Scale=30.,_Detail=4.);L.new(P,nw.inputs['Vector']);sc=nd('ShaderNodeVectorMath',operation='SCALE');sc.inputs[3].default_value=.03;L.new(nw.outputs[1],sc.inputs[0]);L.new(P,warp.inputs[0]);L.new(sc.outputs[0],warp.inputs[1])
def cracks(s,w,lo,hi):
    v=nd('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE',_Scale=s);L.new(warp.outputs[0],v.inputs['Vector']);return math_('MULTIPLY',rng(v.outputs[0],0,w,1,0),rng(big if s<20 else mid,lo,hi))
ck=math_('MAXIMUM',cracks(13,.028,.5,.62),math_('MULTIPLY',cracks(42,.045,.55,.66),.6))
pit=math_('MULTIPLY',rng(noise(430,4,.6),.60,.72),rng(mid,.42,.6))
at=nd('ShaderNodeAttribute',attribute_name='sinew');sn=rng(math_('ADD',math_('MULTIPLY',at.outputs['Fac'],1.0),math_('MULTIPLY',math_('SUBTRACT',noise(55,8,.7,.8),.5),1.7)),.55,.8)
strand=nd('ShaderNodeTexWave',_Scale=70.,_Distortion=9.,_Detail=4.);strand.inputs['Detail Scale'].default_value=2.;L.new(P,strand.inputs['Vector'])
ao=nd('ShaderNodeAmbientOcclusion',samples=8,_Distance=.035);aoS=nd('ShaderNodeAmbientOcclusion',samples=8,_Distance=.007);A=ao.outputs['AO'];As=aoS.outputs['AO']
col=mixc(rng(big,.35,.68),(.50,.405,.275),(.30,.215,.125));col=mixc(rng(mid,.45,.72),col,(.60,.52,.39));col=mixc(math_('MULTIPLY',rng(noise(15,8,.7,1.2),.55,.72),.6),col,(.15,.095,.05))
col=mixc(math_('MULTIPLY',rng(fine,.4,.7),.25),col,(.2,.14,.08))
dirt=rng(math_('MULTIPLY',A,rng(As,.2,.95,.45,1)),.25,.85,1,0);col=mixc(math_('MULTIPLY',dirt,.93),col,(.055,.034,.019))
col=mixc(math_('MULTIPLY',ck,.9),col,(.035,.022,.013));col=mixc(math_('MULTIPLY',pit,.7),col,(.08,.05,.03))
sc_=mixc(strand.outputs[1],(.075,.022,.012),(.21,.085,.045));col=mixc(math_('MULTIPLY',sn,.95),col,sc_)
rough=math_('SUBTRACT',math_('ADD',math_('MULTIPLY',fine,.3),math_('ADD',.52,math_('MULTIPLY',dirt,.25))),math_('MULTIPLY',sn,.32),clamp=True)
h=math_('ADD',math_('MULTIPLY',mid,.55),math_('ADD',math_('MULTIPLY',fine,.34),math_('MULTIPLY',fib,.08)));h=math_('SUBTRACT',h,math_('ADD',math_('MULTIPLY',ck,.75),math_('MULTIPLY',pit,.5)));h=math_('ADD',h,math_('MULTIPLY',sn,math_('ADD',.5,math_('MULTIPLY',strand.outputs[1],.55))))
bp=nd('ShaderNodeBump',_Strength=1.,_Distance=.0016);L.new(h,bp.inputs['Height'])
bs=nd('ShaderNodeBsdfPrincipled');L.new(col,bs.inputs['Base Color']);L.new(rough,bs.inputs['Roughness']);L.new(bp.outputs[0],bs.inputs['Normal']);out=nd('ShaderNodeOutputMaterial');L.new(bs.outputs[0],out.inputs[0])
em=nd('ShaderNodeEmission');ti=nd('ShaderNodeTexImage');me.materials.clear();me.materials.append(mt)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/skel.blend')
Sc=C.scene;Sc.render.engine='CYCLES';Sc.cycles.use_denoising=False;Sc.render.bake.margin=6
SZ=int(sys.argv[1]) if len(sys.argv)>1 else 1024
import time
def bake(name,kind,src=None,spp=1,size=SZ):
    t=time.time();im=D.images.new(name,size,size,alpha=False,is_data=kind!='c');im.colorspace_settings.name='sRGB' if name=='c' else 'Non-Color';ti.image=im;N.active=ti
    for n in N:n.select=n==ti
    if src is not None:
        for l in list(out.inputs[0].links):L.remove(l)
        for l in list(em.inputs[0].links):L.remove(l)
        L.new(src,em.inputs[0]);L.new(em.outputs[0],out.inputs[0])
    Sc.cycles.samples=spp;sel([S]);bpy.ops.object.bake(type='NORMAL' if kind=='n' else 'EMIT')
    im.filepath_raw=f'/home/claude/art/bake_{name}.png';im.file_format='PNG';im.save();print('baked',name,round(time.time()-t),'s',flush=True)
bake('n','n')
bake('c','c',col,4);bake('rough','r',rough,1);bake('ao','a',A,6,min(SZ,2048))

# preview with the baked maps
import subprocess
N.clear();tex=lambda f,cs:(lambda n:(setattr(n,'image',D.images.load(f'/home/claude/art/bake_{f}.png')),setattr(n.image.colorspace_settings,'name',cs),n)[2])(nd('ShaderNodeTexImage'))
b=nd('ShaderNodeBsdfPrincipled');o_=nd('ShaderNodeOutputMaterial');nm=nd('ShaderNodeNormalMap');L.new(tex('c','sRGB').outputs[0],b.inputs['Base Color']);L.new(tex('rough','Non-Color').outputs[0],b.inputs['Roughness']);L.new(tex('n','Non-Color').outputs[0],nm.inputs['Color']);L.new(nm.outputs[0],b.inputs['Normal']);L.new(b.outputs[0],o_.inputs[0])
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/skel_baked.blend')
stage([((.9,-2.6,1.2),(0,0,.86),50),((.22,-.62,1.63),(0,-.03,1.58),60),((-.25,-1.0,1.25),(0,0,1.22),50),((.5,-.6,.95),(.17,0,.88),60)],'/tmp/r%d.png',(700,800),32,.03,45)
