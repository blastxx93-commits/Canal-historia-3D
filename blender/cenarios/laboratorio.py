"""Laboratório escondido na universidade (EP01, cap. 3): sala de tijolos, lousa com contas, bancadas, prateleiras
e a MÁQUINA de Victor no centro (anel-portal com bobinas, cabos e painel).
build("normal") — máquina desligada, luz de lâmpadas.  build("ligada") — núcleo brilhando, luz fria pulsando.
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, tube, light, world
import comum


def build(variante="normal"):
    random.seed(31)
    ligada = variante == "ligada"
    pts = {}
    TIJOLO, MADEIRA = mat("tijolo", "#7A3B2E", rough=0.95), mat("piso_madeira", "#5A3E2A", rough=0.8)
    add("cube", (0, 0, -0.05), (8, 7, 0.05), m=MADEIRA)
    for (x, y, sx, sy) in ((0, 7, 8, 0.2), (-8, 0, 0.2, 7), (8, 0, 0.2, 7)):
        add("cube", (x, y, 3), (sx, sy, 3), m=TIJOLO)
    for k in range(18):  # fiadas de tijolo (linhas de argamassa)
        add("cube", (0, 6.79, 0.35 + k * 0.33), (8, 0.01, 0.015), m=mat("argamassa", "#B8A88E"))
    add("cube", (0, 0, 6.05), (8, 7, 0.05), m=mat("teto", "#2A2420"))
    # lousa com contas
    add("cube", (-3.2, 6.75, 2.6), (2.6, 0.05, 1.2), m=mat("lousa", "#2C5240", rough=0.9))
    add("cube", (-3.2, 6.72, 2.6), (2.7, 0.05, 1.3), m=mat("moldura", "#5A3E2A"))
    GIZ = mat("giz", "#E8E8E0", emit=0.4)
    for _ in range(26):
        x = random.uniform(-5.5, -0.9); z = random.uniform(1.6, 3.6)
        add("cube", (x, 6.69, z), (random.uniform(0.05, 0.35), 0.005, 0.012), rot=(0, random.uniform(-25, 25), 0), m=GIZ)
    for _ in range(6):
        add("torus", (random.uniform(-5.3, -1.1), 6.69, random.uniform(1.8, 3.4)), (1, 1, 1), rot=(90, 0, 0), m=GIZ,
            major_radius=random.uniform(0.08, 0.2), minor_radius=0.01)
    # bancadas com vidraria brilhante
    for (x, y, rz) in ((5.2, 3.5, 90), (5.2, -2.0, 90), (-5.6, -2.5, 90)):
        add("cube", (x, y, 0.9), (1.8, 0.6, 0.05), rot=(0, 0, rz), m=mat("bancada", "#3A2A20"), bevel=0.02)
        add("cube", (x, y, 0.45), (1.7, 0.5, 0.45), rot=(0, 0, rz), m=mat("armario", "#4A3628"), bevel=0.02)
        for k in range(4):
            yy = y - 1.2 + k * 0.8
            cor = random.choice(["#4FE08A", "#5FB8FF", "#E05FD0", "#FFC24F"])
            add("cylinder", (x, yy, 1.1), (0.09, 0.09, 0.15), m=mat("vidro_" + cor, cor, rough=0.1, emit=2.5), vertices=12)
            add("cylinder", (x, yy, 1.33), (0.03, 0.03, 0.08), m=mat("vidro_gargalo", "#CFE8F0", rough=0.1), vertices=8)
    # prateleira com livros
    for k in range(3):
        add("cube", (-7.7, 3.5, 1.2 + k * 0.9), (0.2, 2.2, 0.04), m=mat("prateleira", "#4A3628"))
        for j in range(14):
            h = random.uniform(0.45, 0.7)
            add("cube", (-7.65, 1.5 + j * 0.3, 1.24 + k * 0.9 + h / 2), (0.15, 0.12, h / 2),
                m=mat("livro" + str(j % 4), ["#7A1E2B", "#1F4E7A", "#2E6B4F", "#8A6A2A"][j % 4]))
    # A MÁQUINA: anel-portal sobre base, bobinas, cabos, painel
    MET, COBRE = mat("metal_maquina", "#5C6670", rough=0.4), mat("cobre", "#B86A3A", rough=0.35)
    add("cylinder", (0, 1.5, 0.15), (1.8, 1.8, 0.15), m=MET, vertices=48)
    add("torus", (0, 1.5, 2.3), (1, 1, 1), rot=(90, 0, 0), m=MET, major_radius=1.8, minor_radius=0.22, major_segments=64)
    for k in range(16):
        a = k / 16 * math.tau
        add("torus", (1.8 * math.cos(a), 1.5, 2.3 + 1.8 * math.sin(a)), (1, 1, 1), rot=(0, math.degrees(-a), 0),
            m=COBRE, major_radius=0.26, minor_radius=0.05)
    for s in (-1, 1):
        add("cube", (s * 1.85, 1.5, 0.9), (0.18, 0.3, 0.75), m=MET, bevel=0.03)
    NUCLEO = mat("nucleo", "#7FD7FF", rough=0.2, emit=12 if ligada else 0.6)
    add("cylinder", (0, 1.5, 2.3), (1.55, 1.55, 0.02), rot=(90, 0, 0), m=NUCLEO, vertices=48)
    for s in (-1, 1):  # bobinas de Tesla
        add("cylinder", (s * 3.4, 3.0, 1.0), (0.25, 0.25, 1.0), m=COBRE, vertices=16)
        add("uv_sphere", (s * 3.4, 3.0, 2.3), (0.45, 0.45, 0.45), m=MET)
        tube([(s * 3.4, 3.0, 0.05), (s * 2.2, 2.6, 0.05), (s * 1.9, 1.5, 0.3)], 0.06, m=mat("cabo", "#1A1A1A"))
    tube([(0, -0.2, 0.05), (-1.5, -2.5, 0.05), (-2.6, -3.6, 0.05)], 0.07, m=mat("cabo", "#1A1A1A"))
    add("cube", (-2.8, -3.8, 0.6), (0.7, 0.35, 0.6), rot=(0, 0, 30), m=MET, bevel=0.03)                    # painel
    add("cube", (-2.8, -3.8, 1.22), (0.65, 0.3, 0.03), rot=(-20, 0, 30), m=mat("painel_tampo", "#2A2E34"))
    for k in range(6):
        cor = ["#FF3B30", "#4FE08A", "#FFC24F"][k % 3]
        add("cylinder", (-3.2 + k * 0.14, -3.75 + k * 0.08, 1.27), (0.04, 0.04, 0.02), rot=(-20, 0, 30),
            m=mat("botao_" + cor, cor, emit=4), vertices=12)
    add("cube", (-2.55, -3.45, 1.4), (0.06, 0.06, 0.18), rot=(-20, 0, 30), m=mat("alavanca", "#B83A2E"))
    light("SPOT", (-3.2, 3.6, 4.6), (-50, 0, 0), energy=600, color=(1, 0.9, 0.75), size=0.3).data.spot_size = math.radians(60)
    pts.update(maquina=Vector((0, 1.5, 2.3)), painel=Vector((-2.8, -3.8, 1.2)), lousa=Vector((-3.2, 6.7, 2.6)))
    # luz: lâmpadas industriais quentes + brilho frio da máquina
    for (x, y) in ((-3, -1), (3, -1), (0, 4)):
        add("cylinder", (x, y, 5.4), (0.01, 0.01, 0.6), m=mat("fio", "#111111"))
        add("cone", (x, y, 4.7), (1, 1, 1), m=mat("cupula", "#2E3A30", rough=0.5), radius1=0.45, radius2=0.12, depth=0.35)
        add("uv_sphere", (x, y, 4.55), (0.1, 0.1, 0.1), m=mat("lampada", "#FFE2A8", emit=10))
        light("SPOT", (x, y, 4.5), (0, 0, 0), energy=1400, color=(1, 0.82, 0.55), size=0.2).data.spot_size = math.radians(80)
    l = light("POINT", (0, 0.6, 2.3), energy=1500 if ligada else 80, color=(0.5, 0.85, 1.0), size=1.0)
    if ligada:
        comum.flicker(l.data, "energy", -1, 600, 2)
    light("AREA", (2, -5, 4), (60, 0, 20), energy=350, color=(1, 0.9, 0.8), size=4)  # preenchimento suave
    world("#15110E", 0.45)
    return pts


def previa(variante):
    return ([("1_geral", (5.5, -6.3, 3.2), (-0.5, 2, 1.6), 20, 8), ("2_maquina_baixo", (0.6, -2.2, 0.5), (0, 1.5, 2.4), 22, 3.8),
             ("3_lousa", (-1.2, 3.2, 2.0), (-3.4, 6.7, 2.4), 24, 4.0)],
            [("victor_jovem", (-2.3, -3.0, 0), -60), ("reed_jovem", (-4.0, 3.8, 0), -150)])
