from pathlib import Path
from preprocess_images_remove_background import preprocess_images_remove_background
from run_colmap import run_colmap
from run_openmvs import run_openmvs
from create_blend import create_blend

def run_pipeline(session_id: str):

    PROJECT_DIR = Path(__file__).parent.resolve()

    SOURCE_IMAGES_DIR = (
        PROJECT_DIR /
        "uploads" /
        "sessions" /
        session_id
    )

    OUTPUT_DIR = (
        PROJECT_DIR /
        "output" /
        session_id
    )

    COLMAP_DIR = (
        PROJECT_DIR /
        "colmap" /
        session_id
    )

    OPENMVS_DIR = (
        PROJECT_DIR /
        "openmvs" /
        session_id
    )

    IMAGES_CLEAN_DIR = (
        PROJECT_DIR /
        "images_clean" /
        session_id
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    COLMAP_DIR.mkdir(parents=True, exist_ok=True)
    OPENMVS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    preprocess_images_remove_background(
        SOURCE_IMAGES_DIR,
        IMAGES_CLEAN_DIR
    )

    run_colmap(
        IMAGES_CLEAN_DIR,
        COLMAP_DIR
    )

    run_openmvs(
        COLMAP_DIR,
        OPENMVS_DIR
    )

    create_blend(
        OPENMVS_DIR,
        OUTPUT_DIR,
        session_id
    )


def run_pipeline_quebrado(session_id: str):

    PROJECT_DIR = Path(__file__).parent.resolve()

    SOURCE_IMAGES_DIR = (
        PROJECT_DIR /
        "uploads" /
        "sessions" /
        session_id
    )

    OUTPUT_DIR = (
        PROJECT_DIR /
        "output" /
        session_id
    )

    COLMAP_DIR = (
        PROJECT_DIR /
        "colmap" /
        session_id
    )

    OPENMVS_DIR = (
        PROJECT_DIR /
        "openmvs" /
        session_id
    )

    IMAGES_CLEAN_DIR = (
        PROJECT_DIR /
        "images_clean" /
        session_id
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    COLMAP_DIR.mkdir(parents=True, exist_ok=True)
    OPENMVS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    run_openmvs(
        COLMAP_DIR,
        OPENMVS_DIR
    )

    create_blend(
        OPENMVS_DIR,
        OUTPUT_DIR,
        session_id
    )