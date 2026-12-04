"""Espaço e planeta Terra estilizado (EP01: abertura, mapas da Latvéria e de Nova York, cap. 7 cósmico).
build("orbita") — Terra inteira girando devagar, atmosfera, lua, sol, estrelas.
Pontos: pts["latveria"], pts["nova_york"] (posições na superfície, para marcadores e zoom-relâmpago).
latlon(lat, lon, r) devolve a posição de um ponto da superfície (o planeta tem raio R e centro na origem).
A textura vem de blender/texturas/terra_estilizada.png (gerada do Natural Earth, domínio público).
"""
import math, os, random
import bpy
from mathutils import Vector
from lib import mat, add, light, world

R = 10.0
TEX = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "texturas", "terra_estilizada.png")
_planeta = None


def latlon(lat, lon, r=R):
    """Ponto da superfície pela latitude/longitude, achado pela própria UV da esfera (sem depender de convenção)."""
    u, v = (lon + 180) / 360, (lat + 90) / 180
    me = _planeta.data; uv = me.uv_layers.active.data
    melhor, dist = None, 9
    for poly in me.polygons:
        for li in poly.loop_indices:
            d = (uv[li].uv[0] - u) ** 2 + (uv[li].uv[1] - v) ** 2
            if d < dist:
                dist, melhor = d, me.loops[li].vertex_index
    p = _planeta.matrix_world @ me.vertices[melhor].co
    return p.normalized() * r


def _material_terra():
    m = bpy.data.materials.new("terra"); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.abspath(TEX)); t.interpolation = "Closest"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.8
    nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 0.12
    return m


def _material_atmosfera():
    m = bpy.data.materials.new("atmosfera"); m.use_nodes = True; m.blend_method = "BLEND"
    if hasattr(m, "shadow_method"):
        m.shadow_method = "NONE"
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial"); lw = nt.nodes.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = 0.35
    em = nt.nodes.new("ShaderNodeEmission"); em.inputs[0].default_value = (0.45, 0.75, 1.0, 1); em.inputs[1].default_value = 3
    tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lw.outputs["Facing"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def build(variante="orbita"):
    global _planeta
    random.seed(61)
    world("#05070F", 0.15)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=R, location=(0, 0, 0))
    _planeta = bpy.context.active_object; _planeta.name = "terra"; bpy.ops.object.shade_smooth()
    _planeta.data.materials.append(_material_terra())
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R * 1.045, location=(0, 0, 0))
    at = bpy.context.active_object; at.name = "atmosfera"; bpy.ops.object.shade_smooth(); at.data.materials.append(_material_atmosfera())
    pts = {"latveria": latlon(45.9, 21.8), "nova_york": latlon(40.7, -74.0), "centro": Vector((0, 0, 0))}
    # gira o planeta para a Europa ficar de frente para -Y (onde fica a câmera padrão)
    alvo = pts["latveria"]
    _planeta.rotation_euler.z = math.atan2(-1, 0) - math.atan2(alvo.y, alvo.x)
    bpy.context.view_layer.update()
    pts["latveria"] = latlon(45.9, 21.8); pts["nova_york"] = latlon(40.7, -74.0)
    # rotação lenta contínua (linear), útil para planos de abertura
    _planeta.keyframe_insert("rotation_euler", index=2, frame=1)
    _planeta.rotation_euler.z += math.radians(12)
    _planeta.keyframe_insert("rotation_euler", index=2, frame=240)
    for fc in _planeta.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    _planeta.rotation_euler.z -= math.radians(12)
    # sol, lua, estrelas, cometa
    light("SUN", rot=(70, 0, -40), energy=4.5, color=(1, 0.97, 0.92), size=1)
    add("uv_sphere", (-160, 260, 90), (14, 14, 14), m=mat("sol_disco", "#FFE9A8", emit=25))
    add("uv_sphere", (26, 30, 9), (2.7, 2.7, 2.7), m=mat("lua_cinza", "#C9C6BE", rough=0.95))
    E = mat("estrela", "#FFFFFF", emit=8)
    for _ in range(420):
        d = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
        if d.y < -0.2:
            continue  # nada de estrela atrás da câmera padrão
        add("ico_sphere", tuple(d * 320), (random.uniform(0.3, 0.9),) * 3, m=E, subdivisions=1)
    add("cone", (-40, 120, 40), (1, 1, 1), rot=(0, -70, 25), m=mat("cometa", "#BFE6FF", emit=6), radius1=0.6, radius2=0, depth=14)
    return pts


def previa(variante):
    return ([("1_orbita", (0, -38, 8), (0, 0, 2), 35, 38), ("2_europa", (3, -19, 12), (0, -9, 6.8), 45, 10),
             ("3_lua_e_terra", (30, -26, 10), (8, 10, 4), 28, 40)], [])
