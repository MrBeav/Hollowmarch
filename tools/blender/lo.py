import bpy
P='/home/claude/hollowmarch/game/assets/foe/'
bpy.ops.wm.read_factory_settings(use_empty=True)
for f in('skeleton','armour','robe','spider'):bpy.ops.import_scene.gltf(filepath=P+f+'.glb')
t=0
for o in list(bpy.data.objects):
    if o.type!='MESH':continue
    if o.get('part','').startswith('sh_'):bpy.data.objects.remove(o);continue
    n=len(o.data.polygons);bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.mesh.remove_doubles(threshold=.0002);bpy.ops.object.mode_set(mode='OBJECT')
    m=o.modifiers.new('d','DECIMATE');m.ratio=min(1,max(.09,160/n));bpy.ops.object.convert(target='MESH');o.data.shade_smooth();t+=len(o.data.polygons)
print('lo tris',t)
bpy.ops.export_scene.gltf(filepath=P+'low.glb',export_format='GLB',export_materials='NONE',export_extras=True,export_yup=True,export_apply=True)
