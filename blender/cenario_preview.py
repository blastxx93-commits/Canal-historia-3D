"""Prévia de um cenário com alguns personagens, em 3 ângulos (geral alto, médio na altura dos olhos, baixo).
Uso: blender -b -P cenario_preview.py -- <cenario> <periodo> <saida_dir> [pct]"""
import bpy, sys, os, importlib, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "chars"), os.path.join(HERE, "cenarios")]
from lib import setup_render, look_at
import humano
from elenco import ELENCO

argv = sys.argv[sys.argv.index("--") + 1:]
CEN, PER, OUT = argv[0], argv[1], argv[2]; PCT = int(argv[3]) if len(argv) > 3 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
mod = importlib.import_module(CEN)
pts = mod.build(PER)
import destino
if hasattr(mod, "previa"):
    CAMS, PERS = mod.previa(PER)
else:  # acampamento (padrão antigo)
    CAMS = [("1_geral_alto", (9, -17, 4.5), (0, 5, 2.5), 24, 19), ("2_medio_olhos", (0.4, -6.5, 1.6), (0, 0, 1.0), 40, 6.3),
            ("3_baixo_fogo", (0.3, 2.6, 0.45), (0, -1.5, 1.3), 24, 3.6)]
    PERS = [("werner", (-1.6, -1.2, 0.05), -55), ("cynthia", (1.5, -1.3, 0.05), 50), ("victor_crianca", (-0.6, -1.9, 0.05), -15)]
for i, (nome, loc, rz) in enumerate(PERS):
    if nome in ("destino", "doombot"):
        r = destino.build(loc, name=f"{nome[:3].upper()}{i}", variant=nome)
    else:
        r = humano.build(ELENCO[nome], loc, name=nome.upper()[:10] + str(i))
    r.rotation_euler.z = math.radians(rz)

setup_render("EEVEE", (1920, 1080), PCT, exposure=0.0, samples=32)
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 4
for nome, loc, tgt, lens, foco in CAMS:
    cam.location = loc; look_at(cam, tgt); cam.data.lens = lens; cam.data.dof.focus_distance = foco
    sc.render.filepath = os.path.join(OUT, f"{CEN}_{PER}_{nome}.png"); bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, f"{CEN}_{PER}.blend"))
