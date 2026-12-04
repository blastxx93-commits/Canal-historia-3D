"""Capítulo 4 — A máscara."""
PARTE, PREFIXO = "cap04", "C4_"
LR = lambda p, a, e=140: {"luz_rosto": {"pos": p, "alvo": a, "energia": e, "tamanho": 1.5}}
zt = lambda y: y * 0.28 - 0.4
Z = 15.6
VJF = ("victor_jovem", (-1.2, 0.6, 0), -40)
PLANOS = [
    dict(ancora="Humilhado", cen="montanha:amanhecer", pers=[("victor_jovem", (0, 1.0, zt(1.0)), 180)],
         cam=((0.6, -3.5, 0.4), (0, 4, 1.0), 30), mov="deriva", ev=[dict(tipo="andar", quem="victor_jovem", para=(0, 3.0, zt(3.0)))]),
    dict(ancora="Até chegar ao Tibete", cen="mosteiro:exterior", pers=[("victor_jovem", (0.4, -5.2, Z), 180)],
         cam=((32, -40, 22), (0, 0, 16), 30), mov="escala", forca=1.3),
    dict(ancora="Lá ele encontra", cen="mosteiro:exterior",
         pers=[("monge", (1.5, -2.5, Z), 20), ("monge", (-1.2, -2.7, Z), -25), ("monge", (0.2, -1.6, Z), 0), ("victor_jovem", (0.3, -4.6, Z), 180)],
         cam=((3.0, -8.4, Z + 1.7), (0.2, -3.0, Z + 1.3), 30), mov="orbita_d"),
    dict(ancora="Com eles, Victor aprende", cen="mosteiro:forja", pers=[("monge", (1.6, 2.2, 0), 130), VJF],
         cam=((2.6, -3.2, 1.9), (-0.2, 1.2, 1.3), 24), mov="push", extra={"luz_rosto": {"pos": "V(1.5, -1.5, 2.6)", "alvo": "V(0, 1.2, 1.6)", "energia": 250, "tamanho": 3}},
         ev=[dict(tipo="magia", quem="victor_jovem", em="magia", lado="R", cor="#FFB347", angulo=-70)]),
    dict(ancora="E, junto com eles", cen="mosteiro:forja", cam=((0.5, -0.4, 0.75), (0, 1.5, 1.0), 30), mov="grua_sobe", forca=0.5),
    dict(ancora="E uma máscara de ferro", cen="mosteiro:forja", cam=((0.35, 0.25, 1.4), (0, 1.48, 1.32), 40), mov="parado", snap="ferro"),
    dict(ancora="E aqui está", cen="mosteiro:forja", pers=[VJF], cam=((-1.5, 3.6, 1.4), (0, 0.5, 1.2), 24), mov="orbita_e"),
    dict(ancora="Numa das versões", cen="mosteiro:forja", cam=((0.9, -1.4, 1.5), (0, 1.48, 1.32), 30), mov="crash", forca=0.8),
    dict(ancora="Ele a coloca", cen="mosteiro:forja", pers=[VJF], cam=((-2.5, -0.95, 1.7), (-1.2, 0.6, 1.72), 38), mov="push",
         ev=[dict(tipo="fumaca", em="quente", onde=(-1.3, 0.35, 1.5), cor="#FFB347", n=40, brilho=6)],
         extra=LR((-2.0, -0.4, 2.4), (-1.2, 0.6, 1.75), 120)),
    dict(ancora="O metal queima", cen="mosteiro:forja", pers=[VJF], cam=((-2.0, -0.3, 1.3), (-1.2, 0.6, 1.7), 34), mov="dutch",
         ev=[dict(tipo="fumaca", t=0.05, onde=(-0.9, 1.3, 1.0), cor="#6A625A", n=60, brilho=0.4)],
         extra={"tremor": [dict(t=0.05, frames=14, forca=0.05)], "exposicao": -0.2}),
    dict(ancora="Quando ele se levanta", cen="mosteiro:forja", pers=[("destino", (-1.2, 0.6, 0), -40)],
         cam=((-2.7, -1.2, 1.75), (-1.2, 0.6, 1.82), 38), mov="parado", extra=LR((-2.0, -0.4, 2.6), (-1.2, 0.6, 1.85), 80)),
    dict(ancora="Agora existe", cen="mosteiro:forja", pers=[("destino", (-1.2, 0.6, 0), -40)],
         cam=((-2.3, -0.7, 1.8), (-1.2, 0.6, 1.83), 42), mov="parado", snap="Destino",
         ev=[dict(tipo="olhos", quem="destino", em="Destino", de=0.5, para=30, frames=5)],
         extra=LR((-2.0, -0.4, 2.6), (-1.2, 0.6, 1.85), 80)),
]
