"""Doutor Destino — versão estilizada do canal (cartoon 3D cabeçudo).
build(loc, name, variant) devolve o empty raiz. Partes animáveis por nome:
  <name>_head (pivô da cabeça), <name>_eyeL/R (brilho dos olhos), <name>_armL/R (pivô do ombro), <name>_browL/R

variant="destino": o verdadeiro — capa, fecho dourado, olhos brancos, sobrancelhas bravas.
variant="doombot": a cópia-máquina — sem capa, verde apagado, metal mais escuro e azulado, olhos VERMELHOS,
  sobrancelhas retas (sem emoção), emenda de painel na testa e luz vermelha no peito no lugar do fecho dourado.
"""
import math
import bpy
from lib import mat, add, shell, tube, empty, open_shell

PAL = {
    "hood": "#2E7D4F", "hood_in": "#0E1A14", "tunic": "#3A9460", "metal": "#767D86",
    "metal_dk": "#4C535C", "slot": "#1A1D22", "gold": "#D9A93A", "eye": "#FFFFFF", "belt": "#6B4A2A",
}
PAL_BOT = {
    "hood": "#3E5A4B", "hood_in": "#0C1210", "tunic": "#4B6A5A", "metal": "#5C6672",
    "metal_dk": "#353C45", "slot": "#121418", "gold": "#7D848D", "eye": "#FF3B30", "belt": "#2E3238",
}

PAL_FERRO = {   # fase "Homem de Ferro" (2016–2018): armadura vermelha e dourada estilizada, capuz escuro
    "hood": "#2A1416", "hood_in": "#0E0808", "tunic": "#8E1B1F", "metal": "#B3262B",
    "metal_dk": "#7A1A1E", "slot": "#1A0E0E", "gold": "#E2B43F", "eye": "#BFE9FF", "belt": "#D9A93A",
}


