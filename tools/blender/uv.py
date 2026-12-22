from common import *
from pose import *
import bmesh
from scipy.sparse import coo_matrix,diags
r=Rig();reset();nm=lambda v:v/np.linalg.norm(v)
V2=r.V2;J=r.J;fa=nm(J['wrist']-J['elbow']);tw=(V2-J['wrist'])@fa
o=mesh('arm',V2,r.F2);me=o.data;NN=np.array([v.normal for v in me.vertices])
E=r.E2;N=len(V2);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(N,N)).tocsr();A=diags(1/np.asarray(A.sum(1)).ravel())@A
th=r.W2[:,4:7].sum(1);dn=r.n[None]*(1-th[:,None])+r.nt[None]*th[:,None]
# per finger the side line follows the finger's own nail direction
for i,f in enumerate(['index','middle','ring','little']):
    w=r.W2[:,7+3*i:10+3*i].sum(1);fd=nm(J[f+'t']-J[f+'2']);ln=nm(r.n-fd*(fd@r.n));dn+=w[:,None]*(ln-r.n)
s=(NN*dn).sum(1)
for _ in range(5):s=.5*s+.5*(A@s)
CUT=-.022;hv=tw>CUT
bm=bmesh.new();bm.from_mesh(me);bm.faces.ensure_lookup_table();bm.verts.ensure_lookup_table()
isH={f.index:sum(hv[v.index] for v in f.verts)>=2 for f in bm.faces};dor={f.index:np.mean([s[v.index] for v in f.verts])>-.12 for f in bm.faces}
# drop specks in the classification
for _ in range(6):
    nd={}
    for f in bm.faces:
        q=[dor[e2.index] for e in f.edges for e2 in e.link_faces if e2!=f];nd[f.index]=dor[f.index] if sum(q)==len(q)/2 else sum(q)>len(q)/2
    dor=nd
ulna=nm(-r.u*.6-r.n*.8) # forearm seam: inner, little-finger side
axp=J['elbow'];lat=np.cross(fa,ulna)
def sector(f):
    c=np.array(f.calc_center_median());ax=fa if (c-J['elbow'])@fa>0 else nm(J['elbow']-J['shoulder']);d=c-J['elbow'];d=d-ax*(d@ax);return (d@np.cross(ax,ulna))>0,d@ulna
sec={f.index:sector(f) for f in bm.faces if not isH[f.index]}
for e in bm.edges:
    if len(e.link_faces)<2:continue
    a,b=[f.index for f in e.link_faces]
    e.seam=bool((isH[a]!=isH[b]) or (isH[a] and dor[a]!=dor[b]) or (not isH[a] and not isH[b] and sec[a][0]!=sec[b][0] and sec[a][1]>0))
bm.to_mesh(me);me.uv_layers.new(name='UVMap');bpy.context.view_layer.objects.active=o;o.select_set(True)
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.004);bpy.ops.uv.average_islands_scale();bpy.ops.object.mode_set(mode='OBJECT')
uv=np.zeros(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);uv=uv.reshape(-1,2)
# hand islands get 1.7x the texel density of the arm
lf=np.repeat([isH[i] for i in range(len(me.polygons))],4);uv[lf]*=1.7;me.uv_layers[0].data.foreach_set('uv',uv.ravel())
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.pack_islands(margin=.004,rotate=True,scale=True);bpy.ops.object.mode_set(mode='OBJECT')
me.uv_layers[0].data.foreach_get('uv',(q:=np.zeros(len(me.loops)*2,'f')));uv=q.reshape(-1,2)
F=np.array(r.F2)
np.savez('uv.npz',uv=uv.reshape(-1,4,2),F=F,hand=np.array([isH[i] for i in range(len(F))]),N=NN)
import cairocffi as cairo
S=cairo.ImageSurface(cairo.FORMAT_RGB24,1400,1400);c=cairo.Context(S);c.set_source_rgb(1,1,1);c.paint();c.set_line_width(.5)
for i,q in enumerate(uv.reshape(-1,4,2)):
    c.set_source_rgb(*((.8,.2,.1) if isH[i] else (.1,.3,.7)));c.move_to(*(q[0]*1400));[c.line_to(*(p*1400)) for p in q[1:]];c.close_path();c.stroke()
S.write_to_png('/tmp/uv.png');me.calc_loop_triangles();print('islands ok',uv.min(),uv.max(),'hand faces',sum(isH.values()),'of',len(F))
