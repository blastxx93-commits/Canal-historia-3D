"""Acampamento cigano na Latvéria (EP01, caps. 1 e 2). build(periodo) monta o cenário e devolve pontos úteis.

periodo="noite": céu azul-escuro, lua, estrelas, fogueira e lanternas acesas (cap. 1).
periodo="dia":   céu claro, sol, nuvens, fogo baixo (início do cap. 2).
Elementos próprios do canal: tendas em cúpula de lona, carroça-casa pintada, lanternas em postes, tapetes e bancos de tronco.
"""
import math, random
import bpy
from mathutils import Vector
from lib import mat, add, empty, open_shell, world, light


def _flicker(obj, path, index, strength, scale=4.0):
    """Tremulação contínua (modificador de ruído na curva) — fogo e lanternas vivos sem keyframe a keyframe."""
    obj.keyframe_insert(path, index=index, frame=1)
    fc = obj.animation_data.action.fcurves.find(path, index=max(index, 0))
    n = fc.modifiers.new("NOISE"); n.strength = strength; n.scale = scale; n.phase = random.uniform(0, 100)


def _tenda(loc, rot_z, cor, cor_porta, nome):
    raiz = empty(nome, loc)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=36, ring_count=18, location=loc)
    t = bpy.context.active_object; t.name = nome + "_lona"; t.scale = (1.5, 1.25, 1.15)
    open_shell(t, [((0, 0, -1), 0.02)], thick=0.04, m=mat("lona_" + cor, cor), m_in=mat("lona_in", "#3A2A20"),
               subsurf=1, parent=raiz)
    # costuras (arcos) e porta
    for a in (-50, 0, 50):
        add("torus", loc, (1.44, 1.12, 1.0), rot=(90, 0, a), m=mat("costura", "#5A4030"), major_radius=1.0,
            minor_radius=0.02, major_segments=48, parent=raiz)
    add("cube", (loc[0], loc[1] - 1.2, loc[2] + 0.45), (0.32, 0.12, 0.45), m=mat("porta_" + cor_porta, cor_porta),
        bevel=0.08, parent=raiz)
    for i in range(3):  # remendos coloridos
        a = random.uniform(-0.6, 0.6)
        add("cube", (loc[0] + 1.25 * math.sin(a) * 1.15, loc[1] - 1.05 * math.cos(a), loc[2] + random.uniform(0.4, 0.8)),
            (0.16, 0.03, 0.13), rot=(0, 0, math.degrees(-a)), m=mat("remendo%d" % i, ["#B8322C", "#2F6E70", "#D9A93A"][i]),
            parent=raiz)
    raiz.rotation_euler.z = math.radians(rot_z)
    return raiz


def _roda(loc, rot_z, m_aro, m_raio, parent):
    add("torus", loc, (1, 1, 1), rot=(90, 0, rot_z), m=m_aro, major_radius=0.42, minor_radius=0.045, parent=parent)
    for k in range(8):  # raios no plano da roda (roda gira em torno do eixo X)
        add("cylinder", loc, (0.018, 0.018, 0.41), rot=(k * 22.5, 0, 0), m=m_raio, vertices=8, parent=parent)
    add("cylinder", loc, (0.08, 0.08, 0.08), rot=(0, 90, 0), m=m_raio, vertices=16, parent=parent)


def _carroca(loc, rot_z, noite):
    raiz = empty("carroca", loc)
    x, y, z = loc
    VERM, VERDE, OURO = mat("carroca_corpo", "#8E2A2A"), mat("carroca_friso", "#2E6B4F"), mat("carroca_ouro", "#D9A93A", rough=0.5)
    add("cube", (x, y, z + 1.25), (0.75, 1.3, 0.62), m=VERM, bevel=0.05, parent=raiz)
    add("cylinder", (x, y, z + 1.85), (0.82, 1.38, 0.32), rot=(90, 0, 0), m=VERDE, vertices=32, parent=raiz)  # teto curvo
    for zz in (0.68, 1.82):
        add("cube", (x, y, z + zz), (0.78, 1.33, 0.04), m=OURO, parent=raiz)
    for yy in (-0.65, 0.65):  # janelas com moldura
        add("cube", (x - 0.76, y + yy, z + 1.3), (0.02, 0.22, 0.2),
            m=mat("janela_luz", "#FFC96B", emit=6 if noite else 0.3), parent=raiz)
        add("cube", (x - 0.77, y + yy, z + 1.3), (0.02, 0.27, 0.25), m=OURO, bevel=0.01, parent=raiz)
    for i in range(5):  # flores pintadas
        add("uv_sphere", (x - 0.77, y - 1.0 + i * 0.5, z + 0.85), (0.01, 0.06, 0.06), m=OURO, parent=raiz)
    add("cylinder", (x + 0.35, y + 0.6, z + 2.35), (0.06, 0.06, 0.25), m=mat("chamine", "#2A2A2A"), parent=raiz)
    for (yy, side) in ((-0.85, -1), (0.85, -1), (-0.85, 1), (0.85, 1)):
        _roda((x + side * 0.8, y + yy, z + 0.42), 90, OURO, mat("roda_raio", "#6B3B1F"), raiz)
    add("cube", (x, y - 1.75, z + 0.5), (0.05, 0.5, 0.05), rot=(0, 0, 0), m=mat("lanca", "#6B3B1F"), parent=raiz)
    raiz.rotation_euler.z = math.radians(rot_z)
    return raiz


