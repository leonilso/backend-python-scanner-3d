import subprocess
from pathlib import Path
import os
from typing import List, Tuple
from rembg import remove
from PIL import Image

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

SOURCE_IMAGES_DIR = PROJECT_DIR / "uploads" / "sessions" / "scan_reenvio"
IMAGES_CLEAN_DIR = PROJECT_DIR / "images_clean"
IMAGES_DIR = IMAGES_CLEAN_DIR
COLMAP_DIR = PROJECT_DIR / "colmap"
OPENMVS_DIR = PROJECT_DIR / "openmvs"
OUTPUT_DIR = PROJECT_DIR / "output"

IMAGES_CLEAN_DIR.mkdir(exist_ok=True)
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

def preprocess_images_remove_background():
    print("\n[0/8] Removendo fundos das imagens com IA...")
    IMAGES_CLEAN_DIR.mkdir(exist_ok=True)
    
    for img_path in SOURCE_IMAGES_DIR.glob('*.*'):
        if img_path.suffix.lower() in ['.jpg', '.jpeg', '.png']:
            output_path = IMAGES_CLEAN_DIR / f"{img_path.stem}.png"
            
            if not output_path.exists():
                input_image = Image.open(img_path)
                # Remove o fundo e salva com canal Alpha (fundo transparente)
                output_image = remove(input_image)
                
                # Para evitar problemas com o COLMAP, criamos um fundo branco puro ou preto puro
                bg = Image.new("RGBA", output_image.size, (50, 205, 50, 255))
                final_image = Image.alpha_composite(bg, output_image).convert("RGB")
                
                final_image.save(output_path)
                print(f"Limpa: {output_path.name}")

# ==================================================
# ETAPA 1 - COLMAP
# ==================================================

def run_colmap():

    database = COLMAP_DIR / "database.db"
    sparse_dir = COLMAP_DIR / "sparse"
    dense_dir = COLMAP_DIR / "dense"

    sparse_dir.mkdir(exist_ok=True)


    print("\n[1/8] Feature Extraction")

    run(
        f'"{COLMAP}" feature_extractor '
        f'--database_path "{database}" '
        f'--image_path "{IMAGES_DIR}" '
        f'--FeatureExtraction.use_gpu 0 '
        f'--SiftExtraction.max_num_features 8192 '      # era 2048
        f'--SiftExtraction.estimate_affine_shape 1 '    # mais robusto
        f'--SiftExtraction.domain_size_pooling 1'       # mais robusto
    )

    print("\n[2/8] Feature Matching")

    run(
        f'"{COLMAP}" exhaustive_matcher '
        f'--database_path "{database}" '
        f'--FeatureMatching.use_gpu 0'
    )

    print("\n[3/8] Sparse Reconstruction")

    run(
        f'"{COLMAP}" mapper '
        f'--database_path "{database}" '
        f'--image_path "{IMAGES_DIR}" '
        f'--output_path "{sparse_dir}"'
    )

    sparse_model = sparse_dir / "0"

    if not sparse_model.exists():
        raise RuntimeError(
            "Nenhum modelo esparso foi gerado pelo COLMAP."
        )

    print("\n[4/8] Image Undistorter")

    run(
        f'"{COLMAP}" image_undistorter '
        f'--image_path "{IMAGES_DIR}" '
        f'--input_path "{sparse_model}" '
        f'--output_path "{dense_dir}" '
        f'--output_type COLMAP'
    )

# ==================================================
# ETAPA 2 - OPENMVS
# ==================================================

