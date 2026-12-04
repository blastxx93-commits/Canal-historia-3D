"""Portal do inferno (EP01, cap. 6): escadaria de pedra descendo para uma caverna vermelha, rio de lava, agulhas de
rocha, um anel de fogo como portal e brasas no ar; silhueta de Mefisto (chifres, olhos acesos) ao fundo.
build("portal") | build("libertacao") (luz suave e dourada descendo: a alma da mãe sendo libertada).
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, empty, light, world
import comum


def mefisto(loc, escala=3.0):
    raiz = empty("MEFISTO", loc)
    S = mat("sombra_mefisto", "#120608", rough=1.0)
    x, y, z = loc
    add("cone", (x, y, z + 1.2 * escala), (1, 0.7, 1), m=S, radius1=0.9 * escala, radius2=0.35 * escala, depth=2.4 * escala, parent=raiz)
    add("cube", (x, y, z + 2.75 * escala), (0.42 * escala, 0.36 * escala, 0.45 * escala), m=S, bevel=0.15 * escala, parent=raiz)
    for s in (-1, 1):
        add("cone", (x + s * 0.32 * escala, y, z + 3.4 * escala), (1, 1, 1), rot=(0, s * -28, 0), m=S,
            radius1=0.12 * escala, radius2=0, depth=0.9 * escala, parent=raiz)
        add("uv_sphere", (x + s * 0.16 * escala, y - 0.37 * escala, z + 2.82 * escala), (0.07 * escala, 0.02, 0.035 * escala),
            m=mat("olho_mefisto", "#FF3A1A", emit=25), parent=raiz)
    return raiz


def build(variante="portal"):
    random.seed(81)
    pts = {}
    world("#2A0806", 0.6)
    ROCHA = mat("rocha_inferno", "#2A1614", rough=0.95)
    bpy.ops.mesh.primitive_plane_add(size=120, location=(0, 0, -6))
    c = bpy.context.active_object
    sb = c.modifiers.new("sub", "SUBSURF"); sb.subdivision_type = "SIMPLE"; sb.levels = sb.render_levels = 5
    d = c.modifiers.new("disp", "DISPLACE"); d.strength = 3; d.texture = bpy.data.textures.new("lava_chao", "VORONOI")
    c.data.materials.append(ROCHA)
    # escadaria descendo (da câmera para o fundo)
    for k in range(22):
        add("cube", (0, -6 + k * 1.0, 6 - k * 0.55), (2.2, 0.55, 0.3), m=mat("degrau_inferno", "#3A2622"), bevel=0.04)
    # rio de lava em curva
    LAVA = mat("lava", "#FF4A10", rough=0.3, emit=9)
    for k in range(60):
        t = k / 59; x = -30 + 60 * t; y = 22 + 6 * math.sin(t * 5)
        add("cylinder", (x, y, -5.6), (2.4, 2.4, 0.15), m=LAVA, vertices=16)
    for k in range(5):
        l = light("POINT", (-24 + k * 12, 22, -3.5), energy=4000, color=(1, 0.35, 0.1), size=3)
        comum.flicker(l.data, "energy", -1, 900, 4)
    # agulhas de rocha
    for _ in range(40):
        a = random.uniform(0.3, math.pi - 0.3); r = random.uniform(18, 55)
        h = random.uniform(8, 26)
        add("cone", (r * math.cos(a) * 1.3, r * math.sin(a) + 5, -6 + h / 2), (1, 1, 1), m=ROCHA, radius1=random.uniform(1.5, 4),
            radius2=0, depth=h, vertices=6)
    # portal: anel de fogo vertical no fim da escadaria
    PORTAL = mat("anel_portal", "#FF7A1A", rough=0.3, emit=14)
    add("torus", (0, 16, -0.5), (1, 1, 1), rot=(90, 0, 0), m=PORTAL, major_radius=4.2, minor_radius=0.28, major_segments=64)
    add("cylinder", (0, 16.05, -0.5), (4.0, 4.0, 0.02), rot=(90, 0, 0), m=mat("veu_portal", "#5A0A08", emit=2.5), vertices=48)
    for k in range(14):
        a = k / 14 * math.tau
        comum.fogo((4.2 * math.cos(a), 15.7, -0.5 + 4.2 * math.sin(a)), tam=0.55, cor="vermelho", luz=60)
    pts["portal"] = Vector((0, 16, -0.5))
    mefisto((0, 40, -6), escala=6.5)
    pts["mefisto"] = Vector((0, 40, 14))
    BRASA = mat("brasa_ar", "#FFB050", emit=12)
    for _ in range(120):  # brasas subindo
        o = add("ico_sphere", (random.uniform(-12, 12), random.uniform(-4, 24), random.uniform(-5, 4)), (0.03,) * 3, m=BRASA, subdivisions=1)
        o.keyframe_insert("location", frame=1); o.location.z += random.uniform(3, 8); o.keyframe_insert("location", frame=240)
    if variante == "libertacao":
        light("SPOT", (0, 14, 18), (0, 0, 0), energy=12000, color=(1, 0.9, 0.65), size=2).data.spot_size = math.radians(25)
        add("uv_sphere", (0, 14, 4), (0.6, 0.6, 0.6), m=mat("alma", "#FFF2C8", emit=30))
        pts["alma"] = Vector((0, 14, 4))
    light("AREA", (0, -8, 9), (40, 0, 0), energy=600, color=(1, 0.55, 0.4), size=6)  # preenchimento para personagens
    return pts


def previa(variante):
    return ([("1_topo_escada", (0, -9, 8.5), (0, 16, 0), 24, 24), ("2_baixo_portal", (6, 3, 0.5), (0, 16, 0), 24, 14),
             ("3_mefisto", (-16, 10, 10), (0, 40, 14), 30, 34)],
            [("destino", (0, 2, 1.95), 180), ("cynthia", (0, 15, 3.4), 0)] if variante == "libertacao" else
            [("destino", (0, 2, 1.95), 180)])
