"""Foto de elenco: todos os personagens lado a lado (frente e 3/4) + closes dos rostos.
Uso: blender -b -P elenco_sheet.py -- <saida_dir> [pct] [nome1,nome2,...]"""
import bpy, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "chars")]
from lib import mat, add, setup_render, world, light, look_at
import humano, destino
from elenco import ELENCO

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; PCT = int(argv[1]) if len(argv) > 1 else 50
nomes = argv[2].split(",") if len(argv) > 2 else list(ELENCO)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

esp = 1.15
xs = [(i - (len(nomes) - 1) / 2) * esp for i in range(len(nomes))]
for x, n in zip(xs, nomes):
    humano.build(ELENCO[n], (x, 0, 0), name=n.upper()[:10])

add("plane", (0, 0, 0), (30, 30, 1), m=mat("studio", "#E9E2D6"))
world("#F2ECE2", 0.8)
light("AREA", (-4, -6, 5), (50, 0, -30), energy=900, color=(1, 0.96, 0.9), size=6)
light("AREA", (5, -4, 3), (60, 0, 50), energy=350, color=(0.9, 0.95, 1), size=5)
light("AREA", (0, 4, 4), (-50, 0, 0), energy=400, size=4)
setup_render("EEVEE", (1920, 720), PCT, exposure=-0.2, samples=32)

bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
largura = len(nomes) * esp
for nome, loc, tgt, lens in [("elenco_frente", (0, -largura * 1.55, 1.3), (0, 0, 0.95), 50),
                             ("elenco_3q", (largura * 0.6, -largura * 1.3, 1.9), (0, 0, 0.95), 50)]:
    cam.location = loc; look_at(cam, tgt); cam.data.lens = lens
    sc.render.filepath = os.path.join(OUT, nome + ".png"); bpy.ops.render.render(write_still=True)
# retratos: um close por personagem (para a folha de aprovação)
sc.render.resolution_x, sc.render.resolution_y = 720, 720
for x, n in zip(xs, nomes):
    hz = 1.78 * ELENCO[n].get("escala", 1.0)
    cam.location = (x + 0.35, -3.4, hz + 0.05); look_at(cam, (x, 0, hz - 0.05)); cam.data.lens = 85
    sc.render.filepath = os.path.join(OUT, f"retrato_{n}.png"); bpy.ops.render.render(write_still=True)
