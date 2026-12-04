"""Renderiza UM plano de uma lista de planos (JSON), sincronizado com a narração (tempos das palavras).

Uso: blender -b -P render_plano.py -- <planos.json> <id_do_plano> <palavras.json> <saida_dir> [pct] [samples] [--so-frames a-b]

Formato do plano (ver episodios/<ep>/planos_*.json):
  "id", "inicio": índice da palavra onde o plano começa (o primeiro começa em 0 s),
  "cenario": "modulo:variante", "personagens": [{"nome", "loc", "rz", "escala", "variante"}],
  "eventos": [{"tipo": "olhos"|"magia"|"fumaca"|"andar"|"braco"|"virar", "palavra" ou "t", ...}],
  "camera": [{"t" (0–1 do plano) ou "palavra" (+ "desloc" em frames), "pos", "alvo", "lente", "roll", "curva"}]
Posições aceitam expressões com os pontos do cenário: "pts['latveria']*1.6", "V(0, 2, 1)".
Curva de uma chave = como a câmera sai dela até a próxima: linear | expo_out | expo_in | back_out | seno | constante.
"""
import bpy, sys, os, json, math, importlib, random
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "chars"), os.path.join(HERE, "cenarios")]
from mathutils import Vector
from lib import mat, add, setup_render, look_at
import humano, destino
from elenco import ELENCO

argv = sys.argv[sys.argv.index("--") + 1:]
PLANOS, PID, PALAVRAS, OUT = argv[:4]
PCT = int(argv[4]) if len(argv) > 4 and argv[4].isdigit() else 100
SAMPLES = int(argv[5]) if len(argv) > 5 and argv[5].isdigit() else 32
FPS = 24
dados = json.load(open(PLANOS, encoding="utf-8"))
planos = dados["planos"]; words = json.load(open(PALAVRAS, encoding="utf-8"))
idx = [p["id"] for p in planos].index(PID); P = planos[idx]


def t_palavra(i):
    return words[min(i, len(words) - 1)]["s"]


ini = 0.0 if idx == 0 else max(0.0, t_palavra(P["inicio"]) - 0.08)       # corte 2 frames antes da palavra
fim = (t_palavra(planos[idx + 1]["inicio"]) - 0.08) if idx + 1 < len(planos) else dados.get("duracao", words[-1]["e"] + 0.8)
# frames exatos: arredonda os cortes na grade de 24 fps (nunca acumula erro entre planos)
f_ini, f_fim = round(ini * FPS), round(fim * FPS)
N = max(1, f_fim - f_ini)


def frame_de(ev):
    if "palavra" in ev:
        f = round(t_palavra(ev["palavra"]) * FPS) - f_ini + 1 + ev.get("desloc", 0)
    else:
        f = 1 + round(ev.get("t", 0) * (N - 1))
    return max(1, min(N, f))


bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mod_nome, _, variante = P["cenario"].partition(":")
pts = importlib.import_module(mod_nome).build(variante or None) if variante else importlib.import_module(mod_nome).build()
pts = pts or {}
NS = {"pts": pts, "V": lambda *c: Vector(c), "math": math}


def ev_pos(v):
    return Vector(eval(v, NS)) if isinstance(v, str) else Vector(v)


# ---------------------------------------------------------------- personagens
pers = {}
for i, c in enumerate(P.get("personagens", [])):
    nome = f"P{i}"
    if c["nome"] in ("destino", "doombot", "destino_ferro"):
        r = destino.build(tuple(ev_pos(c["loc"])), name=nome, variant=c["nome"])
    else:
        ficha = dict(ELENCO[c["nome"]]); ficha.update(c.get("ficha", {}))
        r = humano.build(ficha, tuple(ev_pos(c["loc"])), name=nome)
    r.rotation_euler.z = math.radians(c.get("rz", 0))
    if "escala" in c:
        r.scale = (c["escala"],) * 3
    pers[c.get("apelido", c["nome"])] = (nome, r, c)
bpy.context.view_layer.update()