def run_openmvs():

    dense_dir = COLMAP_DIR / "dense"
    images_dir = dense_dir / "images"

    print("\n[5/5] OpenMVS - Interface COLMAP")
    run(
        f'"{INTERFACE_COLMAP}" '
        f'-i "{dense_dir}" '
        f'-o "{OPENMVS_DIR / "scene.mvs"}" '
        f'--image-folder "{images_dir}" '
        f'-w "{OPENMVS_DIR}"'          # <-- working folder explícito
    )

    print("\nOpenMVS - Dense Point Cloud")
    run(
        f'"{DENSIFY_POINT_CLOUD}" '
        f'"{OPENMVS_DIR / "scene.mvs"}" '
        f'-w "{OPENMVS_DIR}"'          # <-- idem em todos os passos
    )

    print("\n[7/9] OpenMVS - Reconstruct Mesh")

    run(
        f'"{RECONSTRUCT_MESH}" '
        f'-i "{OPENMVS_DIR / "scene_dense.mvs"}" '
        f'-o "{OPENMVS_DIR / "scene_dense_mesh.ply"}" '
        f'-w "{OPENMVS_DIR}"'
    )

    print("\n[8/9] OpenMVS - Refine Mesh")

    run(
        f'"{REFINE_MESH}" '
        f'-i "{OPENMVS_DIR / "scene_dense.mvs"}" '
        f'-m "{OPENMVS_DIR / "scene_dense_mesh.ply"}" '
        f'-o "{OPENMVS_DIR / "scene_dense_mesh_refine.ply"}" '
        f'--resolution-level 1 '
        f'--max-views 8 '
        f'--scales 3 '
        f'--max-face-area 16 '
        f'-w "{OPENMVS_DIR}"'
    )

    print("\n[9/9] OpenMVS - Texture Mesh")

    run(
        f'"{TEXTURE_MESH}" '
        f'-i "{OPENMVS_DIR / "scene_dense.mvs"}" '
        f'-m "{OPENMVS_DIR / "scene_dense_mesh_refine.ply"}" '
        f'-o "{OPENMVS_DIR / "scene_dense_mesh_refine_texture.obj"}" '
        f'--resolution-level 0 '
        f'--min-resolution 640 '
        f'--outlier-threshold 0.03 '
        f'--global-seam-leveling 0 '
        f'--local-seam-leveling 0 '
        f'--max-texture-size 8192 '
        f'--export-type obj '
        f'-w "{OPENMVS_DIR}"'
    )
# ==================================================
# ETAPA 3 - BLENDER
# ==================================================

