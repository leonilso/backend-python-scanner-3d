import subprocess
from pathlib import Path

IMAGES = "uploads\sessions\scan_1782123838887"
COLMAP_DIR = "colmap"
OPENMVS_DIR = "openmvs"

Path(COLMAP_DIR).mkdir(exist_ok=True)
Path(OPENMVS_DIR).mkdir(exist_ok=True)

def run(cmd):
    print("Executando:", cmd)
    subprocess.run(cmd, shell=True, check=True)

# 1. Feature Extraction
run(
    f'colmap feature_extractor '
    f'--database_path {COLMAP_DIR}/database.db '
    f'--image_path {IMAGES}'
)

# 2. Matching
run(
    f'colmap exhaustive_matcher '
    f'--database_path {COLMAP_DIR}/database.db'
)

# 3. Sparse Reconstruction
Path(f"{COLMAP_DIR}/sparse").mkdir(exist_ok=True)

run(
    f'colmap mapper '
    f'--database_path {COLMAP_DIR}/database.db '
    f'--image_path {IMAGES} '
    f'--output_path {COLMAP_DIR}/sparse'
)

# 4. Dense Workspace
run(
    f'colmap image_undistorter '
    f'--image_path {IMAGES} '
    f'--input_path {COLMAP_DIR}/sparse/0 '
    f'--output_path {COLMAP_DIR}/dense '
    f'--output_type COLMAP'
)

# 5. Dense Stereo
run(
    f'colmap patch_match_stereo '
    f'--workspace_path {COLMAP_DIR}/dense'
)

# 6. Fusion
run(
    f'colmap stereo_fusion '
    f'--workspace_path {COLMAP_DIR}/dense '
    f'--output_path {COLMAP_DIR}/dense/fused.ply'
)