# Poly Haven treasure chest: body, lid and lock as separate parts, lid and lock measured from the hinge.
import bpy,subprocess
from mathutils import Matrix,Vector
OUT='/home/claude/hollowmarch/game/assets/gear/'
bpy.ops.wm.read_factory_settings(use_empty=True);bpy.ops.import_scene.gltf(filepath='models/treasure_chest/treasure_chest.gltf')
P={'body':['bottom','handle_left','handle_right'],'lid':['lid'],'lock':['lock']};H=bpy.data.objects['treasure_chest_lid'].matrix_world.translation.copy();K=bpy.data.objects['treasure_chest_lock'].matrix_world.translation.copy();print(H,K)
for part,ns in P.items():
    os=[bpy.data.objects['treasure_chest_'+n] for n in ns]
    for o in os:o.data.transform(o.matrix_world);o.matrix_world=Matrix()
    if part!='body':os[0].data.transform(Matrix.Translation(-(H if part=='lid' else K)))
    with bpy.context.temp_override(active_object=os[0],selected_editable_objects=os,selected_objects=os):
        if len(os)>1:bpy.ops.object.join()
    os[0].name=part;os[0]['part']=part
bpy.ops.export_scene.gltf(filepath=OUT+'chest.glb',export_format='GLB',export_materials='PLACEHOLDER',export_yup=True,export_apply=True,export_extras=True)
for s,t in(('c','diff'),('n','nor_gl'),('r','arm')):subprocess.run(['convert',f'models/treasure_chest/textures/treasure_chest_{t}_2k.jpg','-quality','88','-define','webp:method=5',f'{OUT}treasure_chest_{s}.webp'],check=True)
