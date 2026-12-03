"""Construtor de personagens humanos do canal (cartoon 3D cabeçudo).

build(ficha, loc, name) monta o personagem a partir de uma ficha (dict) e devolve o empty raiz.
Partes animáveis por nome: <name>_head (pivô do pescoço), <name>_armL/R (pivô do ombro),
<name>_eyeL/R, <name>_pupL/R, <name>_browL/R, <name>_mouth.

Ficha (todas as chaves opcionais):
  pele, olhos ("#cor" da pupila), cabelo ("curto"|"longo"|"espetado"|"careca"|"lados"|"penteado"|"coque"),
  cor_cabelo, grisalho (bool: têmporas brancas), barba (None|"cheia"|"cavanhaque"|"bigode"), cor_barba,
  roupa ("tunica"|"vestido"|"manto"|"casaco"|"jaleco"), cor_roupa, cor_roupa2 (detalhe), cor_calca, cor_bota,
  acessorios: lista com "lenco", "xale", "colete", "bolsa", "gola_pele", "corrente", "capacete", "colar_contas",
              "brincos", "medalhao", "gravata"
  cor_acessorio, expressao ("neutro"|"sorriso"|"bravo"|"triste"|"surpreso"|"serio"), escala (1 = adulto)
"""
import math
import bpy
from lib import mat, add, tube, empty, open_shell

BASE = dict(pele="#E8A877", olhos="#2A1C16", cabelo="curto", cor_cabelo="#3B2A22", grisalho=False, barba=None,
            cor_barba=None, roupa="tunica", cor_roupa="#7A5236", cor_roupa2="#C9A170", cor_calca="#4A3A30",
            cor_bota="#3A2A20", acessorios=[], cor_acessorio="#B8322C", expressao="neutro", escala=1.0)

BROW = {"neutro": (0, 0.0), "sorriso": (-6, 0.01), "bravo": (18, -0.02), "triste": (-16, 0.0),
        "surpreso": (0, 0.05), "serio": (8, -0.01)}  # (ângulo, deslocamento vertical)


def _mouth(kind, x, y, z, m, name, parent):
    if kind in ("sorriso",):
        return tube([(x - 0.1, y, z + 0.03), (x, y - 0.005, z - 0.03), (x + 0.1, y, z + 0.03)], 0.014, m=m,
                    name=name, parent=parent)
    if kind in ("triste", "bravo"):
        return tube([(x - 0.09, y, z - 0.025), (x, y - 0.005, z + 0.02), (x + 0.09, y, z - 0.025)], 0.014, m=m,
                    name=name, parent=parent)
    if kind == "surpreso":
        return add("uv_sphere", (x, y, z), (0.045, 0.02, 0.06), m=m, name=name, parent=parent)
    return add("cube", (x, y, z), (0.08, 0.015, 0.014), m=m, bevel=0.01, name=name, parent=parent)


