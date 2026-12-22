from common import *
import glob
bpy.ops.wm.open_mainfile(filepath=glob.glob('/home/claude/art/hbm/**/*.blend',recursive=True)[0])
D=bpy.data;C=bpy.context
o=D.objects['GEO-body_male_realistic'];m=o.modifiers[0];print(m.type,m.total_levels,o.matrix_world.to_translation(),o.scale)
sc=D.scenes.new('S');C.window.scene=sc;sc.collection.objects.link(o);o.parent=None
m.levels=3;C.view_layer.update();dg=C.evaluated_depsgraph_get();me=D.meshes.new_from_object(o.evaluated_get(dg));n=D.objects.new('man',me);sc.collection.objects.link(n)
co=np.array([v.co for v in me.vertices]);print(len(co),co.min(0).round(3),co.max(0).round(3))
o.hide_render=True;me.shade_smooth();me.materials.clear()
bpy.ops.object.select_all(action='DESELECT') if 0 else None
hi=co[co[:,0]>co[:,0].max()-.02];print('left hand tip',hi.mean(0))
D.libraries.write('/home/claude/art/man.blend',{n},fake_user=True)
c=hi.mean(0);x,y,z=c
stage([((.6,-3,1),(0,0,.85),40),((x-.06,y-.62,z+.12),(x-.03,y,z+.10),60),((x+.55,y-.15,z+.2),(x-.03,y,z+.10),60),((x-.6,y-.1,z+.2),(x-.03,y,z+.12),60)],'/tmp/h%d.png',(700,760),20,.2,60)
