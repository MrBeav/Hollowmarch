from common import *
import bmesh,random,sys,time
from mathutils import noise as nz
reset();C=bpy.context;D=bpy.data;random.seed(4)
SZ=int(sys.argv[1]) if len(sys.argv)>1 else 1024
def sel(l):
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.select_set(True)
    C.view_layer.objects.active=l[0]
def ball(c,r,seg=48,fn=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg,ring_count=seg*2//3,radius=1);o=C.object
    for v in o.data.vertices:
        p=v.co.copy()
        if fn:p=fn(p)
        v.co=V((p.x*r[0]+c[0],p.y*r[1]+c[1],p.z*r[2]+c[2]))
    return o
def limb(pts,rad,n=34,s=16):
    """tapered tube through points with a radius per point"""
    pts=[V(p) for p in pts];vs=[];fs=[];m=len(pts)-1
    def at(t):
        i=min(m-1,int(t*m));u=t*m-i;p0,p1,p2,p3=pts[max(0,i-1)],pts[i],pts[i+1],pts[min(m,i+2)]
        return .5*((2*p1)+(p2-p0)*u+(2*p0-5*p1+4*p2-p3)*u*u+(3*p1-p0-3*p2+p3)*u**3),rad[i]+(rad[i+1]-rad[i])*(u*u*(3-2*u))
    up=V((0,0,1))
    for k in range(n+1):
        t=k/n;c,r=at(t);d=(at(min(1,t+.02))[0]-at(max(0,t-.02))[0]).normalized();a=d.cross(up);a=a.normalized() if a.length>1e-3 else V((1,0,0));b=a.cross(d)
        for j in range(s):q=j/s*2*math.pi;vs.append(c+(a*math.cos(q)+b*math.sin(q))*r)
    for k in range(n):
        for j in range(s):fs.append((k*s+j,k*s+(j+1)%s,(k+1)*s+(j+1)%s,(k+1)*s+j))
    fs+=[tuple(range(s))[::-1],tuple(range(n*s,n*s+s))];return mesh('limb',vs,fs)
P={}
def put(b,*o): P.setdefault(b,[]).extend(o)
# front is -y. carapace with a raised head, furrows and a dent in the middle
def carap(p):
    r=math.hypot(p.x,p.y);a=math.atan2(p.x,-p.y);z=p.z*(1+.35*max(0,-p.y-.1)) if p.z>0 else p.z*.8
    if p.z>0:z-=.16*math.exp(-(r/.16)**2)+.05*abs(math.cos(a*4))**6*min(1,r*1.6)
    return V((p.x*(1-.28*max(0,-p.y)),p.y,z))
put('hips',ball((0,-.02,.44),(.175,.205,.105),64,carap),ball((0,.19,.455),(.045,.05,.04),24))
def abd(p):
    k=1+.22*p.y;w=1+.03*math.sin(p.y*16)*max(0,p.z);return V((p.x*k*w,p.y*(1.06 if p.y>0 else .95),p.z*k*w+.06*math.sin(p.x*9)*.0))
put('abd',ball((0,.475,.535),(.225,.30,.205),84,abd),limb([(0,.74,.52),(.0,.79,.52),(0,.83,.545)],[.05,.035,.012],10,14),*[limb([(s*.035,.74,.50),(s*.045,.81,.485),(s*.05,.87,.50)],[.026,.018,.006],10,10) for s in(-1,1)])
put('head',ball((0,-.2,.475),(.098,.085,.075),40))
for s in(-1,1):
    put('head',ball((s*.05,-.275,.405),(.046,.055,.075),32),limb([(s*.05,-.295,.345),(s*.062,-.335,.29),(s*.05,-.345,.225),(s*.02,-.315,.175)],[.026,.021,.013,.0022],24,14),
      limb([(s*.085,-.215,.42),(s*.155,-.30,.47),(s*.165,-.39,.42),(s*.13,-.455,.31),(s*.115,-.47,.24)],[.024,.027,.022,.02,.013],34,14))
LEG={}
for n,s in(('R',-1),('L',1)):
    for i in range(4):
        ang=[-.95,-.32,.36,1.02][i];dx,dy=math.cos(ang)*s,math.sin(ang);ln=[1.08,.95,.93,1.1][i]
        A=V((s*.115*math.cos(ang*.75)+0,.0+.12*math.sin(ang*.95)-.02,.42));K=V((dx*.44*ln,dy*.44*ln-.01,.84));T=V((dx*.98*ln,dy*.98*ln-.01,0.0))
        LEG[f'{i}{n}']=(A,K,T)
        a=A.lerp(K,.12)+V((0,0,-.02));put(f'a{i}{n}',limb([A,a,A.lerp(K,.33)+V((0,0,.012)),A.lerp(K,.7)+V((0,0,.028)),K],[.036,.041,.038,.043,.029],44,18))
        d=T-K;put(f'b{i}{n}',ball(K,(.034,.034,.034),22),limb([K,K+d*.10+V((dx,dy,0))*.03,K+d*.34+V((dx,dy,0))*.05,K+d*.56+V((dx,dy,0))*.035,K+d*.62+V((dx,dy,0))*.03,K+d*.85+V((dx,dy,0))*.01,T],[.031,.033,.031,.022,.025,.015,.007],58,16))
parts=[];hairs=[]
nt=D.textures.new('n','CLOUDS');nt.noise_scale=.02;nt.noise_depth=3
for b,l in P.items():
    for o in l:o.data.materials.clear();sel([o]);bpy.ops.object.transform_apply()
    sel(l)
    if len(l)>1:bpy.ops.object.join()
    o=l[0];o.name=b
    if b in('hips','abd','head'):
        m=o.modifiers.new('r','REMESH');m.mode='VOXEL';m.voxel_size=.0052 if b!='head' else .0032;m=o.modifiers.new('s','SMOOTH');m.iterations=3
    m=o.modifiers.new('d','DISPLACE');m.texture=nt;m.texture_coords='GLOBAL';m.strength=.006 if b in('hips','abd') else .0032;m.mid_level=.5
    sel([o]);bpy.ops.object.convert(target='MESH');o.data.shade_smooth();parts.append(o)
    # bristles lie back along the limb and stand up on the abdomen
    me=o.data;ar=np.array([p.area for p in me.polygons]);cu=np.cumsum(ar);cnt=int({'abd':3400,'hips':900,'head':420}.get(b,680 if b[0]=='a' else 900));leg=b[0] in 'ab' and b[1].isdigit();vs=[];fs=[]
    for _ in range(cnt):
        f=me.polygons[min(len(ar)-1,int(np.searchsorted(cu,random.random()*cu[-1])))];c=f.center;nr=f.normal
        if b=='head' and c.z<.33 and abs(c.x)<.08:continue
        fl=V((0,1,-.25)) if b in('hips','abd','head') else (LEG[b[1:]][1]-LEG[b[1:]][0] if b[0]=='a' else LEG[b[1:]][2]-LEG[b[1:]][1]).normalized()
        L_=random.uniform(.02,.055)*(1.25 if b=='abd' else .8)*(2.0 if random.random()<.05 else 1);dr=(nr*random.uniform(.55,1.1)+fl*random.uniform(.4,.95)+V((random.uniform(-.2,.2),)*3)).normalized();w=.0011 if L_<.06 else .0015;t=dr.cross(nr);t=t.normalized() if t.length>1e-4 else V((1,0,0));q=t.cross(dr);k=len(vs);bend=fl*L_*.25-V((0,0,L_*.06))
        md=c+dr*L_*.55
        if leg:
            vs+=[c+t*w,c-t*.5*w+q*.87*w,c-t*.5*w-q*.87*w,c+dr*L_+bend];fs+=[(k,k+1,k+3),(k+1,k+2,k+3),(k+2,k,k+3)];continue
        vs+=[c+t*w,c-t*.5*w+q*.87*w,c-t*.5*w-q*.87*w,md+t*w*.6,md-t*.3*w+q*.5*w,md-t*.3*w-q*.5*w,c+dr*L_+bend]
        fs+=[(k,k+1,k+4,k+3),(k+1,k+2,k+5,k+4),(k+2,k,k+3,k+5),(k+3,k+4,k+6),(k+4,k+5,k+6),(k+5,k+3,k+6)]
    h=mesh('h_'+b,vs,fs);h['part']='sh_'+b;h.data.uv_layers.new(name='UVMap');hairs.append(h)
print({o.name:len(o.data.polygons) for o in parts})
for o in parts:
    g=o.vertex_groups.new(name=o.name);g.add(range(len(o.data.vertices)),1,'REPLACE')
sel(parts);bpy.ops.object.join();S=C.view_layer.objects.active;S.name='spider';m=S.modifiers.new('d','DECIMATE');m.ratio=min(1,95000/sum(len(p.vertices)-2 for p in S.data.polygons));bpy.ops.object.convert(target='MESH');S.data.shade_smooth();me=S.data;print('tris',len(me.polygons))
gi={g.index:g.name for g in S.vertex_groups};co=np.array([v.co for v in me.vertices]);jt=np.zeros(len(co));
for v in me.vertices:
    b=gi[v.groups[0].group]
    if b[0] in 'ab' and b[1].isdigit():
        A,K,T=LEG[b[1:]];p=v.co;d1=min((p-A).length,(p-K).length);t=(p-K).dot(T-K)/(T-K).length_squared if b[0]=='b' else -1
        jt[v.index]=max(0,1-d1/.05)+(max(0,1-abs(t-.585)/.035) if t>0 else 0)
a=me.attributes.new('joint','FLOAT','POINT');a.data.foreach_set('value',np.clip(jt,0,1).astype(np.float32))
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0015,area_weight=.3,correct_aspect=False,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
src=open('/home/claude/art/skel.py').read();i=src.index("def nd(t,**k):");j=src.index("big=noise(")
mt=D.materials.new('ch');mt.use_nodes=True;N=mt.node_tree.nodes;L=mt.node_tree.links;N.clear();exec(src[i:j])
big=noise(9,6,.6,.5);mid=noise(55,8,.65);fine=noise(320,6,.7)
v=nd('ShaderNodeTexVoronoi',_Scale=150.);L.new(P,v.inputs['Vector']);scale=rng(v.outputs[0],.1,.55,1,0)
at=nd('ShaderNodeAttribute',attribute_name='joint');jn=rng(math_('ADD',at.outputs['Fac'],math_('MULTIPLY',math_('SUBTRACT',mid,.5),.7)),.35,.75)
ao=nd('ShaderNodeAmbientOcclusion',samples=8,_Distance=.04);A=ao.outputs['AO']
sx=nd('ShaderNodeSeparateXYZ');L.new(P,sx.inputs[0]);X,Y,Z=sx.outputs
# pale skull-shaped blaze on the abdomen
def blob(x,y,rx,ry): return math_('SUBTRACT',1.,math_('POWER',math_('ADD',math_('POWER',math_('DIVIDE',math_('SUBTRACT',math_('ABSOLUTE',X),x),rx),2.),math_('POWER',math_('DIVIDE',math_('SUBTRACT',Y,y),ry),2.)),.5))
sk=math_('MAXIMUM',blob(0,.52,.115,.105),blob(0,.40,.062,.075));sk=math_('MINIMUM',sk,math_('MULTIPLY',math_('MAXIMUM',blob(.045,.505,.034,.036),blob(0,.445,.014,.024)),-1.))
mk=math_('MULTIPLY',math_('MULTIPLY',rng(math_('ADD',sk,math_('MULTIPLY',math_('SUBTRACT',mid,.5),.55)),.05,.2),rng(Z,.6,.66)),rng(Y,.2,.26))
col=mixc(rng(big,.35,.7),(.050,.032,.022),(.115,.066,.040));col=mixc(rng(mid,.45,.75),col,(.022,.015,.013));col=mixc(math_('MULTIPLY',scale,.35),col,(.13,.085,.055));col=mixc(math_('MULTIPLY',jn,.8),col,(.21,.075,.035));col=mixc(math_('MULTIPLY',mk,.85),col,(.42,.33,.22));col=mixc(rng(A,.2,.85,.85,0),col,(.008,.005,.004))
rough=math_('ADD',math_('SUBTRACT',math_('ADD',.36,math_('MULTIPLY',fine,.3)),math_('MULTIPLY',scale,.12)),math_('MULTIPLY',mk,.2),clamp=True)
h=math_('ADD',math_('ADD',math_('MULTIPLY',mid,.7),math_('MULTIPLY',fine,.35)),math_('MULTIPLY',scale,.5))
bp=nd('ShaderNodeBump',_Strength=1.,_Distance=.0018);L.new(h,bp.inputs['Height'])
bs=nd('ShaderNodeBsdfPrincipled');L.new(col,bs.inputs['Base Color']);L.new(rough,bs.inputs['Roughness']);L.new(bp.outputs[0],bs.inputs['Normal']);out=nd('ShaderNodeOutputMaterial');L.new(bs.outputs[0],out.inputs[0])
em=nd('ShaderNodeEmission');ti=nd('ShaderNodeTexImage');me.materials.clear();me.materials.append(mt)
Sc=C.scene;Sc.render.engine='CYCLES';Sc.cycles.use_denoising=False;Sc.render.bake.margin=6
i=src.index("def bake(");j=src.index("bake('n','n')");exec(src[i:j].replace('bake_{name}','spi_{name}').replace("print('baked'","print('baked'"))
for x in hairs:x.hide_render=True
bake('n','n');bake('c','c',col,4);bake('rough','r',rough,1);bake('ao','a',A,6,min(SZ,2048))
for l in list(out.inputs[0].links):L.remove(l)
L.new(bs.outputs[0],out.inputs[0])
hm=D.materials.new('hair');hm.use_nodes=True;b=hm.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(.07,.042,.027,1);b.inputs['Roughness'].default_value=.5
for x in hairs:x.hide_render=False;x.data.materials.append(hm)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/spider.blend')
if '--nor' not in sys.argv: stage([((.9,-1.7,1.0),(0,.1,.45),45),((.22,-.85,.55),(0,-.2,.42),45),((-.9,1.3,1.5),(0,.3,.4),45)],'/tmp/w%d.png',(800,700),24,.06,55)
import json
json.dump({k:[[round(p.x,4),round(p.z,4),round(-p.y,4)] for p in v] for k,v in LEG.items()},open('/home/claude/art/legs.json','w'))
# export per bone
names=[g.name for g in S.vertex_groups];vg=[v.groups[0].group for v in me.vertices];at=me.attributes.new('part','INT','FACE');at.data.foreach_set('value',[vg[p.vertices[0]] for p in me.polygons])
for i,nm in enumerate(names):
    o=S.copy();o.data=me.copy();C.scene.collection.objects.link(o);bm=bmesh.new();bm.from_mesh(o.data);l=bm.faces.layers.int['part'];bmesh.ops.delete(bm,geom=[f for f in bm.faces if f[l]!=i],context='FACES');bm.to_mesh(o.data);bm.free();o.vertex_groups.clear();o['part']='s_'+nm
D.objects.remove(S)
for o in list(D.objects):
    if o.type!='MESH':D.objects.remove(o)
    else:
        for a in list(o.data.attributes):
            if a.name in('joint','part'):o.data.attributes.remove(a)
bpy.ops.export_scene.gltf(filepath='/home/claude/hollowmarch/game/assets/foe/spider.glb',export_format='GLB',export_materials='NONE',export_extras=True,export_yup=True,export_apply=True)
