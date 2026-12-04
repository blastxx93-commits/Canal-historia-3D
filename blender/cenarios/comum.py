"""Peças comuns aos cenários: fogo que tremula, pinheiros, montanhas, céus, chão ondulado, neve caindo."""
import math, random
import bpy
from lib import mat, add, world, light


def flicker(idblock, path, index, strength, scale=4.0):
    """Tremulação contínua (modificador de ruído na curva): fogo, tochas e lanternas vivos."""
    idblock.keyframe_insert(path, index=index, frame=1)
    fc = idblock.animation_data.action.fcurves.find(path, index=max(index, 0))
    n = fc.modifiers.new("NOISE"); n.strength = strength; n.scale = scale; n.phase = random.uniform(0, 100)


def fogo(loc, tam=1.0, cor="laranja", luz=600, noite=True):
    cores = {"laranja": ("#FF6A12", "#FFB437", (1, 0.55, 0.22)), "verde": ("#2FD16A", "#B8FF7A", (0.4, 1, 0.5)),
             "vermelho": ("#E0301A", "#FF8A2A", (1, 0.3, 0.15))}[cor]
    M = [mat(f"fogo_{cor}1", cores[0], rough=0.3, emit=8), mat(f"fogo_{cor}2", cores[1], rough=0.3, emit=10)]
    x, y, z = loc
    for i, (dx, dy, h) in enumerate([(0, 0, 0.9), (0.12, 0.08, 0.6), (-0.1, 0.06, 0.65), (0.02, -0.12, 0.55)]):
        f = add("cone", (x + dx * tam, y + dy * tam, z + h * tam / 2), (1, 1, 1), m=M[i % 2],
                radius1=(0.22 - i * 0.02) * tam, radius2=0, depth=h * tam, vertices=10)
        flicker(f, "scale", 2, 0.18, 3); flicker(f, "rotation_euler", 2, 0.4, 5)
    l = light("POINT", (x, y, z + 0.8 * tam), energy=luz, color=cores[2], size=0.3 * tam)
    flicker(l.data, "energy", -1, luz * 0.25, 3)
    return l


def pinheiro(loc, h, m_folha, m_tronco, m_neve=None):
    x, y = loc[0], loc[1]; z0 = loc[2] if len(loc) > 2 else 0
    add("cylinder", (x, y, z0 + h * 0.12), (0.03 * h, 0.03 * h, h * 0.12), m=m_tronco, vertices=8)
    for k in range(3):
        add("cone", (x, y, z0 + h * (0.3 + k * 0.22)), (1, 1, 1), m=m_folha, vertices=9,
            radius1=h * (0.32 - k * 0.07), radius2=0, depth=h * 0.42)
        if m_neve:
            add("cone", (x, y, z0 + h * (0.42 + k * 0.22)), (1, 1, 1), m=m_neve, vertices=9,
                radius1=h * (0.2 - k * 0.05), radius2=0, depth=h * 0.2)


def floresta(n, r0, r1, alturas, noite=False, neve=False, seed=3, setor=(0, math.tau)):
    random.seed(seed)
    F = mat("pinho_n" if noite else "pinho_d", "#1F3B2C" if noite else "#2F5A3A")
    T = mat("pinho_tronco", "#3A2A20"); N = mat("neve_galho", "#E9EEF6") if neve else None
    for _ in range(n):
        a = random.uniform(*setor); r = random.uniform(r0, r1)
        pinheiro((r * math.cos(a), r * math.sin(a)), random.uniform(*alturas), F, T, N)


def montanhas(n=9, r=(60, 75), h=(22, 38), noite=False, setor=(40, 152), seed=5):
    random.seed(seed)
    R = mat("montanha_n" if noite else "montanha_d", "#3A4466" if noite else "#7C8CA8")
    N = mat("neve_pico_n" if noite else "neve_pico_d", "#B8C4DA" if noite else "#E8EEF5")
    passo = (setor[1] - setor[0]) / max(1, n - 1)
    for k in range(n):
        a = math.radians(setor[0] + k * passo + random.uniform(-4, 4)); rr = random.uniform(*r); hh = random.uniform(*h)
        x, y = rr * math.cos(a), rr * math.sin(a)
        add("cone", (x, y, hh / 2 - 2), (1, 1, 1), m=R, vertices=7, radius1=hh * 0.85, radius2=0, depth=hh)
        add("cone", (x, y, hh - 2 - hh * 0.14), (1, 1, 1), m=N, vertices=7, radius1=hh * 0.25, radius2=0, depth=hh * 0.3)


