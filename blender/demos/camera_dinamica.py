"""Demo de direção dinâmica: close extremo nos olhos → grua subindo e recuando (revela o anel de Doombots na câmara redonda)
→ pausa → crash zoom de volta ao rosto com motion blur e giro (dutch).
Uso: blender -b -P camera_dinamica.py -- <saida_dir> [pct]"""
import bpy, sys, os, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.join(HERE, ".."), os.path.join(HERE, "..", "chars")]
from mathutils import Vector
from lib import mat, add, setup_render, world, light, look_at
import destino

argv = sys.argv[sys.argv.index("--") + 1:]
OUT = argv[0]; PCT = int(argv[1]) if len(argv) > 1 else 50
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ------------------------------------------------ personagem numa coleção (para instanciar o exército)
destino.build((0, 0, 0), name="DST")                       # o verdadeiro, no centro
col = bpy.data.collections.new("BOT_col"); sc.collection.children.link(col)
lc = bpy.context.view_layer.layer_collection.children["BOT_col"]
bpy.context.view_layer.active_layer_collection = lc
destino.build((0, 0, 0), name="BOT", variant="doombot")   # molde dos Doombots (só instanciado)
bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
lc.exclude = True
for i in range(16):  # anel de Doombots virados para o centro (vão aberto na frente, para a câmera)
    th = math.radians(-90 + 22.5 * i)
    if i in (0,):
        continue
    e = bpy.data.objects.new(f"bot{i}", None)
    e.instance_type = "COLLECTION"; e.instance_collection = col
    e.location = (3.2 * math.cos(th), 3.2 * math.sin(th), 0); e.rotation_euler.z = th - math.pi / 2
    sc.collection.objects.link(e)

# ------------------------------------------------ câmara redonda
add("cylinder", (0, 0, -0.05), (9, 9, 0.05), m=mat("stone", "#2B3046", rough=0.9), vertices=64)
add("torus", (0, 0, 0.0), (1, 1, 0.15), m=mat("goldring", "#C9962F", rough=0.4), major_radius=3.2, minor_radius=0.12,
    major_segments=96)
add("cylinder", (0, 0, 0.01), (1.1, 1.1, 0.02), m=mat("seal", "#8E2430"), vertices=48)
PIL = mat("pillar", "#7A1E2B"); FIRE = mat("fire", "#FFB347", rough=0.3, emit=12)
for i in range(10):
    th = math.radians(18 + 36 * i); x, y = 6.2 * math.cos(th), 6.2 * math.sin(th)
    add("cylinder", (x, y, 2.5), (0.38, 0.38, 2.5), m=PIL, vertices=24)
    add("cone", (x * 0.92, y * 0.92, 1.7), (1, 1, 1), m=FIRE, radius1=0.09, radius2=0.0, depth=0.3, vertices=12)
world("#141A33", 0.35)
light("SUN", rot=(50, 0, 25), energy=0.6, color=(0.6, 0.7, 1.0), size=2)
s = light("SPOT", (-5, -3, 9), energy=6000, color=(1.0, 0.55, 0.35), size=0.3)
look_at(s, (0, 0, 0)); s.data.spot_size = math.radians(40); s.data.spot_blend = 0.4
light("AREA", (0, -3, 2.2), (80, 0, 0), energy=22, color=(1, 0.85, 0.7), size=1.5)  # luz de rosto

# ------------------------------------------------ câmera: keyframes com curvas de velocidade diferentes
bpy.ops.object.camera_add(); cam = bpy.context.active_object; sc.camera = cam
cam.data.lens = 40; cam.data.clip_start = 0.05
cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.0
face = Vector((0, -0.2, 1.82))
#        frame, posição,                 alvo,                 roll°, foco(m)
keys = [(1,  Vector((0.06, -1.5, 1.84)), face,                  0,    1.3),   # close extremo (olhos)
        (8,  Vector((0.10, -1.62, 1.85)), face,                 0,    1.42),   # deriva curta
        (40, Vector((2.4, -8.0, 11.5)),    Vector((0, 0.3, 0.3)), 3,    13.5),   # grua: alto e longe
        (52, Vector((2.0, -7.7, 11.2)),    Vector((0, 0.3, 0.3)), 3.5,  13.2),   # pausa com deriva
        (62, Vector((-0.05, -1.38, 1.86)), face,                -7,   1.18),   # crash zoom + dutch
        (72, Vector((-0.08, -1.46, 1.85)), face,                -8,   1.26)]   # pouso e respiro
for f, loc, tgt, roll, focus in keys:
    cam.location = loc; look_at(cam, tgt); cam.rotation_euler.rotate_axis("Z", math.radians(roll))
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.dof.focus_distance = focus; cam.data.keyframe_insert("dof.focus_distance", frame=f)
# curvas: grua = EXPO ease-out (sai rápido, freia); crash = EXPO ease-in (acelera para dentro do rosto)
curve = {1: ("LINEAR", "AUTO"), 8: ("EXPO", "EASE_OUT"), 40: ("LINEAR", "AUTO"),
         52: ("EXPO", "EASE_IN"), 62: ("BACK", "EASE_OUT"), 72: ("LINEAR", "AUTO")}
for idb in (cam, cam.data):
    for fc in idb.animation_data.action.fcurves:
        for k in fc.keyframe_points:
            k.interpolation, k.easing = curve[int(round(k.co.x))]

# ------------------------------------------------ render
sc.frame_start, sc.frame_end = 1, 72
setup_render("EEVEE", (1920, 1080), PCT, exposure=0.1, samples=12)
for obj, k, v in ((sc.render, "use_motion_blur", True), (sc.render, "motion_blur_shutter", 0.6),
                  (sc.eevee, "use_motion_blur", True), (sc.eevee, "motion_blur_shutter", 0.6),
                  (sc.eevee, "shadow_cube_size", "512")):
    if hasattr(obj, k): setattr(obj, k, v)  # nomes variam entre versões do Blender
sc.render.filepath = os.path.join(OUT, "fr_")
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, "camera_dinamica.blend"))
if "--still" in argv:
    for f in (1, 30, 46, 58, 66):
        sc.frame_set(f); sc.render.filepath = os.path.join(OUT, f"still_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
else:
    bpy.ops.render.render(animation=True)
