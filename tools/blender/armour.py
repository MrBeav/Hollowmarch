from common import *
import bmesh
from mathutils import noise as nz
reset();C=bpy.context;D=bpy.data
def L(t,ks):
    for (a,x),(b,y) in zip(ks,ks[1:]):
        if t<=b or (b,y)==ks[-1]:
            u=min(1,max(0,(t-a)/(b-a)));u=u*u*(3-2*u);return x+(y-x)*u
def shell(part,name,fn,nu,nv,keep=None,closed=False,th=.0032,dent=.0016,sub=1,roll=True):
    n=nu if closed else nu+1;vs=[fn(i/nu,j/nv) for j in range(nv+1) for i in range(n)];fs=[]
    for j in range(nv):
        for i in range(nu):
            u,v=(i+.5)/nu,(j+.5)/nv
            if keep and not keep(V(fn(u,v)),u,v):continue
            fs.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    o=mesh(name,vs,fs);bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    for _ in range(3): # relax the cut edges so openings are clean curves
        bd=[v for v in bm.verts if v.is_boundary];new={v:(v.co*.4+sum((e.other_vert(v).co for e in v.link_edges if e.is_boundary),V((0,0,0)))*.3) for v in bd if sum(e.is_boundary for e in v.link_edges)==2}
        for v,c in new.items():v.co=c
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.normal_update()
    ctr=sum((v.co for v in bm.verts),V((0,0,0)))/len(bm.verts)
    for v in bm.verts:v.co+=v.normal*dent*(nz.fractal(v.co*16,1,2,3)+.7*min(0,nz.noise(v.co*34)+.25)*2)
    loops=[[e.verts[0].co.copy(),e.verts[1].co.copy()] for e in bm.edges if e.is_boundary];bm.to_mesh(o.data)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);C.view_layer.objects.active=o
    if roll: # rolled rim along every edge
        r=o.copy();r.data=o.data.copy();C.scene.collection.objects.link(r);b2=bmesh.new();b2.from_mesh(r.data);bmesh.ops.delete(b2,geom=[f for f in b2.faces],context='FACES_ONLY');bmesh.ops.delete(b2,geom=[e for e in b2.edges if not any((e.verts[0].co-a).length<1e-6 and (e.verts[1].co-b).length<1e-6 or (e.verts[0].co-b).length<1e-6 and (e.verts[1].co-a).length<1e-6 for a,b in ())and e.index not in BD(bm)],context='EDGES');b2.to_mesh(r.data);b2.free()
        r.select_set(True);o.select_set(False);C.view_layer.objects.active=r;bpy.ops.object.convert(target='CURVE');r.data.bevel_depth=th*1.15;r.data.bevel_resolution=2;bpy.ops.object.convert(target='MESH')
    bm.free();o.select_set(True);C.view_layer.objects.active=o
    m=o.modifiers.new('s','SOLIDIFY');m.thickness=th;m.offset=-1
    if sub:o.modifiers.new('u','SUBSURF').levels=sub
    bpy.ops.object.convert(target='MESH')
    if roll:r.select_set(True);C.view_layer.objects.active=o;bpy.ops.object.join()
    o.data.shade_smooth();o['part']=part;return o
def BD(bm):
    bm.edges.index_update();return {e.index for e in bm.edges if e.is_boundary}
def rivets(part,pts,r=.0055):
    for i,(p,n) in enumerate(pts):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=10,ring_count=6,radius=r,location=p);o=C.object;o.name=f'rv{part}{i}';o['part']=part;bpy.ops.object.transform_apply();o.data.shade_smooth()
S,Co,pi=math.sin,math.cos,math.pi
# cuirass: globose chest with a medial ridge (front is -y)
A=[(1.03,.126),(1.12,.146),(1.25,.157),(1.36,.15),(1.45,.118)];F=[(1.03,.088),(1.12,.128),(1.22,.142),(1.35,.122),(1.45,.072)];Bk=[(1.03,.09),(1.15,.1),(1.3,.116),(1.45,.088)]
def cu(u,v):
    z=1.03+v*.425;a=u*2*pi;x=S(a);c=Co(a);w=L(z,A);d=L(z,F) if c>0 else L(z,Bk);e=1.12 if c>0 else 1.;X=w*math.copysign(abs(x)**.92,x);Y=-d*math.copysign(abs(c)**e,c);Y-=.011*math.exp(-(X/.016)**2)*(c>0)*S(min(1,v*1.25)*pi);return (X,Y+.005,z)
