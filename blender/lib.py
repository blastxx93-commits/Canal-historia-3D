"""Biblioteca base: materiais, primitivas e utilidades para montar cenas e personagens por script."""
import bpy, bmesh, math
from mathutils import Vector


def srgb(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92) if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


_MATS = {}
def mat(name, hexcol, rough=0.85, metal=0.0, emit=0.0):
    """Material plano (cartoon): cor lisa, pouco brilho."""
    if name in _MATS:
        return _MATS[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*srgb(hexcol), 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = 0.2
    if emit:
        b.inputs["Emission Color"].default_value = (*srgb(hexcol), 1)
        b.inputs["Emission Strength"].default_value = emit
    _MATS[name] = m
    return m


def _finish(o, m, bevel, subsurf, smooth, parent):
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "NONE"
    if subsurf:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = subsurf
    if smooth:
        bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    if parent:
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def add(prim, loc, scale=(1, 1, 1), rot=(0, 0, 0), m=None, bevel=0.0, subsurf=0, name=None, parent=None, smooth=None, **kw):
    """Cria uma primitiva já escalada (escala aplicada, posição preservada)."""
    rot = tuple(math.radians(r) for r in rot)
    getattr(bpy.ops.mesh, f"primitive_{prim}_add")(location=loc, rotation=rot, **kw)
    o = bpy.context.active_object; o.scale = scale
    if name:
        o.name = name
    if smooth is None:
        smooth = bool(bevel or subsurf or prim in ("uv_sphere", "cylinder", "cone", "torus"))
    return _finish(o, m, bevel, subsurf, smooth, parent)


def shell(loc, half, open_dir="-Y", thick=0.05, m=None, m_in=None, bevel=0.15, subsurf=2, name=None, parent=None,
          open_frac=0.0):
    """Caixa oca com um lado aberto (capuz, capa). open_frac>0 remove também faces além daquele limiar."""
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.active_object; o.scale = half
    if name:
        o.name = name
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    axis = {"-Y": Vector((0, -1, 0)), "+Y": Vector((0, 1, 0)), "-Z": Vector((0, 0, -1))}[open_dir]
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    kill = [f for f in bm.faces if f.normal.dot(axis) > 0.7 - open_frac]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data); bm.free()
    if bevel:
        b = o.modifiers.new("bev", "BEVEL"); b.width = bevel; b.segments = 4; b.limit_method = "NONE"
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = thick; sol.offset = 1
    if m_in:
        sol.material_offset = 1
    if subsurf:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = subsurf
    bpy.ops.object.shade_smooth()
    if m:
        o.data.materials.append(m)
    if m_in:
        o.data.materials.append(m_in)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def tube(points, radius, m=None, name=None, parent=None):
    """Tubo por uma curva (correntes, fios, bordas)."""
    cu = bpy.data.curves.new(name or "tube", "CURVE"); cu.dimensions = "3D"
    cu.bevel_depth = radius; cu.bevel_resolution = 4; cu.use_fill_caps = True
    sp = cu.splines.new("BEZIER"); sp.bezier_points.add(len(points) - 1)
    for p, co in zip(sp.bezier_points, points):
        p.co = co; p.handle_left_type = p.handle_right_type = "AUTO"
    o = bpy.data.objects.new(name or "tube", cu); bpy.context.collection.objects.link(o)
    if m:
        cu.materials.append(m)
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o


def empty(name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); o.location = loc
    bpy.context.collection.objects.link(o)
    if parent:
        bpy.context.view_layer.update()
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    bpy.context.view_layer.update()
    return o


def linear_all():
    """Regra de câmera/animação do canal: keyframes com velocidade constante."""
    for o in bpy.data.objects:
        ad = o.animation_data
        if ad and ad.action:
            for fc in ad.action.fcurves:
                for k in fc.keyframe_points:
                    k.interpolation = "LINEAR"


def look_at(obj, target):
    d = Vector(target) - obj.location
    obj.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def setup_render(engine="EEVEE", res=(1920, 1080), pct=100, fps=24, exposure=0.0, samples=32):
    sc = bpy.context.scene
    sc.render.fps = fps
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = pct
    sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"
    sc.view_settings.exposure = exposure
    if engine == "EEVEE":
        # o nome do motor e as opções mudam entre versões do Blender (4.0 → 4.2+ "EEVEE Next" → 5.x);
        # cada opção só é aplicada se existir na versão instalada
        names = [i.identifier for i in sc.render.bl_rna.properties["engine"].enum_items]
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in names else "BLENDER_EEVEE"
        e = sc.eevee
        for k, v in dict(use_gtao=True, gtao_distance=0.5, use_soft_shadows=True, use_bloom=True,
                         bloom_intensity=0.02, taa_render_samples=samples, shadow_cube_size="1024",
                         shadow_cascade_size="2048", use_shadows=True, use_raytracing=False).items():
            if hasattr(e, k):
                try: setattr(e, k, v)
                except Exception: pass
    else:
        sc.render.engine = "CYCLES"; sc.cycles.samples = samples; sc.cycles.use_denoising = True
    sc.render.image_settings.file_format = "PNG"


def world(hexcol, strength=0.7):
    w = bpy.data.worlds.new("world"); bpy.context.scene.world = w; w.use_nodes = True
    bg = w.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (*srgb(hexcol), 1); bg.inputs[1].default_value = strength
    return w


def light(kind, loc=(0, 0, 0), rot=(0, 0, 0), energy=100, color=(1, 1, 1), size=None):
    bpy.ops.object.light_add(type=kind, location=loc, rotation=tuple(math.radians(r) for r in rot))
    l = bpy.context.active_object.data; l.energy = energy; l.color = color
    if size is not None:
        if kind == "AREA": l.size = size
        elif kind == "SUN": l.angle = math.radians(size)
        else: l.shadow_soft_size = size
    return bpy.context.active_object


def open_shell(o, cuts, thick=0.04, m=None, m_in=None, subsurf=1, parent=None):
    """Transforma uma malha fechada em casca de tecido: apaga faces cujo normal aponta para (eixo, limiar)
    em `cuts`, engrossa (solidify) e suaviza. Ex.: capuz = esfera sem a frente e sem o fundo."""
    bpy.context.view_layer.objects.active = o
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    bm = bmesh.new(); bm.from_mesh(o.data); bm.normal_update()
    kill = [f for f in bm.faces if any(f.normal.dot(Vector(ax)) > th for ax, th in cuts)]
    bmesh.ops.delete(bm, geom=kill, context="FACES")
    bm.to_mesh(o.data); bm.free()
    sol = o.modifiers.new("sol", "SOLIDIFY"); sol.thickness = thick; sol.offset = 1
    if m_in:
        sol.material_offset = 1
    if subsurf:
        s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = subsurf
    bpy.ops.object.shade_smooth()
    if m: o.data.materials.append(m)
    if m_in: o.data.materials.append(m_in)
    if parent:
        o.parent = parent; o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