def build(ficha=None, loc=(0, 0, 0), name="HUM"):
    F = dict(BASE, **(ficha or {}))
    acc = set(F["acessorios"])
    M = {
        "pele": mat(f"{name}_pele", F["pele"]), "roupa": mat(f"{name}_roupa", F["cor_roupa"]),
        "roupa2": mat(f"{name}_roupa2", F["cor_roupa2"]), "calca": mat(f"{name}_calca", F["cor_calca"]),
        "bota": mat(f"{name}_bota", F["cor_bota"]), "cabelo": mat(f"{name}_cabelo", F["cor_cabelo"]),
        "barba": mat(f"{name}_barba", F["cor_barba"] or F["cor_cabelo"]), "acc": mat(f"{name}_acc", F["cor_acessorio"]),
        "branco": mat("olho_branco", "#FBF7EE", rough=0.35), "escuro": mat("traco_escuro", "#2A1C16"),
        "pupila": mat(f"{name}_pupila", F["olhos"], rough=0.3), "ouro": mat("ouro_comum", "#D9A93A", rough=0.5),
        "cinza": mat("grisalho", "#B9B4AA"), "metal": mat("metal_comum", "#8D939B", rough=0.5),
        "interno": mat(f"{name}_interno", "#1A1512"),
    }
    root = empty(name)

    # ---------------- pernas e botas
    for s in (-1, 1):
        add("cylinder", (s * 0.11, 0, 0.3), (0.07, 0.07, 0.17), m=M["calca"], vertices=16, parent=root)
        add("cube", (s * 0.11, -0.04, 0.07), (0.09, 0.14, 0.07), m=M["bota"], bevel=0.035, parent=root)
    # ---------------- roupa
    r = F["roupa"]
    longo = r in ("vestido", "manto", "jaleco")
    add("cone", (0, 0, 0.55 if longo else 0.64), (1, 0.82, 1), m=M["roupa"], vertices=32,
        radius1=0.36 if longo else 0.3, radius2=0.26, depth=0.62 if longo else 0.3, bevel=0.03, parent=root)
    add("cylinder", (0, 0, 1.02), (0.26, 0.21, 0.24), m=M["roupa"], vertices=32, bevel=0.06, parent=root)
    if r in ("tunica", "casaco", "vestido"):
        add("cylinder", (0, 0, 0.8), (0.265, 0.215, 0.03), m=M["roupa2"], vertices=32, bevel=0.01, parent=root)  # faixa
    if r == "casaco":
        for s in (-1, 1):
            add("cube", (s * 0.08, -0.205, 1.02), (0.05, 0.02, 0.22), m=M["roupa2"], bevel=0.01, parent=root)  # lapela
        for z in (1.12, 1.0, 0.88):
            add("uv_sphere", (0, -0.215, z), (0.018, 0.01, 0.018), m=M["ouro"], parent=root)
    if r == "jaleco":
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.4, radius2=0.29, depth=1.0, location=(0, 0.01, 0.72))
        c = bpy.context.active_object; c.name = f"{name}_jaleco"; c.scale = (1, 0.82, 1)
        open_shell(c, [((0, -1, 0), 0.75), ((0, 0, 1), 0.9), ((0, 0, -1), 0.9)], thick=0.02,
                   m=M["roupa2"], m_in=M["roupa2"], subsurf=2, parent=root)
    if r == "manto":
        add("cube", (0.0, -0.205, 1.0), (0.24, 0.02, 0.05), rot=(0, 30, 0), m=M["roupa2"], bevel=0.01, parent=root)  # faixa diagonal

    # ---------------- acessórios do corpo
    if "colete" in acc:
        for s in (-1, 1):
            add("cube", (s * 0.15, -0.19, 1.02), (0.1, 0.03, 0.22), m=M["acc"], bevel=0.03, parent=root)
    if "xale" in acc:
        add("cone", (0, 0, 1.18), (1, 0.84, 1), m=M["acc"], vertices=32, radius1=0.38, radius2=0.25, depth=0.2,
            bevel=0.04, parent=root)
    if "gola_pele" in acc:
        add("torus", (0, 0, 1.26), (1, 0.85, 1), m=mat(f"{name}_pele_gola", "#F1ECE2"), major_radius=0.27,
            minor_radius=0.07, parent=root)
    if "corrente" in acc:
        tube([(-0.17, -0.2, 1.2), (0, -0.25, 1.02), (0.17, -0.2, 1.2)], 0.012, m=M["ouro"], parent=root)
        add("cylinder", (0, -0.25, 1.0), (0.045, 0.045, 0.012), rot=(90, 0, 0), m=M["ouro"], vertices=20, parent=root)
    if "medalhao" in acc:
        add("cylinder", (0, -0.23, 1.06), (0.04, 0.04, 0.012), rot=(90, 0, 0), m=M["ouro"], vertices=20, parent=root)
    if "colar_contas" in acc:
        for i in range(11):
            a = math.radians(200 + i * 14)
            add("uv_sphere", (0.2 * math.cos(a), -0.2 + 0.0 * i, 1.22 + 0.17 * math.sin(a)), (0.022,) * 3,
                m=mat("contas", "#6B3B1F"), parent=root)
    if "bolsa" in acc:
        tube([(-0.2, -0.19, 1.2), (0.05, -0.23, 0.95), (0.26, -0.05, 0.72)], 0.012, m=M["acc"], parent=root)
        add("cube", (0.28, -0.02, 0.68), (0.07, 0.05, 0.08), m=M["acc"], bevel=0.025, parent=root)
    if "gravata" in acc:
        add("cube", (0, -0.215, 1.08), (0.03, 0.01, 0.12), m=M["acc"], bevel=0.008, parent=root)

    # ---------------- braços (pivô no ombro)
    for s, side in ((-1, "L"), (1, "R")):
        arm = empty(f"{name}_arm{side}", (s * 0.31, 0, 1.18), parent=root)
        add("cylinder", (s * 0.35, 0, 1.0), (0.07, 0.07, 0.22), rot=(0, -s * 8, 0), m=M["roupa"], vertices=16,
            bevel=0.03, parent=arm)
        add("uv_sphere", (s * 0.38, -0.01, 0.74), (0.075, 0.07, 0.08), m=M["pele"], parent=arm)

    # ---------------- cabeça
    head = empty(f"{name}_head", (0, 0, 1.3), parent=root)
    hz, fy = 1.78, -0.34
    add("cube", (0, 0, hz), (0.4, 0.34, 0.42), m=M["pele"], bevel=0.22, subsurf=2, parent=head)
    add("uv_sphere", (0, fy - 0.02, hz - 0.06), (0.05, 0.04, 0.045), m=M["pele"], parent=head)                 # nariz
    for s in (-1, 1):
        add("uv_sphere", (s * 0.4, 0, hz - 0.02), (0.05, 0.035, 0.075), m=M["pele"], parent=head)             # orelhas
    ang, dz = BROW[F["expressao"]]
    for s, side in ((-1, "L"), (1, "R")):
        add("uv_sphere", (s * 0.15, fy + 0.025, hz + 0.05), (0.11, 0.05, 0.12), m=M["branco"], name=f"{name}_eye{side}",
            parent=head)
        add("uv_sphere", (s * 0.13, fy - 0.018, hz + 0.04), (0.045, 0.02, 0.05), m=M["pupila"], name=f"{name}_pup{side}",
            parent=head)
        add("cube", (s * 0.16, fy - 0.0, hz + 0.2 + dz), (0.11, 0.02, 0.022), rot=(0, -s * ang, 0), m=M["barba"]
            if F["cabelo"] == "careca" else M["cabelo"], bevel=0.01, name=f"{name}_brow{side}", parent=head)
    _mouth(F["expressao"], 0, fy - 0.0, hz - 0.2, M["escuro"], f"{name}_mouth", head)

    # ---------------- cabelo
    c = F["cabelo"]
    if c in ("curto", "espetado", "penteado", "longo", "coque"):
        add("cube", (0, 0.03, hz + 0.3), (0.43, 0.38, 0.16), m=M["cabelo"], bevel=0.12, subsurf=2, parent=head)   # topo
        add("cube", (0, 0.14, hz + 0.05), (0.43, 0.26, 0.36), m=M["cabelo"], bevel=0.14, subsurf=2, parent=head)  # nuca
    if c == "espetado":
        for i, (x, ry) in enumerate([(-0.25, -25), (-0.08, -8), (0.1, 10), (0.27, 28)]):
            add("cone", (x, -0.05, hz + 0.46), (1, 1, 1), rot=(-20, ry, 0), m=M["cabelo"], radius1=0.12, depth=0.28,
                vertices=8, parent=head)
    if c == "penteado":
        add("cube", (0.12, -0.18, hz + 0.38), (0.3, 0.2, 0.06), rot=(0, -8, 0), m=M["cabelo"], bevel=0.05, parent=head)
    if c == "longo":
        add("cube", (0, 0.2, hz - 0.3), (0.46, 0.22, 0.5), m=M["cabelo"], bevel=0.15, subsurf=2, parent=head)
        for s in (-1, 1):
            add("cube", (s * 0.42, -0.02, hz - 0.15), (0.05, 0.16, 0.42), m=M["cabelo"], bevel=0.05, parent=head)
    if c == "coque":
        add("uv_sphere", (0, 0.2, hz + 0.48), (0.16, 0.16, 0.14), m=M["cabelo"], parent=head)
    if c == "lados":
        for s in (-1, 1):
            add("cube", (s * 0.4, 0.1, hz + 0.02), (0.06, 0.24, 0.2), m=M["cabelo"], bevel=0.05, parent=head)
        add("cube", (0, 0.32, hz + 0.02), (0.38, 0.06, 0.2), m=M["cabelo"], bevel=0.05, parent=head)
    if F["grisalho"]:
        for s in (-1, 1):
            add("cube", (s * 0.425, -0.04, hz + 0.08), (0.022, 0.09, 0.07), m=M["cinza"], bevel=0.015, parent=head)

    # ---------------- barba
    b = F["barba"]
    if b == "cheia":
        add("cube", (0, -0.12, hz - 0.3), (0.38, 0.26, 0.2), m=M["barba"], bevel=0.12, subsurf=2, parent=head)
        add("cube", (0, fy - 0.01, hz - 0.13), (0.12, 0.03, 0.03), m=M["barba"], bevel=0.02, parent=head)  # bigode
    elif b == "cavanhaque":
        add("cube", (0, fy + 0.02, hz - 0.34), (0.07, 0.05, 0.09), m=M["barba"], bevel=0.03, parent=head)
        add("cube", (0, fy - 0.01, hz - 0.13), (0.13, 0.025, 0.022), m=M["barba"], bevel=0.015, parent=head)
    elif b == "bigode":
        add("cube", (0, fy - 0.01, hz - 0.13), (0.14, 0.03, 0.03), m=M["barba"], bevel=0.02, parent=head)

    # ---------------- acessórios da cabeça
    if "lenco" in acc:
        add("cube", (0, 0.04, hz + 0.33), (0.45, 0.4, 0.15), m=M["acc"], bevel=0.12, subsurf=2, parent=head)
        add("cube", (0, 0.36, hz + 0.1), (0.2, 0.06, 0.26), rot=(18, 0, 0), m=M["acc"], bevel=0.05, parent=head)
        for x in (-0.3, -0.1, 0.1, 0.3):
            add("cylinder", (x, -0.34, hz + 0.21), (0.03, 0.03, 0.006), rot=(90, 0, 0), m=M["ouro"], vertices=12,
                parent=head)
    if "capacete" in acc:
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=(0, 0.02, hz + 0.12))
        h = bpy.context.active_object; h.name = f"{name}_capacete"; h.scale = (0.47, 0.42, 0.42)
        open_shell(h, [((0, 0, -1), 0.05)], thick=0.03, m=M["metal"], m_in=M["metal"], subsurf=1, parent=head)
        add("cube", (0, fy - 0.07, hz + 0.08), (0.025, 0.02, 0.14), m=M["metal"], bevel=0.01, parent=head)  # protetor
        add("torus", (0, 0.02, hz + 0.12), (1, 0.9, 1), m=M["acc"], major_radius=0.46, minor_radius=0.025, parent=head)
    if "brincos" in acc:
        for s in (-1, 1):
            add("torus", (s * 0.43, -0.02, hz - 0.13), (1, 1, 1), rot=(0, 90, 0), m=M["ouro"], major_radius=0.035,
                minor_radius=0.008, parent=head)

    root.scale = (F["escala"],) * 3
    root.location = loc
    return root