def build(loc=(0, 0, 0), name="DST", variant="destino"):
    bot = variant == "doombot"
    P = PAL_BOT if bot else (PAL_FERRO if variant == "destino_ferro" else PAL)
    M = {k: mat(f"{name}_{k}", v, rough=0.85) for k, v in P.items()}
    M["metal"] = mat(f"{name}_metalS", P["metal"], rough=0.45 if bot else 0.55, metal=0.0)
    M["metal_dk"] = mat(f"{name}_metaldkS", P["metal_dk"], rough=0.6, metal=0.0)
    M["eye"] = mat(f"{name}_eyeE", P["eye"], rough=0.3, emit=7.0 if bot else 4.0)

    root = empty(name)
    # ---------------- pernas e botas (metal)
    for s in (-1, 1):
        add("cylinder", (s * 0.12, 0, 0.32), (0.075, 0.075, 0.18), m=M["metal"], vertices=20, parent=root)
        add("torus", (s * 0.12, 0, 0.36), (1, 1, 1), m=M["metal_dk"], major_radius=0.08, minor_radius=0.018, parent=root)
        add("cube", (s * 0.12, -0.04, 0.08), (0.1, 0.15, 0.08), m=M["metal_dk"], bevel=0.04, parent=root)
    # ---------------- túnica (saia) + cinto
    add("cone", (0, 0, 0.62), (1, 0.82, 1), m=M["tunic"], vertices=32, radius1=0.33, radius2=0.26, depth=0.32,
        bevel=0.03, parent=root)
    add("cylinder", (0, 0, 0.79), (0.27, 0.225, 0.04), m=M["belt"], vertices=32, bevel=0.01, parent=root)
    add("cube", (0, -0.225, 0.79), (0.06, 0.02, 0.045), m=M["gold"], bevel=0.01, parent=root)
    # ---------------- tronco
    add("cylinder", (0, 0, 1.03), (0.27, 0.22, 0.24), m=M["tunic"], vertices=32, bevel=0.06, parent=root)
    # ---------------- capa (aberta na frente) + gola
    if not bot:  # só o verdadeiro usa capa
        bpy.ops.mesh.primitive_cone_add(vertices=40, radius1=0.5, radius2=0.33, depth=1.12, location=(0, 0.06, 0.72))
        cape = bpy.context.active_object; cape.name = f"{name}_cape"; cape.scale = (1, 0.8, 1)
        open_shell(cape, [((0, -1, 0), 0.45), ((0, 0, 1), 0.9), ((0, 0, -1), 0.9)], thick=0.03,
                   m=M["hood"], m_in=M["hood_in"], subsurf=2, parent=root)
    add("cone", (0, 0.02, 1.3), (1, 0.85, 1), m=M["hood"], vertices=32, radius1=0.4, radius2=0.27, depth=0.16,
        bevel=0.04, parent=root)
    if bot:  # ---------------- luz vermelha no peito
        add("cylinder", (0, -0.225, 1.1), (0.075, 0.075, 0.02), rot=(90, 0, 0), m=M["metal_dk"], vertices=24, parent=root)
        add("cylinder", (0, -0.24, 1.1), (0.045, 0.045, 0.012), rot=(90, 0, 0), m=M["eye"], vertices=24, parent=root)
    else:    # ---------------- fecho dourado (dois discos + corrente)
        for s in (-1, 1):
            add("cylinder", (s * 0.15, -0.3, 1.25), (0.055, 0.055, 0.018), rot=(90, 0, 0), m=M["gold"], vertices=24,
                parent=root)
        tube([(-0.15, -0.31, 1.25), (0, -0.33, 1.2), (0.15, -0.31, 1.25)], 0.01, m=M["gold"], parent=root)

    # ---------------- braços (pivô no ombro para animar)
    for s, side in ((-1, "L"), (1, "R")):
        arm = empty(f"{name}_arm{side}", (s * 0.33, 0, 1.2), parent=root)
        add("uv_sphere", (s * 0.33, 0, 1.2), (0.11, 0.11, 0.11), m=M["metal"], parent=arm)
        add("cylinder", (s * 0.35, 0, 1.0), (0.07, 0.07, 0.2), m=M["metal"], vertices=20, parent=arm)
        for z in (1.07, 0.93):
            add("torus", (s * 0.35, 0, z), (1, 1, 1), m=M["metal_dk"], major_radius=0.074, minor_radius=0.014, parent=arm)
        add("cube", (s * 0.36, -0.01, 0.76), (0.075, 0.06, 0.085), m=M["metal"], bevel=0.04, parent=arm)  # luva
        add("cube", (s * 0.31, -0.02, 0.73), (0.022, 0.03, 0.05), m=M["metal"], bevel=0.015, parent=arm)  # polegar

    # ---------------- cabeça = máscara de metal (pivô no pescoço)
    head = empty(f"{name}_head", (0, 0, 1.38), parent=root)
    hz = 1.8
    add("cube", (0, 0, hz), (0.4, 0.34, 0.42), m=M["metal"], bevel=0.2, subsurf=2, parent=head)
    fy = -0.34  # frente do rosto
    for s, side in ((-1, "L"), (1, "R")):
        add("uv_sphere", (s * 0.15, fy + 0.02, hz + 0.03), (0.11, 0.03, 0.055), m=M["slot"], parent=head)       # órbita
        er = 0.034 if bot else 0.024
        add("uv_sphere", (s * 0.15, fy - 0.006, hz + 0.03), (er, 0.01, er), m=M["eye"],
            name=f"{name}_eye{side}", parent=head)                                                              # brilho
        add("cube", (s * 0.15, fy - 0.005, hz + 0.115), (0.13, 0.025, 0.03), rot=(0, 0 if bot else -s * 17, 0), m=M["metal_dk"],
            bevel=0.012, name=f"{name}_brow{side}", parent=head)                                                # sobrancelha
        for z in (hz + 0.2, hz - 0.2):
            add("uv_sphere", (s * 0.3, fy + 0.05, z), (0.018, 0.018, 0.018), m=M["metal_dk"], parent=head)      # rebites
    add("cube", (0, fy - 0.004, hz - 0.06), (0.03, 0.02, 0.07), m=M["metal_dk"], bevel=0.01, parent=head)        # nariz
    if bot:  # emenda de painel na testa + parafusos centrais (cara de máquina)
        add("cube", (0, fy - 0.002, hz + 0.25), (0.36, 0.012, 0.008), m=M["slot"], parent=head)
        for x in (-0.06, 0.06):
            add("uv_sphere", (x, fy - 0.004, hz + 0.32), (0.016, 0.01, 0.016), m=M["metal_dk"], parent=head)
    add("cube", (0, fy + 0.005, hz - 0.22), (0.12, 0.02, 0.045), m=M["slot"], bevel=0.008, parent=head)          # grade
    for i in range(6):
        add("cube", (-0.085 + i * 0.034, fy - 0.006, hz - 0.22), (0.009, 0.012, 0.034), m=M["metal"], parent=head)
    # ---------------- capuz
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, location=(0, 0.04, hz + 0.04))
    hood = bpy.context.active_object; hood.name = f"{name}_hood"; hood.scale = (0.5, 0.46, 0.58)
    open_shell(hood, [((0, -1, 0), 0.5), ((0, 0, -1), 0.75)], thick=0.05, m=M["hood"], m_in=M["hood_in"],
               subsurf=2, parent=head)
    # ponta do capuz levemente para trás
    for v in hood.data.vertices:
        if v.co.z > 0.35: v.co.y += (v.co.z - 0.35) * 0.5

    root.location = loc
    return root