def _pinheiro(loc, h, m_folha, m_tronco):
    add("cylinder", (loc[0], loc[1], h * 0.12), (0.12 * h / 4, 0.12 * h / 4, h * 0.12), m=m_tronco, vertices=8)
    for k in range(3):
        add("cone", (loc[0], loc[1], h * (0.3 + k * 0.22)), (1, 1, 1), m=m_folha, vertices=9,
            radius1=h * (0.32 - k * 0.07), radius2=0, depth=h * 0.42)


def build(periodo="noite", seed=7):
    random.seed(seed)
    noite = periodo == "noite"
    pts = {}
    # ---------------- chão (ondulado suave) e terra batida
    bpy.ops.mesh.primitive_plane_add(size=160, location=(0, 0, 0))
    chao = bpy.context.active_object; chao.name = "chao"
    m = chao.modifiers.new("sub", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 6
    tex = bpy.data.textures.new("ondas", "CLOUDS"); tex.noise_scale = 18
    d = chao.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = 1.2; d.mid_level = 0.75
    for mod in list(chao.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for v in chao.data.vertices:  # plano no centro (onde a ação acontece), ondulado só ao longe
        r = math.hypot(v.co.x, v.co.y); t = min(1.0, max(0.0, (r - 10) / 14)); t = t * t * (3 - 2 * t)
        v.co.z = (v.co.z + 0.35) * t - 0.02
    chao.data.materials.append(mat("grama_" + periodo, "#2C4636" if noite else "#6E8B4E"))
    bpy.ops.object.shade_smooth()
    add("cylinder", (0, 0, 0.02), (4.2, 4.2, 0.03), m=mat("terra", "#4A3626" if noite else "#8A6A48"), vertices=48)

    # ---------------- fogueira
    pts["fogueira"] = Vector((0, 0, 0))
    for k in range(9):
        a = k / 9 * math.tau
        add("ico_sphere", (0.7 * math.cos(a), 0.7 * math.sin(a), 0.1), (0.16, 0.14, 0.11), m=mat("pedra", "#4E4A47"),
            subdivisions=1)
    for a in (0, 60, 120):
        add("cylinder", (0, 0, 0.12), (0.07, 0.07, 0.5), rot=(80, 0, a), m=mat("lenha", "#4A2E1C"), vertices=10)
    FOGO = [mat("fogo1", "#FF6A12", rough=0.3, emit=7 if noite else 4), mat("fogo2", "#FFB437", rough=0.3, emit=9 if noite else 5)]
    for i, (dx, dy, h) in enumerate([(0, 0, 0.9), (0.12, 0.08, 0.6), (-0.1, 0.06, 0.65), (0.02, -0.12, 0.55)]):
        if not noite and i > 1:
            continue
        f = add("cone", (dx, dy, 0.25 + h / 2), (1, 1, 1), m=FOGO[i % 2], radius1=0.22 - i * 0.02, radius2=0, depth=h,
                vertices=10)
        _flicker(f, "scale", 2, 0.18, 3)
        _flicker(f, "rotation_euler", 2, 0.4, 5)
    fl = light("POINT", (0, 0, 0.9), energy=650 if noite else 120, color=(1, 0.55, 0.22), size=0.4)
    _flicker(fl.data, "energy", -1, 220 if noite else 30, 3)  # index -1 = propriedade simples

    # ---------------- tendas em cúpula, carroça-casa, bancos, tapetes
    tendas = [((-5.2, 3.0, 0), 25, "#8C6A4A", "#2A1C16"), ((4.6, 4.2, 0), -30, "#6B5A7A", "#2A1C16"),
              ((-1.0, 6.4, 0), 5, "#A0784A", "#3A2A20"), ((7.2, -1.5, 0), -70, "#7A6A4E", "#2A1C16")]
    for i, (loc, rz, cor, cp) in enumerate(tendas):
        _tenda(loc, rz, cor, cp, f"tenda{i}")
    pts["tendas"] = [Vector(t[0]) for t in tendas]
    _carroca((-7.5, -1.5, 0), 65, noite); pts["carroca"] = Vector((-7.5, -1.5, 0))
    for a in (200, 320):  # bancos de tronco ao redor do fogo
        r = 2.1; add("cylinder", (r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), 0.22),
                     (0.2, 0.2, 0.75), rot=(90, 0, a + 90), m=mat("tronco", "#5A3A24"), vertices=16, bevel=0.03)
    for (x, y, rz, cor) in ((-3.0, 1.6, 20, "#9C3B2C"), (2.8, 2.2, -15, "#2F6E70")):
        add("cube", (x, y, 0.03), (0.9, 0.6, 0.01), rot=(0, 0, rz), m=mat("tapete_" + cor, cor))
        add("cube", (x, y, 0.04), (0.7, 0.4, 0.01), rot=(0, 0, rz), m=mat("tapete_miolo", "#D9A93A"))
    for (x, y) in ((-3.8, -2.6), (-3.2, -3.0), (3.6, -3.4)):  # barris e caixotes
        add("cylinder", (x, y, 0.35), (0.28, 0.28, 0.35), m=mat("barril", "#6B4428"), vertices=20, bevel=0.04)
    add("cube", (4.2, -2.8, 0.25), (0.3, 0.3, 0.25), rot=(0, 0, 20), m=mat("caixote", "#8A6A48"), bevel=0.02)

    # ---------------- lanternas em postes
    LANT = mat("lanterna", "#FFD27A", rough=0.3, emit=9 if noite else 0.4)
    for (x, y) in ((-3.0, -4.5), (3.4, 6.0), (6.0, 1.8)):
        add("cylinder", (x, y, 1.2), (0.04, 0.04, 1.2), m=mat("poste", "#3A2A20"), vertices=8)
        add("cube", (x + 0.25, y, 2.25), (0.25, 0.02, 0.02), m=mat("poste", "#3A2A20"))
        add("cube", (x + 0.45, y, 2.0), (0.09, 0.09, 0.13), m=LANT, bevel=0.025)
        if noite:
            l = light("POINT", (x + 0.45, y, 2.0), energy=90, color=(1, 0.75, 0.4), size=0.15)
            _flicker(l.data, "energy", -1, 15, 6)

    # ---------------- pinheiros e montanhas
    FOLHA, TRONCO = mat("pinho", "#1F3B2C" if noite else "#2F5A3A"), mat("pinho_tronco", "#3A2A20")
    for _ in range(60):
        a = random.uniform(0, math.tau); r = random.uniform(13, 32)
        _pinheiro((r * math.cos(a), r * math.sin(a)), random.uniform(3.5, 7.0), FOLHA, TRONCO)
    ROCHA, NEVE = mat("montanha", "#3A4466" if noite else "#7C8CA8"), mat("neve", "#E8EEF5" if not noite else "#B8C4DA")
    for k in range(9):
        a = math.radians(40 + k * 14 + random.uniform(-4, 4)); r = random.uniform(60, 75); h = random.uniform(22, 38)
        x, y = r * math.cos(a), r * math.sin(a)
        add("cone", (x, y, h / 2 - 2), (1, 1, 1), m=ROCHA, vertices=7, radius1=h * 0.85, radius2=0, depth=h)
        add("cone", (x, y, h - 2 - h * 0.14), (1, 1, 1), m=NEVE, vertices=7, radius1=h * 0.25, radius2=0, depth=h * 0.3)

    # ---------------- céu
    if noite:
        world("#0F1630", 0.55)
        add("uv_sphere", (-30, 90, 45), (4, 4, 4), m=mat("lua", "#F4EFD8", emit=3))
        ESTR = mat("estrela", "#FFFFFF", emit=8)
        for _ in range(160):
            a = random.uniform(-0.2, math.pi + 0.2); e = random.uniform(0.15, 1.2); r = 120
            add("ico_sphere", (r * math.cos(a) * math.cos(e), r * math.sin(a) * math.cos(e), r * math.sin(e)),
                (random.uniform(0.08, 0.2),) * 3, m=ESTR, subdivisions=1)
        light("SUN", rot=(55, 0, 200), energy=0.9, color=(0.55, 0.65, 1.0), size=6)  # luar (preenche os rostos)
    else:
        world("#9CC3E6", 0.9)
        light("SUN", rot=(50, 0, 30), energy=3.0, color=(1, 0.95, 0.85), size=2)
        NUV = mat("nuvem", "#FFFFFF", rough=1.0)
        for k in range(7):
            a = math.radians(30 + k * 20); r = 70
            for j in range(3):
                add("uv_sphere", (r * math.cos(a) + j * 3, r * math.sin(a), 32 + random.uniform(-3, 3)),
                    (4 + j, 2.5, 2), m=NUV)
    return pts
