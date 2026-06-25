from subprocess import run

INTERFACE_COLMAP = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\InterfaceCOLMAP.exe"
RECONSTRUCT_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\ReconstructMesh.exe"
REFINE_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\RefineMesh.exe"
TEXTURE_MESH = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\TextureMesh.exe"
DENSIFY_POINT_CLOUD = r"C:\\Users\\leonilso.wrublak\\Documents\\OpenMVS_Windows_x64\\vc17\\x64\\Release\\DensifyPointCloud.exe"

def run_openmvs(COLMAP_DIR, OPENMVS_DIR):

    dense_dir = COLMAP_DIR / "dense"
    images_dir = dense_dir / "images"

    print("\n[5/5] OpenMVS - Interface COLMAP")
    run(
        [
            INTERFACE_COLMAP,
            "-i",
            dense_dir,
            "-o",
            OPENMVS_DIR / "scene.mvs",
            "--image-folder",
            images_dir,
            "-w",
            OPENMVS_DIR
        ],
        check=True
    )

    print("\nOpenMVS - Dense Point Cloud")
    run(
        [
            DENSIFY_POINT_CLOUD,
            OPENMVS_DIR / "scene.mvs",
            "-w",
            OPENMVS_DIR
        ],
        check=True
    )

    print("\n[7/9] OpenMVS - Reconstruct Mesh")

    run(
        [
            RECONSTRUCT_MESH,
            "-i",
            OPENMVS_DIR / "scene_dense.mvs",
            "-o",
            OPENMVS_DIR / "scene_dense_mesh.ply",
            "-w",
            OPENMVS_DIR
        ],
        check=True
    )

    print("\n[8/9] OpenMVS - Refine Mesh")

    run(
        [
            REFINE_MESH,
            "-i",
            OPENMVS_DIR / "scene_dense.mvs",
            "-m",
            OPENMVS_DIR / "scene_dense_mesh.ply",
            "-o",
            OPENMVS_DIR / "scene_dense_mesh_refine.ply",
            "--resolution-level",
            "1",
            "--max-views",
            "8",
            "--scales",
            "3",
            "--max-face-area",
            "16",
            "-w",
            OPENMVS_DIR
        ],
        check=True
    )

    print("\n[9/9] OpenMVS - Texture Mesh")

    run(
        [
            TEXTURE_MESH,
            "-i",
            OPENMVS_DIR / "scene_dense.mvs",
            "-m",
            OPENMVS_DIR / "scene_dense_mesh_refine.ply",
            "-o",
            OPENMVS_DIR / "scene_dense_mesh_refine_texture.obj",
            "--resolution-level", "0",
            "--min-resolution", "640",
            "--outlier-threshold", "0.03",
            "--global-seam-leveling", "0",
            "--local-seam-leveling", "0",
            "--max-texture-size", "8192",
            "--export-type", "obj",
            "-w",
            OPENMVS_DIR
        ],
        check=True
    )