from subprocess import run

COLMAP = r"C:\\Users\\leonilso.wrublak\\Documents\\colmap-x64-windows-nocuda\\COLMAP.bat"

def run_colmap(IMAGES_CLEAN_DIR, COLMAP_DIR):
    
    database = COLMAP_DIR / "database.db"
    sparse_dir = COLMAP_DIR / "sparse"
    dense_dir = COLMAP_DIR / "dense"

    sparse_dir.mkdir(exist_ok=True)


    print("\n[1/8] Feature Extraction")

    run(
        [
            COLMAP,
            "feature_extractor",
            "--database_path",
            database,
            "--image_path",
            IMAGES_CLEAN_DIR,
            "--FeatureExtraction.use_gpu",
            "0",
            "--SiftExtraction.max_num_features",
            "8192",
            "--SiftExtraction.estimate_affine_shape",
            "1",
            "--SiftExtraction.domain_size_pooling",
            "1"
        ],
        check=True
    )
    print("\n[2/8] Feature Matching")

    run(
        [
            COLMAP,
            "exhaustive_matcher",
            "--database_path",
            database,
            "--FeatureMatching.use_gpu",
            "0"
        ],
        check=True
    )

    print("\n[3/8] Sparse Reconstruction")

    run(
        [
            COLMAP,
            "mapper",
            "--database_path",
            database,
            "--image_path",
            IMAGES_CLEAN_DIR,
            "--output_path",
            sparse_dir
        ],
        check=True
    )

    sparse_model = sparse_dir / "0"

    if not sparse_model.exists():
        raise RuntimeError(
            "Nenhum modelo esparso foi gerado pelo COLMAP."
        )

    print("\n[4/8] Image Undistorter")

    run(
        [
            COLMAP,
            "image_undistorter",
            "--image_path",
            IMAGES_CLEAN_DIR,
            "--input_path",
            sparse_model,
            "--output_path",
            dense_dir,
            "--output_type",
            "COLMAP"
        ],
        check=True
    )