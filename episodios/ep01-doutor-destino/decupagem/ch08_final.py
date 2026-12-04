"""Capítulo 8 — Final: o rosto."""
PARTE, PREFIXO = "cap08", "C8_"
LR = lambda p, a, e=140: {"luz_rosto": {"pos": p, "alvo": a, "energia": e, "tamanho": 1.5}}
DT = ("destino", (0, 22.8, 0.9), 0)
VJ = ("victor_jovem", (0, -1.0, 0), 0)
LRV = LR((0.9, -2.8, 2.4), (0, -1.0, 1.75), 120)
PLANOS = [
    dict(ancora="Mas vamos voltar", cen="castelo:exterior", cam=((-7, -15, 33), (0, -2, 31), 35), mov="grua_desce", forca=1.2),
    dict(ancora="O que tem embaixo", cen="castelo:trono", pers=[DT], cam=((0.4, 19.3, 2.7), (0, 22.46, 2.72), 40), mov="crash", forca=0.8,
         extra=LR((1.0, 20.5, 3.4), (0, 22.5, 2.7), 60)),
    dict(ancora="Os quadrinhos quase", cen="castelo:trono", pers=[DT, ("doombot", (-2.2, 19.3, 0), 0), ("doombot", (2.2, 19.3, 0), 0)],
         cam=((4.5, 1, 10.5), (0, 17, 1), 20), mov="orbita_e"),
    dict(ancora="Mas Jack Kirby", cen="cartela:kirby", cam=((0, -9, 1.3), (0, 0, 1.0), 35), mov="push"),
    dict(ancora="Para ele, a explosão", cen="laboratorio:normal", pers=[VJ], cam=((0.6, -3.6, 1.6), (0, -1.0, 1.72), 34), mov="push", extra=LRV),
    dict(ancora="Uma marca minúscula", cen="laboratorio:normal", pers=[VJ], cam=((0.4, -2.6, 1.72), (0.05, -1.0, 1.7), 34), mov="parado",
         snap="bochecha", extra=LRV),
    dict(ancora="E foi por causa dela", cen="mosteiro:forja", pers=[("destino", (-1.2, 0.6, 0), -40)],
         cam=((-2.7, -1.2, 1.75), (-1.2, 0.6, 1.82), 38), mov="recua", extra=LR((-2.0, -0.4, 2.6), (-1.2, 0.6, 1.85), 80)),
    dict(ancora="O maior vilão", cen="castelo:trono", pers=[DT], cam=((1.2, 19.8, 2.2), (0, 22.6, 2.6), 32), mov="dutch",
         ev=[dict(tipo="olhos", quem="destino", em="monstro", de=4, para=25, frames=5)]),
    dict(ancora="Talvez esconda um homem", cen="laboratorio:normal", pers=[VJ], cam=((-0.3, -3.3, 1.7), (0, -1.0, 1.72), 36), mov="push",
         forca=0.6, extra={**LRV, "exposicao": -0.5}),
    dict(ancora="O orgulho que explodiu", cen="laboratorio:ligada", cam=((0.6, -2.2, 0.5), (0, 1.5, 2.4), 22), mov="crash", forca=0.6,
         ev=[dict(tipo="fumaca", em="máquina", onde=(0, 1.2, 1.0), cor="#FF7A1A", n=80, brilho=8)]),
    dict(ancora="é o mesmo que forjou", cen="mosteiro:forja", cam=((0.35, 0.25, 1.4), (0, 1.48, 1.32), 34), mov="parado", snap="máscara"),
]
