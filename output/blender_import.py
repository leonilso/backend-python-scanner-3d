
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

bpy.ops.wm.obj_import(filepath=r"C:\Users\leonilso.wrublak\Documents\scanner-3d\backend-python\openmvs\scene_dense_mesh_refine_texture.obj")

bpy.ops.wm.save_as_mainfile(filepath=r"C:\Users\leonilso.wrublak\Documents\scanner-3d\backend-python\output\modelo.blend")