shell('a_chest','cuirass',cu,120,52,lambda p,u,v:not(abs(p.x)>.098 and p.z>1.315+ (0.15-abs(p.x))*.55) and not(p.z>1.415-.0 and abs(p.x)<.062+ (p.z-1.415)*.5) ,True)
rivets('a_chest',[((s*.088,-.075+k*.0,1.425),0) for s in(-1,1) for k in(0,)]+[((s*L(1.05,A)*S(t),-L(1.05,F)*Co(t)-.001,1.052),0) for s in(-1,1) for t in(.35,.75,1.15)])
# fauld lames
for i in range(4):
    def fa(u,v,i=i):
        a=u*2*pi;r=i*.011+v*.013;z=1.055-i*.034-v*.05;w=.016 if Co(a)>0 else 0;return ((.133+r)*S(a),-(.095+w+r*1.0)*Co(a)+.004-.0035*max(0,Co(a))*abs(S(a*2)),z)
    shell('a_hips',f'fauld{i}',fa,84,4,None,True,.0026)
for s,R in((-1,'R'),(1,'L')):
    cx=s*.078
    def ta(u,v): a=(u-.5)*2.3;w=.082-.012*v;return (cx*1.05+s*.012+w*S(a),-.075-.052*Co(a)-.012*v-.004*math.exp(-((u-.5)/.05)**2),.905-v*.2-.035*Co((u-.5)*pi)*v)
    shell('a_k'+R,'tasset'+R,ta,34,22);rivets('a_k'+R,[((cx*1.05+s*.012+.078*S(q),-.078-.052*Co(q),.892),0) for q in(-.8,0,.8)])
    # pauldron: domed cap and three lames down the arm
    c0=V((s*.172,.0,1.405))
    def cap(u,v): a=(u-.5)*2*pi*.98;t=v*1.62;r=.083;return (c0.x+s*.004+r*1.0*S(t)*S(a)*1.02+ s*.012*S(t), c0.y-r*1.08*S(t)*Co(a), c0.z+.004+r*.86*Co(t))
    def pk(p,u,v): return s*(p.x-c0.x)>-.052
    shell('a_u'+R,'cap'+R,cap,60,22,pk,False)
    for i in range(3):
        def lm(u,v,i=i): a=(u-.5)*pi*1.45;r=.076-.0065*i+.006*v;return (c0.x+s*(.012+r*Co(a)*.98),c0.y+r*1.08*S(a),1.405-i*.036-v*.052)
        shell('a_u'+R,f'lame{i}{R}',lm,40,5,None,False,.0026)
    rivets('a_u'+R,[((c0.x+s*.012+s*.081*Co(q),.086*S(q),1.39),0) for q in(-1.2,-.5,.5,1.2)])
    # upper arm, elbow, vambrace
    def tube(p0,p1,r0,r1,arc=1.,flare=0):
        p0,p1=V(p0),V(p1)
        def f(u,v): a=(u-.5)*2*pi*arc;r=r0+(r1-r0)*v+flare*max(0,v-.75)**2*16*.1;q=p0.lerp(p1,v);return (q.x+s*r*Co(a),q.y+r*1.05*S(a),q.z)
        return f
    shell('a_u'+R,'rere'+R,tube((s*.169,0,1.29),(s*.168,-.004,1.165),.036,.041,.93),36,16)
    shell('a_l'+R,'vamb'+R,tube((s*.176,-.008,1.075),(s*.2,-.02,.905),.045,.031,.96),40,22)
    def cou(u,v): a=u*2*pi;t=v*1.35;return (s*(.168+.014+.047*Co(t)*1.05),.012+.046*S(t)*Co(a),1.118+.05*S(t)*S(a))
    shell('a_l'+R,'couter'+R,cou,36,12,None,True)
    def gp(u,v): a=(u-.5)*2.1;w=.036-.004*v;return (s*(.207+.02*Co(a)-.004+.006*v),-.024+w*S(a),.875-v*.082)
    shell('a_h'+R,'hand'+R,gp,20,14,None,False,.0022)
    # legs
    k=s*.077
    def cs(u,v): a=(u-.5)*3.7;r=.063-.012*v;return (k+r*S(a),-.036-r*1.05*Co(a)-.005*math.exp(-((u-.5)/.05)**2),.80-v*.27)
    shell('a_t'+R,'cuisse'+R,cs,44,24)
    def kn(u,v): a=u*2*pi;t=v*1.4;return (k+.054*S(t)*S(a),-.052-.045*Co(t)-.006*math.exp(-(S(t)*S(a)/.12)**2),.462+.062*S(t)*Co(a))
    shell('a_s'+R,'knee'+R,kn,44,14,None,True)
    def gr(u,v): a=(u-.5)*2*pi*.97;r=L(v,[(0,.047),(.25,.057),(.6,.047),(1,.042)]);return (s*.078+r*S(a),-.028-r*1.05*Co(a)-.007*math.exp(-((u-.5)/.035)**2),.415-v*.335)
    shell('a_s'+R,'greave'+R,gr,52,34)
    def sb(u,v): a=(u-.5)*2.7;w=.04+.012*S(v*pi*.8);y=.0+v*-.2;return (s*(.08+.004*v)+w*S(a),-.005+y,.02+(.085-.055*v)*Co(a*.62))
    shell('a_a'+R,'sabaton'+R,sb,26,24,None,False,.0024)
