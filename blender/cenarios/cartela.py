"""Cartela 3D do canal: data/título em letras de metal dourado, sobre fundo escuro com poeira no ar.
build("<chave>") usa TEXTOS[chave] = (linha grande, linha pequena, cor do brilho).  pts["texto"] = centro da linha grande.
Câmera de referência: pos (0, -9, 1.3), alvo (0, 0, 1.1), lente 35.
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, light, world

TEXTOS = {
    "inscreva": ("INSCREVA-SE", "E ATIVE O SININHO", "#B8222C"),
    "nova_york": ("NOVA YORK", "UNIVERSIDADE EMPIRE STATE", "#3D5A8A"),
    "1962": ("JULHO DE 1962", "QUARTETO FANTÁSTICO Nº 5", "#2E7D4F"),
    "1964": ("1964", "A ORIGEM COMPLETA", "#2E7D4F"),
    "imunidade": ("IMUNIDADE", "DIPLOMÁTICA", "#2E7D4F"),
    "1989": ("1989", "A ALMA DE CYNTHIA", "#B8222C"),
    "1960s": ("ANOS 60", "O PODER CÓSMICO", "#9FB8D8"),
    "2015": ("2015", "GUERRAS SECRETAS", "#6A4AB8"),
    "1981": ("1981", "O ENCONTRO DAS EDITORAS", "#B8322C"),
    "2016": ("2016–2018", "O NOVO HOMEM DE FERRO", "#B3262B"),
    "2025": ("2025", "UM MUNDO SOB DESTINO", "#2E7D4F"),
    "cinema": ("18 DE DEZEMBRO", "NOS CINEMAS", "#D9A93A"),
    "kirby": ("JACK KIRBY", "A RESPOSTA DO CRIADOR", "#D9A93A"),
}


def _texto(corpo, z, tamanho, m, extr=0.08):
    bpy.ops.object.text_add(location=(0, 0, z), rotation=(math.radians(90), 0, 0))
    t = bpy.context.active_object
    t.data.body = corpo; t.data.align_x = "CENTER"; t.data.align_y = "CENTER"
    t.data.size = tamanho; t.data.extrude = extr; t.data.bevel_depth = extr * 0.35; t.data.bevel_resolution = 2
    t.data.materials.append(m)
    return t


def build(variante="1962"):
    random.seed(7)
    grande, pequena, cor = TEXTOS.get(variante, (variante.upper(), "", "#2E7D4F"))
    world("#06080A", 0.15)
    OURO = mat("ouro_cartela", "#E2B43F", rough=0.3, metal=0.0)
    BR = mat("texto_claro", "#EDE6D6", rough=0.6)
    g = _texto(grande, 1.25, 1.0 if len(grande) <= 10 else 0.72, OURO, 0.12)
    if pequena:
        _texto(pequena, 0.25, 0.32, BR, 0.03)
    # faixa fina e painel de fundo com a cor do momento
    add("cube", (0, 0.02, 0.72), (3.4, 0.01, 0.012), m=mat("faixa_" + cor, cor, emit=6))
    add("plane", (0, 3, 1), (14, 1, 8), rot=(90, 0, 0), m=mat("fundo_" + cor, cor, rough=1.0, emit=0.08))
    P = mat("poeira", "#FFE2A8", emit=4)
    for _ in range(90):   # poeira dourada flutuando (anima devagar)
        o = add("ico_sphere", (random.uniform(-7, 7), random.uniform(-3, 2.5), random.uniform(-2.5, 4.5)),
                (random.uniform(0.006, 0.018),) * 3, m=P, subdivisions=1)
        o.keyframe_insert("location", frame=1)
        o.location.z += random.uniform(0.3, 0.9); o.location.x += random.uniform(-0.3, 0.3)
        o.keyframe_insert("location", frame=240)
    light("AREA", (-3, -5, 5), (50, 0, -30), energy=900, color=(1, 0.92, 0.8), size=4)
    light("AREA", (4, -3, -1), (100, 0, 40), energy=250, color=tuple(int(cor[i:i + 2], 16) / 255 for i in (1, 3, 5)), size=3)
    light("SPOT", (0, 2, 6), (-20, 0, 0), energy=1200, color=(1, 0.9, 0.7), size=1)
    return {"texto": Vector((0, 0, 1.25)), "centro": Vector((0, 0, 0.9))}


def previa(variante):
    return ([("1_frente", (0, -9, 1.3), (0, 0, 1.0), 35, 9), ("2_baixo", (2.5, -6, 0.2), (0, 0, 1.2), 28, 6.5),
             ("3_lado", (-5, -5, 2.5), (0, 0, 1.0), 40, 7)], [])
