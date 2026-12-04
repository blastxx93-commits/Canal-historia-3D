"""Praça da vila na Latvéria (EP01, cap. 5): casas alpinas em tons pastel com vigas escuras, chão de pedra,
estátua de bronze do Destino no centro, postes de ferro, Doombots patrulhando; castelo no morro ao fundo.
build("dia") | build("tarde") (luz dourada baixa).
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, light, world
import comum
import destino


def _casa(x, y, larg, alt, cor, rz):
    raiz_objs = []
    PAR, VIGA, TEL = mat("parede_" + cor, cor, rough=0.9), mat("viga", "#3A2A20"), mat("telha", "#7A3B2E", rough=0.8)
    a = math.radians(rz); fx, fy = math.cos(a), math.sin(a)
    add("cube", (x, y, alt / 2), (larg / 2, 2.2, alt / 2), rot=(0, 0, rz), m=PAR)
    add("cylinder", (x, y, alt + larg * 0.28), (larg * 0.62, 2.35, larg * 0.62), rot=(0, 90, rz), m=TEL, vertices=3)
    # vigas aparentes na fachada (lado -Y local)
    nx, ny = math.sin(a), -math.cos(a)
    for k in (-1, 0, 1):
        add("cube", (x + fx * k * larg * 0.33 + nx * 2.21, y + fy * k * larg * 0.33 + ny * 2.21, alt / 2), (0.06, 0.03, alt / 2),
            rot=(0, 0, rz), m=VIGA)
    add("cube", (x + nx * 2.21, y + ny * 2.21, alt * 0.55), (larg / 2, 0.03, 0.06), rot=(0, 0, rz), m=VIGA)
    JAN, POR = mat("janela_vila", "#3E5A78", rough=0.2), mat("porta_vila", "#5A3A24")
    for k in (-1, 1):
        add("cube", (x + fx * k * larg * 0.2 + nx * 2.23, y + fy * k * larg * 0.2 + ny * 2.23, alt * 0.75), (0.3, 0.02, 0.35),
            rot=(0, 0, rz), m=JAN)
    add("cube", (x + nx * 2.23, y + ny * 2.23, 0.9), (0.42, 0.02, 0.9), rot=(0, 0, rz), m=POR)


def build(variante="dia"):
    random.seed(71)
    pts = {}
    comum.chao("#5E7A4A", plano=25, ondas=2.0, nome="campo")
    PEDRA = [mat("calcamento1", "#8A8478", rough=0.95), mat("calcamento2", "#77716A", rough=0.95)]
    for i in range(-9, 10):
        for j in range(-9, 10):
            if i * i + j * j <= 90:
                add("cube", (i * 1.1, j * 1.1, 0.02), (0.52, 0.52, 0.04), rot=(0, 0, random.uniform(-4, 4)), m=PEDRA[(i + j) % 2])
    cores = ["#E9D8B4", "#D9E4D0", "#E8C8B8", "#CFDCE8", "#F0E2C0", "#E2D0E0"]
    for k in range(9):  # anel de casas em volta da praça (aberto para a câmera)
        a = math.radians(20 + k * 17.5)
        r = 14 + random.uniform(-0.5, 0.5)
        _casa(r * math.cos(a), r * math.sin(a), random.uniform(4.2, 5.6), random.uniform(4.5, 6.5), cores[k % 6],
              math.degrees(a) - 90)
    # estátua de bronze do Destino sobre pedestal (centro)
    add("cylinder", (0, 2, 0.6), (1.6, 1.6, 0.6), m=mat("pedestal", "#A39E92"), vertices=8)
    add("cylinder", (0, 2, 1.5), (1.1, 1.1, 0.3), m=mat("pedestal", "#A39E92"), vertices=8)
    est = destino.build((0, 2, 1.8), name="ESTATUA")
    est.scale = (1.6, 1.6, 1.6)
    BRONZE = mat("bronze", "#4E6A55", rough=0.45, metal=0.6)
    for o in est.children_recursive:
        if getattr(o, "data", None) is not None and hasattr(o.data, "materials"):
            o.data.materials.clear(); o.data.materials.append(BRONZE)
    pts["estatua"] = Vector((0, 2, 4.5))
    # postes de ferro
    for k in range(6):
        a = math.radians(15 + k * 30); r = 8
        x, y = r * math.cos(a), r * math.sin(a) - 2
        add("cylinder", (x, y, 1.6), (0.06, 0.06, 1.6), m=mat("ferro_poste", "#2A2E34"), vertices=8)
        add("cube", (x, y, 3.3), (0.14, 0.14, 0.2), m=mat("lampiao", "#FFD27A", emit=2 if variante == "tarde" else 0.3), bevel=0.03)
    # Doombots patrulhando
    for k, (x, y, rz) in enumerate(((-5, -3, 30), (5, -2, -40), (-7, 6, 80), (7.5, 5, -90))):
        b = destino.build((x, y, 0), name=f"BOTV{k}", variant="doombot"); b.rotation_euler.z = math.radians(rz)
    # castelo no morro ao fundo (silhueta simples)
    add("cone", (6, 70, -2), (1, 1, 1), m=mat("morro", "#4E6A48"), radius1=28, radius2=6, depth=26, vertices=12)
    P = mat("pedra_castelo_fundo", "#6A6E7A")
    for (x, h) in ((2, 12), (6, 18), (10, 13)):
        add("cylinder", (x, 70, 11 + h / 2), (1.6, 1.6, h / 2), m=P, vertices=12)
        add("cone", (x, 70, 11 + h + 2), (1, 1, 1), m=mat("telhado", "#183A2B"), radius1=2.1, radius2=0, depth=4, vertices=12)
    comum.montanhas(8, r=(110, 130), h=(40, 60), noite=False, setor=(50, 130))
    if variante == "tarde":
        world("#F0B88A", 0.8)
        light("SUN", rot=(78, 0, -60), energy=3.0, color=(1, 0.7, 0.45), size=2)
    else:
        comum.ceu_dia(nuvens=6)
    return pts


def previa(variante):
    return ([("1_praca_geral", (2, -20, 6), (0, 4, 3), 26, 22), ("2_estatua_baixo", (1.5, -3.2, 0.5), (0, 2, 4.2), 22, 5.5),
             ("3_doombot_primeiro_plano", (-6.8, -5.6, 1.6), (0, 3, 2.2), 30, 2.4)],
            [("soldado", (2.5, -1, 0), -20), ("valeria", (-2.8, -0.5, 0), 25)])
