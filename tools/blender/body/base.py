# the scanned man at two resolutions, his joints, and automatic skin weights  -> base.npz
from common import *
import glob
bpy.ops.wm.open_mainfile(filepath=glob.glob('/home/claude/art/hbm/**/*.blend',recursive=True)[0])
D=bpy.data;C=bpy.context;src=D.objects['GEO-body_male_realistic'];sc=D.scenes.new('S');C.window.scene=sc;o=src.copy();o.data=src.data;o.parent=None;o.matrix_world.identity();sc.collection.objects.link(o)
out={}
for L in (1,2):
    o.modifiers[0].levels=L;C.view_layer.update();me=D.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get()));n=len(me.vertices);co=np.zeros(n*3,'f');me.vertices.foreach_get('co',co);co=co.reshape(-1,3)
    F=np.array([list(p.vertices) for p in me.polygons]);uv=np.zeros(len(me.loops)*2,'f');me.uv_layers[0].data.foreach_get('uv',uv);out[f'V{L}']=co;out[f'F{L}']=F;out[f'U{L}']=uv.reshape(-1,4,2);print(L,n,F.shape,co.min(0),co.max(0))
co=out['V2'];sl=lambda z,x0,x1,t=.004:co[(abs(co[:,2]-z)<t)&(co[:,0]>x0)&(co[:,0]<x1)]
for z in(.03,.06,.085,.12,.3,.44,.47,.50,.6,.75,.8,.85,.9,.95,1.0,1.05,1.1,1.2,1.3,1.35,1.38,1.42,1.45,1.5,1.55,1.6,1.65):
    s=sl(z,.005,.19 if z>.8 else .3);print(z,len(s),(s.min(0)+s.max(0))[:2]/2 if len(s) else 0,'x',s[:,0].min().round(3),s[:,0].max().round(3),'y',s[:,1].min().round(3),s[:,1].max().round(3))
np.savez('base.npz',**out)
m=mesh('man',out['V1'],out['F1'])
for q in list(sc.objects):
    if q is not m and q.name in sc.objects:q.hide_render=True
sc.collection.objects.link(m) if m.name not in sc.objects else 0
stage([((0,-4,.95),(0,0,.86),60),((4,0,.95),(0,0,.86),60),((0,-.9,.35),(.1,0,.05),50)],'/tmp/m%d.png',(520,900),12,.25,150)
