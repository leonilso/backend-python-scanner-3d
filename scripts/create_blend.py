import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

bpy.ops.wm.obj_import(
    filepath="../openmvs/scene_mesh_refine_texture.obj"
)

bpy.ops.wm.save_as_mainfile(
    filepath="../output/modelo.blend"
)