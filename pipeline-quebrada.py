   
import subprocess
from pathlib import Path
import os

# ==================================================
# CONFIGURAÇÃO
# ==================================================

PROJECT_DIR = Path(__file__).parent.resolve()

COLMAP = r"C:\\Users\\leonilso.wrublak\\Documents\\colmap-x64-windows-nocuda\\COLMAP.bat"


INTERFACE_COLMAP = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\InterfaceCOLMAP.exe"
RECONSTRUCT_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\ReconstructMesh.exe"
REFINE_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\RefineMesh.exe"
TEXTURE_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\TextureMesh.exe"
DENSIFY_POINT_CLOUD = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\DensifyPointCloud.exe"

BLENDER = r"C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe"

IMAGES_DIR = PROJECT_DIR / "uploads" / "sessions" / "scan_1782123838887"
COLMAP_DIR = PROJECT_DIR / "colmap"
OPENMVS_DIR = PROJECT_DIR / "openmvs"
OUTPUT_DIR = PROJECT_DIR / "output"

COLMAP_DIR.mkdir(exist_ok=True)
OPENMVS_DIR.mkdir(exist_ok=True)
OUTPUT_DIR.mkdir(exist_ok=True)

# ==================================================
# UTILIDADES
# ==================================================

def run(cmd):
    print("\n" + "=" * 80)
    print(cmd)
    print("=" * 80)

    subprocess.run(
        cmd,
        shell=True,
        check=True
    )

# ==================================================
# ETAPA 2 - OPENMVS
# ==================================================

def run_openmvs():

    undistorted_dir = COLMAP_DIR / "undistorted"
    images_dir = undistorted_dir / "images"


    print("\n[5/5] OpenMVS - Interface COLMAP")


    run(
        f'"{INTERFACE_COLMAP}" '
        f'-i "{undistorted_dir}" '
        f'--image-folder "{images_dir}"'
    )

    print("\nOpenMVS - Dense Point Cloud")
    run(
        f'"{DENSIFY_POINT_CLOUD}" '
        f'-i "{OPENMVS_DIR / "scene.mvs"}" '         # -i explícito
        f'-o "{OPENMVS_DIR / "scene_dense.mvs"}" '   # -o explícito
        f'-w "{PROJECT_DIR / ""}"'  
    )


    print("\nOpenMVS - Reconstruct Mesh")
    run(
        f'"{RECONSTRUCT_MESH}" '
        f'"{OPENMVS_DIR / "scene_dense.mvs"}"'
    )

    print("\nOpenMVS - Refine Mesh")
    run(
        f'"{REFINE_MESH}" '
        f'"{OPENMVS_DIR / "scene_dense_mesh.mvs"}"'
    )

    print("\nOpenMVS - Texture Mesh")
    run(
        f'"{TEXTURE_MESH}" '
        f'"{OPENMVS_DIR / "scene_dense_mesh_refine.mvs"}"'
    )
# ==================================================
# ETAPA 3 - BLENDER
# ==================================================

def create_blend():

    obj_file = OPENMVS_DIR / "scene_mesh_refine_texture.obj"

    if not obj_file.exists():
        raise RuntimeError(
            f"OBJ não encontrado:\n{obj_file}"
        )

    blender_script = OUTPUT_DIR / "blender_import.py"

    blender_script.write_text(f'''
import bpy

bpy.ops.wm.read_factory_settings(use_empty=True)

bpy.ops.wm.obj_import(
    filepath=r"{obj_file}"
)

bpy.ops.wm.save_as_mainfile(
    filepath=r"{OUTPUT_DIR / "modelo.blend"}"
)
''')

    print("\n[8/8] Criando arquivo Blender")

    run(
        f'"{BLENDER}" --background '
        f'--python "{blender_script}"'
    )


if __name__ == "__main__":

    if not IMAGES_DIR.exists():
        raise RuntimeError(
            f"Pasta de imagens não encontrada:\n{IMAGES_DIR}"
        )

    print("\nINICIANDO PIPELINE DE FOTOGRAMETRIA\n")

    run_openmvs()
    create_blend()

    print("\nPROCESSO CONCLUÍDO\n")

    print("Arquivo Blender:")
    print(OUTPUT_DIR / "modelo.blend")