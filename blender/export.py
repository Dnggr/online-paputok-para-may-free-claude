import bpy,json,math,numpy as np
S='./'
bpy.ops.wm.open_mainfile(filepath=S+'blender/barangay2.blend');D=bpy.data.objects
PPL={'P_'+n for n in('tatay','nanay','lolo','tita','bata','bata2')}
with bpy.data.libraries.load(S+'blender/pap.blend')as(a,b):b.objects=[o for o in a.objects if not o in('fl','c','s')]
for o in b.objects:
    if o:bpy.context.scene.collection.objects.link(o)
ob=D['street'];vl=bpy.context.view_layer;[o.select_set(False)for o in D];vl.objects.active=ob;ob.select_set(True)
for u in list(ob.data.uv_layers):ob.data.uv_layers.remove(u)
ob.data.uv_layers.active=ob.data.uv_layers.new(name='LM')
bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=1.15,island_margin=.0012,area_weight=.0,correct_aspect=True,scale_to_bounds=False);bpy.ops.object.mode_set(mode='OBJECT')
m=D['road'].data
for u in list(m.uv_layers):m.uv_layers.remove(u)
uv=m.uv_layers.new(name='LM')
for lo in m.loops:c=m.vertices[lo.vertex_index].co;uv.data[lo.index].uv=(min(1,max(0,(c.x+34)/68)),min(1,max(0,(c.y+19)/19.6)))
for o in D:
    if o.name in PPL:o.location=(0,0,0)
def out(f,sel):
    [o.select_set(o in sel)for o in D]
    bpy.ops.export_scene.gltf(filepath=S+'blender/'+f,export_format='GLB',use_selection=True,export_image_format='NONE',export_materials='PLACEHOLDER',export_animations=False,export_yup=True,export_apply=False,export_vertex_color='ACTIVE',export_vertex_color_name='Col',export_skins=True,export_influence_nb=4,export_morph=False)
root=lambda o:root(o.parent)if o.parent else o
pp=[o for o in D if root(o).name in PPL];wd=[o for o in D if o not in pp and not root(o).name.startswith('P_')or root(o).name=='P_aspin']
out('people.glb',pp);out('world.glb',wd);print('OK',len(pp),len(wd))
