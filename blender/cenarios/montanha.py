"""Montanha nevada (EP01, cap. 2): a fuga de Werner com Victor.
build("tempestade") — noite, nevasca caindo, luar frio, vento.   build("amanhecer") — neve parada, céu rosado.
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, light, world
import comum


def build(variante="tempestade"):
    random.seed(41)
    noite = variante == "tempestade"
    pts = {}
    # encosta: plano inclinado e ondulado coberto de neve
    bpy.ops.mesh.primitive_plane_add(size=140, location=(0, 0, 0))
    e = bpy.context.active_object; e.name = "encosta"
    m = e.modifiers.new("sub", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 6
    tex = bpy.data.textures.new("dunas", "CLOUDS"); tex.noise_scale = 9
    d = e.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = 2.2
    for mod in list(e.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for v in e.data.vertices:
        v.co.z += v.co.y * 0.28 + (0 if abs(v.co.x) > 4 else -0.4 * (1 - abs(v.co.x) / 4))  # sobe ao fundo; trilha
    e.data.materials.append(mat("neve_chao", "#DDE6F2" if not noite else "#B9C6DC", rough=0.9))
    bpy.ops.object.shade_smooth()
    ROCHA = mat("rocha_neve", "#4A5060", rough=0.95)
    for _ in range(26):
        x, y = random.uniform(-25, 25), random.uniform(-6, 40)
        if abs(x) < 3:
            continue
        add("ico_sphere", (x, y, y * 0.28 + 0.2), (random.uniform(0.6, 1.8), random.uniform(0.6, 1.5), random.uniform(0.4, 1.0)),
            m=ROCHA, subdivisions=1)
    F, T, N = mat("pinho_n", "#1F3B2C"), mat("pinho_tronco", "#3A2A20"), mat("neve_galho", "#E9EEF6")
    for _ in range(70):
        x, y = random.uniform(-35, 35), random.uniform(-10, 55)
        if abs(x) < 4:
            continue
        comum.pinheiro((x, y, y * 0.28 - 0.3), random.uniform(3, 7), F, T, N)
    comum.montanhas(8, r=(70, 90), h=(35, 55), noite=noite, setor=(55, 125))
    # pegadas na trilha
    for k in range(18):
        add("cylinder", (0.25 * (-1) ** k, -2 + k * 0.7, (-2 + k * 0.7) * 0.28 - 0.38), (0.09, 0.14, 0.02),
            m=mat("pegada", "#9FAFC8"), vertices=10)
    pts["trilha"] = Vector((0, 4, 4 * 0.28 - 0.4))
    if noite:
        comum.ceu_noite(lua=(-50, 120, 40), estrelas=60, luar=1.2)
        world("#1A2440", 0.5)
        light("AREA", (-3, 8, 5), (-60, 0, 200), energy=260, color=(0.65, 0.75, 1.0), size=4)  # luar nos rostos
        comum.neve_caindo(n=500, area=(26, 26, 12), centro=(0, 4, 0), vento=(3.0, 0.8))
    else:
        world("#F3C9B8", 0.9)
        light("SUN", rot=(80, 0, 160), energy=2.2, color=(1.0, 0.72, 0.55), size=3)
        add("uv_sphere", (30, 150, 12), (6, 6, 6), m=mat("sol_nascente", "#FFD9A0", emit=6))
    return pts


def previa(variante):
    return ([("1_geral_alto", (6, -16, 9), (0, 10, 2), 24, 18), ("2_trilha_olhos", (0.6, -3.5, 0.4), (0, 4, 1.0), 30, 6),
             ("3_frente_rostos", (-1.0, 6.4, 6.4 * 0.28 + 0.9), (0.2, 3.3, 3.3 * 0.28 + 0.6), 30, 3.3)],
            [("werner", (0, 3.6, 3.6 * 0.28 - 0.4), 180), ("victor_crianca", (0.6, 3.1, 3.1 * 0.28 - 0.4), 180)])