# piscadas automáticas (a cada 2,5–4,5 s) em todos os humanos
random.seed(hash(PID) % 1000)
for chave, (nome, r, c) in pers.items():
    if c["nome"] in ("destino", "doombot", "destino_ferro"):
        continue
    f = random.randint(10, 40)
    while f < N - 4:
        for lado in ("L", "R"):
            for obj in (bpy.data.objects.get(f"{nome}_eye{lado}"), bpy.data.objects.get(f"{nome}_pup{lado}")):
                if obj:
                    for ff, z in ((f - 1, obj.scale.z), (f + 1, 0.08), (f + 3, obj.scale.z)):
                        obj.scale.z = z; obj.keyframe_insert("scale", index=2, frame=ff)
        f += random.randint(60, 108)

# ---------------------------------------------------------------- eventos
for ev in P.get("eventos", []):
    f = frame_de(ev); tipo = ev["tipo"]
    alvo = pers.get(ev.get("quem", ""), (None, None, None))
    nome, raiz = alvo[0], alvo[1]
    if tipo == "olhos":  # olhos do Destino acendem (emissão de a para b em n frames)
        m = bpy.data.materials.get(f"{nome}_eyeE")
        if m:
            s = m.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
            s.default_value = ev.get("de", 4); s.keyframe_insert("default_value", frame=max(1, f - 1))
            s.default_value = ev.get("para", 25); s.keyframe_insert("default_value", frame=min(N, f + ev.get("frames", 4)))
    elif tipo in ("braco", "magia"):  # levanta o braço (e acende uma esfera de magia na mão)
        lado = ev.get("lado", "R"); arm = bpy.data.objects.get(f"{nome}_arm{lado}")
        if arm:
            arm.keyframe_insert("rotation_euler", index=0, frame=max(1, f - 6))
            arm.rotation_euler.x = math.radians(ev.get("angulo", -75)); arm.keyframe_insert("rotation_euler", index=0, frame=f + 4)
            if tipo == "magia":
                sc.frame_set(1); bpy.context.view_layer.update()
                sinal = 1 if lado == "R" else -1   # mão relativa ao pivô do ombro (braço ainda abaixado no frame 1)
                mao = arm.matrix_world @ Vector((sinal * 0.07, -0.01, -0.46))
                cor = ev.get("cor", "#7CFF9A")
                o = add("uv_sphere", tuple(mao), (0.13, 0.13, 0.13), m=mat("magia_" + cor, cor, emit=30))
                o.parent = arm; o.matrix_parent_inverse = arm.matrix_world.inverted()
                o.scale = (0.01,) * 3; o.keyframe_insert("scale", frame=f)
                o.scale = (ev.get("tam", 1.0),) * 3; o.keyframe_insert("scale", frame=f + 8)
                l = bpy.data.lights.new("luz_magia", "POINT"); l.energy = 0; l.color = (0.5, 1, 0.6)
                lo = bpy.data.objects.new("luz_magia", l); sc.collection.objects.link(lo); lo.parent = o
                l.keyframe_insert("energy", frame=f); l.energy = 120; l.keyframe_insert("energy", frame=f + 8)
    elif tipo == "virar":  # gira a cabeça (graus) até o frame do evento
        h = bpy.data.objects.get(f"{nome}_head")
        if h:
            h.keyframe_insert("rotation_euler", index=2, frame=max(1, f - 8))
            h.rotation_euler.z = math.radians(ev.get("graus", 20)); h.keyframe_insert("rotation_euler", index=2, frame=f)
    elif tipo == "andar":  # move a raiz do personagem do lugar atual até "para" ao longo do plano
        raiz.keyframe_insert("location", frame=1)
        raiz.location = ev_pos(ev["para"]); raiz.keyframe_insert("location", frame=N)
        for fc in raiz.animation_data.action.fcurves:
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    elif tipo == "fumaca":  # fumaça/névoa colorida subindo de um ponto
        cor = ev.get("cor", "#B8322C"); base = ev_pos(ev["onde"]); M = mat("fumaca_" + cor, cor, rough=1.0, emit=ev.get("brilho", 2.5))
        random.seed(f)
        for k in range(ev.get("n", 26)):
            o = add("uv_sphere", tuple(base + Vector((random.uniform(-0.3, 0.3), random.uniform(-0.3, 0.3), 0))),
                    (random.uniform(0.04, 0.1),) * 3, m=M)
            o.scale = (0.01,) * 3; f0 = f + random.randint(0, 30); o.keyframe_insert("scale", frame=f0)
            o.scale = (random.uniform(0.6, 1.2),) * 3; o.location.z += random.uniform(1.0, 2.6)
            o.location.x += random.uniform(-0.6, 0.6); o.keyframe_insert("scale", frame=min(N, f0 + 40))
            o.keyframe_insert("location", frame=min(N, f0 + 40))
            o.location = tuple(base); o.keyframe_insert("location", frame=f0)

