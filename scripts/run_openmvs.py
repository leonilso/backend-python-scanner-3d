import subprocess
from pathlib import Path

COLMAP_DIR = "../colmap"
OPENMVS_DIR = "../openmvs"

def run(cmd):
    print(cmd)
    subprocess.run(cmd, shell=True, check=True)

run(
    f'InterfaceCOLMAP '
    f'-i {COLMAP_DIR}/dense '
    f'-o {OPENMVS_DIR}/scene.mvs'
)

run(
    f'ReconstructMesh {OPENMVS_DIR}/scene.mvs'
)

run(
    f'RefineMesh {OPENMVS_DIR}/scene_mesh.mvs'
)

run(
    f'TextureMesh {OPENMVS_DIR}/scene_mesh_refine.mvs'
)