# barbute: T-shaped face opening, eyes burning inside
def hb(u,v):
    a=u*2*pi;z=1.735-v*.235;t=min(1,(1.735-z)/.115);rr=math.sqrt(max(0,1-(1-t)**2)) if t<1 else 1.;dn=max(0,(1.60-z)/.1);x=.0835*rr*(1-.05*dn)*S(a);y=-.103*rr*(1+.02*dn)*Co(a)+.004;y-=.009*math.exp(-(x/.012)**2)*(Co(a)>0)*(t>.25);z2=z-.03*dn*max(0,Co(a))**2+.012*dn*max(0,-Co(a));return (x,y+.0,z2)
def hk(p,u,v):
    f=Co(u*2*pi)>.1;x=abs(p.x)
    if f and p.z<1.636 and p.z>1.585-.25*max(0,x-.03) and x<.059: return False
    if f and p.z<=1.6 and x<.0135+.1*max(0,1.56-p.z): return False
    return True
shell('a_head','barbute',hb,132,64,hk,True,.0034,.0012)
rivets('a_head',[((.0855*S(a)*.985,-.1045*Co(a)+.004,1.652),0) for a in[.75,1.2,1.7,2.3,2.9,3.4,4.0,4.6,5.1,5.55]],.0042)
def cr(u,v): a=.36+u*1.95;r=.0;h=.013*S(u*pi)**.6;return ((v-.5)*.012*(1-.0),-(.1+h*(1-abs(v-.5)*2))*Co(a)+.004,1.62+(.113+h*(1-abs(v-.5)*2))*S(a))
shell('a_head','crest',cr,50,6,None,False,.003,.0004)
for o in D.objects:o.data.materials.clear()
n=sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in D.objects);print('armour tris',n)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/art/armour.blend')
# join by part and export
G={}
for o in D.objects:G.setdefault(o['part'],[]).append(o)
for p,l in G.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in l:o.select_set(True)
    C.view_layer.objects.active=l[0]
    if len(l)>1:bpy.ops.object.join()
    l[0].name=p;l[0].modifiers.new('d','DECIMATE').ratio=.17;bpy.ops.object.convert(target='MESH');l[0].data.shade_smooth();tot=globals().get('tot',0)+len(l[0].data.polygons)
    for u in list(l[0].data.uv_layers):l[0].data.uv_layers.remove(u)
    l[0].data.uv_layers.new(name='UVMap')
print('game tris',tot)
bpy.ops.export_scene.gltf(filepath='/home/claude/hollowmarch/game/assets/foe/armour.glb',export_format='GLB',export_materials='NONE',export_extras=True,export_yup=True,export_apply=True)
