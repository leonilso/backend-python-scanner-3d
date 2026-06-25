from subprocess import run

BLENDER = r"C:\\Program Files\\Blender Foundation\\Blender 5.1\\blender.exe"

def create_blend(OPENMVS_DIR, OUTPUT_DIR, session_id):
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


