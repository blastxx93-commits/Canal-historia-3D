"""Castelo da Latvéria (EP01: gancho, cap. 5, final).

build("exterior")  castelo no alto de um penhasco, à noite: torres, muralhas com ameias, janelas acesas, estandartes.
build("trono")     sala do trono: salão comprido, colunas, janelas góticas com luar, trono de ferro, braseiros verdes,
                   estandartes com o brasão do canal (losango dourado no círculo — desenho próprio, não oficial).
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, empty, light, world
import comum

PEDRA, PEDRA_ESC = "#4A4E5C", "#2E313B"
VERDE, OURO = "#1F5E3B", "#D9A93A"


def _brasao(loc, rot, escala, parent=None):
    add("cylinder", loc, (0.5 * escala, 0.5 * escala, 0.02), rot=rot, m=mat("brasao_ouro", OURO, rough=0.4), vertices=32,
        parent=parent)
    add("cube", loc, (0.28 * escala, 0.28 * escala, 0.03), rot=(rot[0], rot[1] + 45 if rot[0] == 90 else rot[1], rot[2]),
        m=mat("brasao_verde", "#123A25"), parent=parent)


def _estandarte(x, y, z, alt, rot_z=0):
    raiz = empty("estandarte", (x, y, z))
    add("cube", (x, y, z), (0.6, 0.03, alt / 2), m=mat("estandarte", VERDE, rough=0.9), parent=raiz)
    add("cone", (x, y, z - alt / 2 - 0.3), (1, 0.05, 1), rot=(180, 0, 0), m=mat("estandarte", VERDE), radius1=0.6,
        radius2=0, depth=0.6, vertices=4, parent=raiz)
    add("cylinder", (x, y, z + alt / 2 + 0.05), (0.05, 0.05, 0.7), rot=(0, 90, 0), m=mat("haste_ouro", OURO, rough=0.4),
        parent=raiz)
    _brasao((x, y - 0.05, z + alt * 0.15), (90, 0, 0), 0.9, parent=raiz)
    raiz.rotation_euler.z = math.radians(rot_z)


def _torre(x, y, r, h, telhado=True):
    P, T = mat("pedra", PEDRA, rough=0.9), mat("telhado", "#183A2B", rough=0.7)
    add("cylinder", (x, y, h / 2), (r, r, h / 2), m=P, vertices=24)
    for k in range(10):  # ameias
        a = k / 10 * math.tau
        add("cube", (x + r * 0.92 * math.cos(a), y + r * 0.92 * math.sin(a), h + 0.25), (0.25, 0.25, 0.25), m=P)
    if telhado:
        add("cone", (x, y, h + 0.4 + r * 1.1), (1, 1, 1), m=T, radius1=r * 1.15, radius2=0, depth=r * 2.4, vertices=24)
    JAN = mat("janela_castelo", "#FFC870", emit=7)
    for k in range(int(h // 3)):
        a = random.uniform(-1.9, -1.2)
        add("cube", (x + r * math.cos(a), y + r * math.sin(a), 2 + k * 3), (0.18, 0.18, 0.35), m=JAN)


def build_exterior():
    random.seed(21)
    pts = {}
    # penhasco (rocha facetada) e terreno
    comum.chao("#2C3646", plano=0, ondas=3.0, nome="vale")
    bpy.ops.mesh.primitive_cone_add(vertices=9, radius1=26, radius2=14, depth=22, location=(0, 0, 11))
    pen = bpy.context.active_object; pen.name = "penhasco"
    sb = pen.modifiers.new("sub", "SUBSURF"); sb.subdivision_type = "SIMPLE"; sb.levels = sb.render_levels = 4
    d = pen.modifiers.new("disp", "DISPLACE"); d.strength = 3.0
    d.texture = bpy.data.textures.new("rocha", "VORONOI"); d.texture.noise_scale = 5
    pen.data.materials.append(mat("rocha", "#3C4152", rough=0.95))
    Z = 22
    P = mat("pedra", PEDRA, rough=0.9)
    # muralha com ameias em volta
    for k in range(28):
        a = k / 28 * math.tau
        add("cube", (11 * math.cos(a), 11 * math.sin(a), Z + 2), (1.3, 0.6, 2), rot=(0, 0, math.degrees(a) + 90), m=P)
        add("cube", (11.2 * math.cos(a), 11.2 * math.sin(a), Z + 4.3), (0.4, 0.5, 0.35), rot=(0, 0, math.degrees(a) + 90), m=P)
    # torre de menagem + torres
    add("cube", (0, 2, Z + 7), (5, 4, 7), m=P, bevel=0.1)
    for (x, y) in ((-5, -2), (5, -2), (-5, 6), (5, 6)):
        add("cylinder", (x, y, Z + 9), (1.4, 1.4, 9), m=P, vertices=20)
        add("cone", (x, y, Z + 20.5), (1, 1, 1), m=mat("telhado", "#183A2B"), radius1=1.8, radius2=0, depth=5, vertices=20)
    _torre_central_h = 26
    add("cylinder", (0, 2, Z + _torre_central_h / 2), (2.2, 2.2, _torre_central_h / 2), m=P, vertices=24)
    add("cone", (0, 2, Z + _torre_central_h + 3.5), (1, 1, 1), m=mat("telhado", "#183A2B"), radius1=2.8, radius2=0,
        depth=7, vertices=24)
    pts["janela_trono"] = Vector((0, -2.1, Z + 9))
    JAN = mat("janela_castelo", "#FFC870", emit=7)
    for (x, z) in ((-3, 4), (0, 4), (3, 4), (-3, 8), (3, 8), (0, 11)):
        add("cube", (x, -2.05, Z + z), (0.45, 0.1, 0.9), m=JAN)
    for (x, y) in ((-5, -3.45), (5, -3.45)):
        for z in (6, 10, 14):
            add("cube", (x, y, Z + z), (0.25, 0.1, 0.5), m=JAN)
    _estandarte(-2.5, -2.2, Z + 9, 5); _estandarte(2.5, -2.2, Z + 9, 5)
    # estrada em curva subindo
    for k in range(40):
        a = math.radians(-100 + k * 7); r = 28 - k * 0.3
        add("cube", (r * math.cos(a), r * math.sin(a), max(0.1, k * 0.5 - 4)), (1.2, 0.9, 0.1),
            rot=(0, 0, math.degrees(a) + 90), m=mat("estrada", "#5A5048"))
    comum.floresta(80, 30, 55, (4, 8), noite=True, seed=4)
    comum.montanhas(10, r=(85, 105), h=(30, 50), noite=True, setor=(30, 160))
    comum.ceu_noite(lua=(40, 110, 60), luar=1.0)
    light("POINT", (0, -6, Z + 9), energy=1500, color=(1, 0.75, 0.4), size=2)  # brilho das janelas na fachada
    light("SUN", rot=(62, 0, -25), energy=0.45, color=(0.62, 0.72, 1.0), size=3)   # luar de preenchimento pela frente (tira a silhueta)
    light("AREA", (14, -26, 12), (70, 0, 28), energy=3500, color=(0.6, 0.7, 1.0), size=12)  # recorte frio na encosta/muralha
    pts["castelo"] = Vector((0, 2, Z + 10))
    return pts


def build_trono():
    random.seed(22)
    pts = {}
    L, C = 9.0, 30.0  # largura e comprimento do salão (eixo Y para o fundo)
    P, PE = mat("pedra", PEDRA, rough=0.9), mat("pedra_esc", PEDRA_ESC, rough=0.9)
    # piso em xadrez e tapete
    for i in range(-4, 5):
        for j in range(0, 15):
            add("cube", (i * 2 + 1, j * 2 - 2, -0.05), (1, 1, 0.05), m=P if (i + j) % 2 else PE)
    add("cube", (0, C / 2 - 3, 0.02), (1.4, C / 2, 0.02), m=mat("tapete_verde", VERDE, rough=1.0))
    add("cube", (0, C / 2 - 3, 0.025), (1.25, C / 2, 0.02), m=mat("tapete_friso", OURO, rough=0.6))
    add("cube", (0, C / 2 - 3, 0.03), (1.15, C / 2, 0.02), m=mat("tapete_verde", VERDE))
    # paredes, teto
    add("cube", (-L - 0.5, C / 2 - 3, 6), (0.5, C / 2 + 1, 6), m=P)
    add("cube", (L + 0.5, C / 2 - 3, 6), (0.5, C / 2 + 1, 6), m=P)
    add("cube", (0, C - 2.5, 6), (L + 1, 0.5, 6), m=P)
    add("cube", (0, C / 2 - 3, 12.3), (L + 1, C / 2 + 1, 0.3), m=PE)
    # colunas com anéis dourados + janelas góticas com luar entre elas
    OURO_M = mat("ouro_coluna", OURO, rough=0.4)
    LUAR = mat("vitral_luar", "#8FB4FF", emit=4)
    for j in range(6):
        y = j * 4.6
        for s in (-1, 1):
            add("cylinder", (s * (L - 1.6), y, 5.5), (0.7, 0.7, 5.5), m=P, vertices=20)
            for z in (0.4, 10.6):
                add("torus", (s * (L - 1.6), y, z), (1, 1, 1), m=OURO_M, major_radius=0.75, minor_radius=0.09)
            if j < 5:
                add("cube", (s * (L - 0.02), y + 2.3, 6), (0.05, 0.9, 2.6), m=LUAR)
                add("cone", (s * (L - 0.02), y + 2.3, 9.2), (0.05, 1, 1), m=LUAR, radius1=0.95, radius2=0, depth=1.4,
                    vertices=4)
                l = light("AREA", (s * (L - 0.5), y + 2.3, 7), (0, s * -70, 0), energy=250, color=(0.6, 0.72, 1.0), size=2)
            _estandarte(s * (L - 1.6), y - 0.85, 7.5, 3.5, rot_z=0)
    # estrado e trono de ferro
    ty = C - 6
    for k, (w, h) in enumerate([(4.2, 0.3), (3.4, 0.6), (2.6, 0.9)]):
        add("cube", (0, ty - 1.2 + k * 0.4, h / 2), (w, 2.2 - k * 0.4, h / 2), m=PE if k % 2 else P, bevel=0.03)
    FERRO = mat("ferro_trono", "#3A3F48", rough=0.5)
    add("cube", (0, ty, 1.5), (1.2, 0.8, 0.6), m=FERRO, bevel=0.08)                         # assento
    add("cube", (0, ty + 0.7, 4.0), (1.2, 0.2, 2.6), m=FERRO, bevel=0.08)                   # encosto alto
    add("cone", (0, ty + 0.7, 7.1), (1, 0.2, 1), m=FERRO, radius1=1.2, radius2=0, depth=1.2, vertices=4)
    for s in (-1, 1):
        add("cube", (s * 1.25, ty, 2.3), (0.18, 0.8, 0.25), m=FERRO, bevel=0.05)           # braços
        add("cone", (s * 1.2, ty + 0.7, 6.9), (1, 1, 1), m=FERRO, radius1=0.2, radius2=0, depth=1.2, vertices=8)
    add("cube", (0, ty - 0.05, 2.15), (1.0, 0.65, 0.12), m=mat("almofada", VERDE), bevel=0.06)
    add("cube", (0, ty + 0.48, 3.6), (0.9, 0.06, 1.8), m=mat("almofada", VERDE), bevel=0.05)
    _brasao((0, ty + 0.45, 5.6), (90, 0, 0), 1.3)
    pts["trono"] = Vector((0, ty, 1.5))
    # braseiros de fogo verde ao lado do trono e ao longo do salão
    for (x, y) in ((-3.2, ty - 1.5), (3.2, ty - 1.5), (-4.5, 6), (4.5, 6), (-4.5, 14), (4.5, 14)):
        add("cylinder", (x, y, 0.6), (0.12, 0.12, 0.6), m=FERRO, vertices=12)
        add("cone", (x, y, 1.35), (1, 1, 1), m=FERRO, radius1=0.25, radius2=0.5, depth=0.35, vertices=16)
        comum.fogo((x, y, 1.45), tam=0.8, cor="verde", luz=220)
    world("#0B1020", 0.25)
    light("AREA", (0, ty - 8, 9), (55, 0, 0), energy=900, color=(0.85, 0.9, 1.0), size=6)   # luz geral suave
    pts["entrada"] = Vector((0, -1, 0))
    return pts


def build(variante="exterior"):
    return build_exterior() if variante == "exterior" else build_trono()


def previa(variante):
    if variante == "exterior":
        return ([("1_geral", (-45, -75, 28), (0, 0, 30), 35, 85), ("2_baixo_estrada", (10, -32, 8), (0, 2, 40), 22, 33),
                 ("3_janela", (-7, -15, 33), (0, -2, 31), 35, 15)], [])
    ty = 24
    return ([("1_entrada", (0, -1, 2.0), (0, 24, 3.0), 24, 23), ("2_baixo_trono", (1.6, ty - 6, 0.6), (0, ty - 1, 2.6), 22, 5.5),
             ("3_alto_geral", (4.5, 1, 10.5), (0, 17, 1), 20, 18)],
            [("destino", (0, ty - 1.2, 0.9), 0), ("doombot", (-2.2, ty - 4.5, 0), 0), ("doombot", (2.2, ty - 4.5, 0), 0)])