def ceu_noite(lua=(-30, 90, 45), estrelas=160, luar=0.9, seed=11):
    random.seed(seed)
    world("#0F1630", 0.55)
    if lua:
        add("uv_sphere", lua, (4, 4, 4), m=mat("lua", "#F4EFD8", emit=3))
    E = mat("estrela", "#FFFFFF", emit=8)
    for _ in range(estrelas):
        a = random.uniform(-0.2, math.pi + 0.2); e = random.uniform(0.15, 1.2); r = 120
        add("ico_sphere", (r * math.cos(a) * math.cos(e), r * math.sin(a) * math.cos(e), r * math.sin(e)),
            (random.uniform(0.08, 0.2),) * 3, m=E, subdivisions=1)
    light("SUN", rot=(55, 0, 200), energy=luar, color=(0.55, 0.65, 1.0), size=6)


def ceu_dia(nuvens=7, sol=3.0, cor="#9CC3E6", seed=13):
    random.seed(seed)
    world(cor, 0.9)
    light("SUN", rot=(50, 0, 30), energy=sol, color=(1, 0.95, 0.85), size=2)
    NUV = mat("nuvem", "#FFFFFF", rough=1.0)
    for k in range(nuvens):
        a = math.radians(30 + k * 20); r = 70
        for j in range(3):
            add("uv_sphere", (r * math.cos(a) + j * 3, r * math.sin(a), 32 + random.uniform(-3, 3)), (4 + j, 2.5, 2), m=NUV)


def chao(cor, tam=160, plano=10, ondas=1.2, nome="chao"):
    """Chão plano até `plano` m do centro e ondulado depois."""
    bpy.ops.mesh.primitive_plane_add(size=tam, location=(0, 0, 0))
    c = bpy.context.active_object; c.name = nome
    m = c.modifiers.new("sub", "SUBSURF"); m.subdivision_type = "SIMPLE"; m.levels = m.render_levels = 6
    tex = bpy.data.textures.new(nome + "_ondas", "CLOUDS"); tex.noise_scale = 18
    d = c.modifiers.new("disp", "DISPLACE"); d.texture = tex; d.strength = ondas; d.mid_level = 0.75
    for mod in list(c.modifiers):
        bpy.ops.object.modifier_apply(modifier=mod.name)
    for v in c.data.vertices:
        r = math.hypot(v.co.x, v.co.y); t = min(1.0, max(0.0, (r - plano) / 14)); t = t * t * (3 - 2 * t)
        v.co.z = (v.co.z + 0.35) * t - 0.02
    c.data.materials.append(mat(nome + "_mat", cor)); bpy.ops.object.shade_smooth()
    return c


def neve_caindo(n=400, area=(30, 30, 14), centro=(0, 0, 0), frames=240, vento=(2.0, 0.5), seed=17):
    """Flocos que caem e derivam com o vento (keyframes lineares; ciclo de `frames`)."""
    random.seed(seed)
    M = mat("floco", "#FFFFFF", emit=1.5)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.035)
    base = bpy.context.active_object; base.data.materials.append(M); base.hide_render = True; base.hide_viewport = True
    for i in range(n):
        o = base.copy(); o.hide_render = False; o.hide_viewport = False
        bpy.context.collection.objects.link(o)
        x0 = centro[0] + random.uniform(-area[0] / 2, area[0] / 2); y0 = centro[1] + random.uniform(-area[1] / 2, area[1] / 2)
        z0 = centro[2] + random.uniform(0, area[2]); queda = random.uniform(1.5, 2.8) * frames / 24
        o.location = (x0, y0, z0); o.keyframe_insert("location", frame=1)
        o.location = (x0 + vento[0] * frames / 24, y0 + vento[1] * frames / 24, z0 - queda)
        o.keyframe_insert("location", frame=frames)
        for fc in o.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