def create_blend():
    obj_file = OPENMVS_DIR / "scene_dense_mesh_refine_texture.obj"

    if not obj_file.exists():
        raise RuntimeError(f"OBJ não encontrado:\n{obj_file}")

    blender_script = OUTPUT_DIR / "blender_import.py"

    blender_script.write_text(f'''
import bpy
import bmesh
import math

# Limpa a cena inicial
bpy.ops.wm.read_factory_settings(use_empty=True)

# Importa o modelo
bpy.ops.wm.obj_import(filepath=r"{obj_file}")

# Seleciona o objeto importado
obj = bpy.context.selected_objects[0]
bpy.context.view_layer.objects.active = obj

# 1. Separa a malha por partes soltas (Loose Parts)
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.separate(type='LOOSE')
bpy.ops.object.mode_set(mode='OBJECT')

# 2. Identifica a maior malha (com mais vértices) e deleta o resto
meshes = [o for o in bpy.context.selected_objects if o.type == 'MESH']
largest_mesh = max(meshes, key=lambda m: len(m.data.vertices))

for m in meshes:
    if m != largest_mesh:
        bpy.data.objects.remove(m, do_unlink=True)

# Torna a malha principal o objeto ativo
bpy.context.view_layer.objects.active = largest_mesh
largest_mesh.select_set(True)


# =========================================================================
# NOVO: REMOÇÃO DE FACES/ARESTAS POR COR CHROMA KEY (50, 205, 50)
# =========================================================================

# Normaliza a cor alvo de 0-255 para o padrão do Blender (0.0 - 1.0)
target_r, target_g, target_b = 50/255, 205/255, 50/255
tolerance = 0.30  # Proximidade da cor. Aumente se ainda sobrar verde, diminua se deletar o que não deve.

# Tenta encontrar o mapa de textura acoplado ao material
image = None
for mat in largest_mesh.data.materials:
    if mat and mat.use_nodes:
        for node in mat.node_tree.nodes:
            if node.type == 'TEX_IMAGE' and node.image:
                image = node.image
                break
    if image: break

bm = bmesh.new()
bm.from_mesh(largest_mesh.data)
faces_to_delete = []

if image:
    # Otimização crítica: Transforma os pixels em uma tupla nativa para velocidade
    pixels = image.pixels[:]
    width, height = image.size[0], image.size[1]
    uv_layer = bm.loops.layers.uv.active
    
    if uv_layer:
        for face in bm.faces:
            sum_r = sum_g = sum_b = 0
            for loop in face.loops:
                uv = loop[uv_layer].uv
                # Mapeia a coordenada UV para o pixel correspondente
                x = int(uv.x * (width - 1)) % width
                y = int(uv.y * (height - 1)) % height
                idx = (y * width + x) * 4
                sum_r += pixels[idx]
                sum_g += pixels[idx+1]
                sum_b += pixels[idx+2]
            
            # Tira a média de cor da face baseada nos seus cantos (loops)
            n = len(face.loops)
            if n > 0:
                avg_r, avg_g, avg_b = sum_r/n, sum_g/n, sum_b/n
                dist = math.sqrt((avg_r - target_r)**2 + (avg_g - target_g)**2 + (avg_b - target_b)**2)
                if dist < tolerance:
                    faces_to_delete.append(face)
else:
    # Fallback: Se não houver imagem de textura, tenta ler por "Vertex Colors" (Atributos de cor)
    color_layer = bm.loops.layers.color.active
    if color_layer:
        for face in bm.faces:
            sum_r = sum_g = sum_b = 0
            for loop in face.loops:
                col = loop[color_layer]
                sum_r += col[0]
                sum_g += col[1]
                sum_b += col[2]
            n = len(face.loops)
            if n > 0:
                avg_r, avg_g, avg_b = sum_r/n, sum_g/n, sum_b/n
                dist = math.sqrt((avg_r - target_r)**2 + (avg_g - target_g)**2 + (avg_b - target_b)**2)
                if dist < tolerance:
                    faces_to_delete.append(face)

# Executa a remoção das faces identificadas
if faces_to_delete:
    bmesh.ops.delete(bm, geom=faces_to_delete, context='FACES')
    
    # Limpeza extra: Remove arestas que ficaram "órfãs" (soltas no espaço) após deletar as faces
    orphan_edges = [e for e in bm.edges if not e.link_faces]
    if orphan_edges:
        bmesh.ops.delete(bm, geom=orphan_edges, context='EDGES')
        
    bm.to_mesh(largest_mesh.data)
    largest_mesh.data.update()

bm.free()
# =========================================================================


# 3. Centraliza a origem da malha principal
bpy.ops.object.origin_set(
    type='ORIGIN_GEOMETRY',
    center='BOUNDS'
)
largest_mesh.location = (0, 0, 0)

# 4. Assenta o objeto no chão (Eixo Z = 0)
bbox = [largest_mesh.matrix_world @ v.co for v in largest_mesh.data.vertices]
min_z = min(v.z for v in bbox)
largest_mesh.location.z -= min_z

# Salva o arquivo Blender
bpy.ops.wm.save_as_mainfile(filepath=r"{OUTPUT_DIR / 'modelo_limpo.blend'}")
''')

    run(f'"{BLENDER}" --background --python "{blender_script}"')
# ==================================================
# MAIN
# ==================================================

if __name__ == "__main__":

    if not SOURCE_IMAGES_DIR.exists():
        raise RuntimeError(
            f"Pasta de imagens não encontrada:\n{SOURCE_IMAGES_DIR}"
        )

    print("\nINICIANDO PIPELINE DE FOTOGRAMETRIA\n")

    preprocess_images_remove_background()
    run_colmap()
    run_openmvs()
    create_blend()

    print("\nPROCESSO CONCLUÍDO\n")

    print("Arquivo Blender:")
    print(OUTPUT_DIR / "modelo_limpo.blend")