"""Folha de modelo de um personagem: frente, 3/4, perfil e close.
Uso: blender -b -P model_sheet.py -- <personagem> <saida_dir> [pct] [variante|lado_a_lado]"""
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "chars"))
import importlib
from lib import mat, add, setup_render, world, light, look_at

argv = sys.argv[sys.argv.index("--") + 1:]
CHAR, OUT = argv[0], argv[1]
PCT = int(argv[2]) if len(argv) > 2 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

VARIANT = argv[3] if len(argv) > 3 else None
mod = importlib.import_module(CHAR)
if VARIANT == "lado_a_lado":  # comparação: o verdadeiro e a cópia
    mod.build((-0.65, 0, 0), name="DST")
    mod.build((0.65, 0, 0), name="BOT", variant="doombot")
elif VARIANT:
    mod.build((0, 0, 0), variant=VARIANT)
else:
    mod.build((0, 0, 0))

# estúdio: chão infinito (curva) + luz de três pontos
add("plane", (0, 0, 0), (12, 12, 1), m=mat("studio", "#E9E2D6"))

world("#F2ECE2", 0.8)
light("AREA", (-2.5, -3.5, 3.5), (55, 0, -35), energy=300, color=(1, 0.96, 0.9), size=3)
light("AREA", (3, -2, 2.5), (60, 0, 50), energy=160, color=(0.9, 0.95, 1), size=3)
light("AREA", (0, 3, 3.5), (-50, 0, 0), energy=200, color=(1, 1, 1), size=2)
setup_render("EEVEE", (1280, 720), PCT, exposure=-0.2, samples=48)

views = {
    "1_frente": ((0, -6.2, 1.25), (0, 0, 1.1), 50),
    "2_tres_quartos": ((3.6, -5.0, 1.45), (0, 0, 1.1), 50),
    "3_perfil": ((6.2, 0, 1.25), (0, 0, 1.1), 50),
    "4_close": ((0.7, -3.6, 1.85), (0, 0, 1.78), 85) if not VARIANT == "lado_a_lado" else ((0, -5.2, 1.85), (0, 0, 1.78), 85),
}
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
for name, (loc, tgt, lens) in views.items():
    cam.location = loc; look_at(cam, tgt); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, name + ".png")
    bpy.ops.render.render(write_still=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, CHAR + ".blend"))