# ---------------------------------------------------------------- luz de rosto (opcional, cenas escuras)
if P.get("luz_rosto"):
    L = P["luz_rosto"]
    from lib import light
    lr = light("AREA", tuple(ev_pos(L["pos"])), energy=L.get("energia", 150), color=(1, 0.95, 0.9), size=L.get("tamanho", 2))
    look_at(lr, ev_pos(L["alvo"]))

# ---------------------------------------------------------------- câmera
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
cam.data.clip_start = 0.05; cam.data.clip_end = 2000
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = P.get("fstop", 2.8)
CURVA = {"linear": ("LINEAR", "AUTO"), "expo_out": ("EXPO", "EASE_OUT"), "expo_in": ("EXPO", "EASE_IN"),
         "back_out": ("BACK", "EASE_OUT"), "seno": ("SINE", "EASE_IN_OUT"), "constante": ("CONSTANT", "AUTO")}
curvas = {}
for k in P["camera"]:
    f = frame_de(k)
    pos, alvo = ev_pos(k["pos"]), ev_pos(k["alvo"])
    cam.location = pos; look_at(cam, alvo); cam.rotation_euler.rotate_axis("Z", math.radians(k.get("roll", 0)))
    cam.data.lens = k.get("lente", 35); cam.data.dof.focus_distance = k.get("foco", (alvo - pos).length)
    for path in ("location", "rotation_euler"):
        cam.keyframe_insert(path, frame=f)
    cam.data.keyframe_insert("lens", frame=f); cam.data.keyframe_insert("dof.focus_distance", frame=f)
    curvas[f] = CURVA[k.get("curva", "linear")]
for idb in (cam, cam.data):
    for fc in idb.animation_data.action.fcurves:
        for kp in fc.keyframe_points:
            kp.interpolation, kp.easing = curvas.get(int(round(kp.co.x)), ("LINEAR", "AUTO"))

# tremor de câmera (explosões, impactos): [{"palavra"|"t", "frames", "forca"}]
for tr in P.get("tremor", []):
    f = frame_de(tr); dur = tr.get("frames", 18); forca = tr.get("forca", 0.08)
    for fc in cam.animation_data.action.fcurves:
        if fc.data_path == "location":
            md = fc.modifiers.new("NOISE"); md.scale = 1.6; md.strength = forca; md.phase = random.uniform(0, 100)
            md.use_restricted_range = True; md.frame_start = f; md.frame_end = min(N, f + dur)
            md.blend_in = 1; md.blend_out = dur * 0.7

# ---------------------------------------------------------------- render
sc.frame_start, sc.frame_end = 1, N
sc.render.fps = FPS
setup_render("EEVEE", (1920, 1080), PCT, exposure=P.get("exposicao", 0.0), samples=SAMPLES)
BLUR = "--sem-blur" not in argv   # desfoque de movimento multiplica o tempo de render; o modo rápido desliga
for obj, k, v in ((sc.render, "use_motion_blur", BLUR), (sc.render, "motion_blur_shutter", 0.5),
                  (sc.eevee, "use_motion_blur", BLUR), (sc.eevee, "motion_blur_shutter", 0.5)):
    if hasattr(obj, k):
        setattr(obj, k, v)
os.makedirs(os.path.join(OUT, PID), exist_ok=True)
sc.render.filepath = os.path.join(OUT, PID, "fr_")
json.dump({"id": PID, "frame_inicial": f_ini, "frames": N}, open(os.path.join(OUT, PID, "info.json"), "w"))
if "--blend" in argv:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, PID, PID + ".blend"))
if "--still" in argv:  # só alguns quadros-chave para conferência rápida
    for f in ([max(1, (2 * N) // 3)] if "--um" in argv else sorted({1, N // 3, (2 * N) // 3, N})):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, PID, f"still_{f:04d}.png"); bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
