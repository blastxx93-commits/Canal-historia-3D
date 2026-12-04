"""Mosteiro no Tibete e a forja (EP01, cap. 4).
build("exterior") — mosteiro no alto de um pico acima das nuvens, paredes caiadas, faixas cor de vinho, telhados dourados,
                    bandeiras de oração.   build("forja") — sala de pedra, fornalha em brasa, bigorna com a máscara, faíscas.
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, tube, light, world
import comum


def _predio(x, y, z, lx, ly, h, rz=0):
    BR, VI, OU = mat("cal", "#EDE6D6", rough=0.95), mat("vinho_mosteiro", "#6E1F24"), mat("ouro_telhado", "#D9A93A", rough=0.4)
    add("cone", (x, y, z + h / 2), (lx, ly, 1), rot=(0, 0, rz), m=BR, radius1=1.0, radius2=0.86, depth=h, vertices=4)
    add("cube", (x, y, z + h - 0.35), (lx * 0.66, ly * 0.66, 0.35), rot=(0, 0, rz + 45), m=VI)
    add("cube", (x, y, z + h + 0.15), (lx * 0.55, ly * 0.55, 0.15), rot=(0, 0, rz + 45), m=OU)
    JA = mat("janela_mosteiro", "#2A1C16")
    for k in range(3):
        add("cube", (x + (k - 1) * lx * 0.4, y - ly * 0.62, z + h * 0.55), (0.18, 0.05, 0.3), m=JA)


def build_exterior():
    random.seed(51)
    world("#BFD8F0", 1.0)
    light("SUN", rot=(45, 0, 40), energy=3.5, color=(1, 0.96, 0.9), size=2)
    ROCHA, NEVE = mat("rocha_pico", "#6A6E7A", rough=0.95), mat("neve_pico", "#F2F5FA")
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=30, radius2=6, depth=40, location=(0, 0, -5))
    p = bpy.context.active_object
    sb = p.modifiers.new("sub", "SUBSURF"); sb.subdivision_type = "SIMPLE"; sb.levels = sb.render_levels = 4
    d = p.modifiers.new("disp", "DISPLACE"); d.strength = 3.5
    d.texture = bpy.data.textures.new("pico", "VORONOI"); d.texture.noise_scale = 6
    p.data.materials.append(ROCHA)
    add("cylinder", (0, 0, 15.2), (6.5, 6.5, 0.4), m=NEVE, vertices=24)
    Z = 15.6
    _predio(0, 1.5, Z, 4.5, 3.2, 6)
    _predio(-5.2, -0.5, Z, 2.4, 2.2, 4, 10); _predio(4.8, -1.0, Z, 2.2, 2.0, 3.5, -12)
    _predio(-2.5, 4.5, Z + 4, 2.0, 1.8, 3)
    for k in range(40):  # escadaria descendo pela encosta
        a = math.radians(-95 + k * 4); r = 7 + k * 0.35
        add("cube", (r * math.cos(a), r * math.sin(a), Z - 0.4 - k * 0.45), (0.9, 0.5, 0.12), rot=(0, 0, math.degrees(a) + 90),
            m=mat("degrau", "#8A8478"))
    cores = ["#2F6EC8", "#F2F2F2", "#D23A2A", "#2E9A4F", "#E8C43A"]          # bandeiras de oração (5 cores tradicionais)
    for (a0, a1) in ((-3.5, 3.0), (-1, 5.5)):
        pts_ = [(-6, a0, Z + 4.5), (0, (a0 + a1) / 2 - 0.5, Z + 3.6), (6, a1, Z + 4.5)]
        tube(pts_, 0.01, m=mat("corda", "#3A2A20"))
        for k in range(14):
            t = k / 13; x = -6 + 12 * t; y = a0 + (a1 - a0) * t - 0.5 * (1 - (2 * t - 1) ** 2); z = Z + 4.5 - 0.9 * (1 - (2 * t - 1) ** 2)
            add("cube", (x, y, z - 0.22), (0.18, 0.01, 0.2), m=mat("bandeira" + cores[k % 5], cores[k % 5], rough=0.9))
    NUV = mat("nuvem", "#FFFFFF", rough=1.0)
    for _ in range(70):  # mar de nuvens abaixo do mosteiro
        a = random.uniform(0, math.tau); r = random.uniform(14, 70)
        add("uv_sphere", (r * math.cos(a), r * math.sin(a), random.uniform(1, 5)), (random.uniform(4, 9), random.uniform(3, 6), 2.2), m=NUV)
    comum.montanhas(9, r=(80, 100), h=(40, 60), noite=False, setor=(20, 160))
    return {"mosteiro": Vector((0, 1.5, Z))}


def build_forja():
    random.seed(52)
    world("#0E0A08", 0.2)
    PEDRA = mat("pedra_forja", "#3A3430", rough=0.95)
    add("cube", (0, 0, -0.05), (6, 6, 0.05), m=PEDRA)
    for (x, y, sx, sy) in ((0, 6, 6, 0.3), (-6, 0, 0.3, 6), (6, 0, 0.3, 6)):
        add("cube", (x, y, 3), (sx, sy, 3), m=PEDRA)
    # fornalha em brasa
    add("cube", (0, 5.2, 1.4), (1.6, 0.8, 1.4), m=mat("tijolo_forja", "#4A2E24"), bevel=0.05)
    add("cube", (0, 4.38, 1.0), (0.8, 0.05, 0.5), m=mat("brasa", "#FF6A1A", emit=14))
    add("cone", (0, 5.2, 3.6), (1, 0.6, 1), m=mat("coifa", "#2A2420"), radius1=1.8, radius2=0.5, depth=1.6, vertices=4)
    comum.fogo((0, 4.7, 0.55), tam=0.6, luz=900)
    # bigorna + martelo + máscara recém-forjada (incandescente nas bordas)
    FER = mat("ferro_bigorna", "#2E3238", rough=0.5)
    add("cube", (0, 1.5, 0.35), (0.35, 0.3, 0.35), m=FER, bevel=0.03)
    add("cube", (0, 1.5, 0.82), (0.75, 0.28, 0.12), m=FER, bevel=0.03)
    add("cone", (0.95, 1.5, 0.82), (1, 0.6, 0.6), rot=(0, 90, 0), m=FER, radius1=0.18, radius2=0, depth=0.5)
    # a máscara recém-forjada, em pé sobre a bigorna, ainda incandescente: olhos e boca recortados
    QUENTE = mat("mascara_quente", "#B8452A", rough=0.35, emit=0.6)
    add("cube", (0, 1.48, 1.32), (0.3, 0.06, 0.36), rot=(-12, 0, 0), m=QUENTE, bevel=0.14, subsurf=1)
    FENDA = mat("fenda", "#1A0A06")
    for s_ in (-1, 1):
        add("uv_sphere", (s_ * 0.11, 1.41, 1.39), (0.075, 0.02, 0.035), m=FENDA)
        add("cube", (s_ * 0.11, 1.405, 1.46), (0.09, 0.012, 0.02), rot=(-12, s_ * -15, 0), m=mat("brasa_borda", "#FFB347", emit=8))
    add("cube", (0, 1.43, 1.17), (0.09, 0.015, 0.03), m=FENDA)
    for k in range(5):
        add("cube", (-0.06 + k * 0.03, 1.415, 1.17), (0.006, 0.012, 0.025), m=QUENTE)
    add("cylinder", (-0.6, 1.2, 0.95), (0.03, 0.03, 0.35), rot=(0, 70, 20), m=mat("cabo_martelo", "#5A3A24"))
    add("cube", (-0.92, 1.1, 1.06), (0.08, 0.08, 0.12), rot=(0, 70, 20), m=FER)
    FAI = mat("faisca", "#FFC24F", emit=15)
    for _ in range(40):  # faíscas subindo
        o = add("ico_sphere", (random.uniform(-0.4, 0.4), 1.5 + random.uniform(-0.3, 0.3), 1.1), (0.015,) * 3, m=FAI, subdivisions=1)
        o.keyframe_insert("location", frame=1)
        o.location.z += random.uniform(1.0, 2.5); o.location.x += random.uniform(-0.6, 0.6)
        o.keyframe_insert("location", frame=random.randint(20, 60))
    light("POINT", (0, 1.5, 1.6), energy=70, color=(1, 0.5, 0.25), size=0.3)
    light("AREA", (2.5, -3, 3), (60, 0, 35), energy=120, color=(0.6, 0.7, 1.0), size=3)  # contraluz fria de preenchimento
    return {"bigorna": __import__("mathutils").Vector((0, 1.5, 0.9))}


def build(variante="exterior"):
    return build_exterior() if variante == "exterior" else build_forja()


def previa(variante):
    if variante == "exterior":
        return ([("1_geral", (32, -40, 22), (0, 0, 16), 30, 50), ("2_baixo_escada", (4, -9, 13.5), (0, 1, 19), 22, 10),
                 ("3_bandeiras", (-3, -5, 18.5), (0, 2, 19.5), 28, 6)], [("monge", (1.5, -2.5, 15.6), 20)])
    return ([("1_geral", (3.5, -4.5, 2.2), (0, 2.5, 1.0), 22, 6), ("2_bigorna_baixo", (0.5, -0.4, 0.75), (0, 1.5, 1.0), 30, 2.0),
             ("3_contraluz", (-1.5, 3.6, 1.4), (0, 0.5, 1.2), 24, 3)],
            [("monge", (1.6, 2.2, 0), 130), ("victor_jovem", (-1.2, 0.6, 0), -40)])
