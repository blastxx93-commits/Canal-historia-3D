"""Capítulo 3 — O gênio e o rival."""
PARTE, PREFIXO = "cap03", "C3_"
LR = lambda p, a, e=140: {"luz_rosto": {"pos": p, "alvo": a, "energia": e, "tamanho": 1.5}}
VJ_P = ("victor_jovem", (-2.3, -3.0, 0), 45)
REED_L = ("reed_jovem", (-2.6, 5.2, 0), -150)
RC = ("reed_jovem", (-0.9, -1.5, 0), 0)
RCAM = ((-0.7, -3.9, 1.75), (-0.9, -1.5, 1.8), 38)
LRR = {"luz_rosto": {"pos": "V(0.0, -3.2, 2.5)", "alvo": "V(-0.9, -1.5, 1.8)", "energia": 120, "tamanho": 1.5}}
VJ = ("victor_jovem", (0.9, -1.5, 0), -90)
RD = ("reed_jovem", (-0.9, -1.5, 0), 90)
PLANOS = [
    dict(ancora="Victor cresce com raiva", cen="laboratorio:normal", pers=[VJ_P], cam=((-0.7, -4.7, 1.6), (-2.3, -3.0, 1.7), 35), mov="push"),
    dict(ancora="Estuda tudo", cen="laboratorio:normal", pers=[VJ_P], cam=((-0.9, -5.0, 1.3), (-2.3, -3.0, 1.5), 30), mov="orbita_e",
         ev=[dict(tipo="magia", quem="victor_jovem", em="magia", lado="R", cor="#B84AFF", angulo=-70)]),
    dict(ancora="Usa as poções", cen="vila:tarde", pers=[("victor_jovem", (0.5, -1, 0), 20), ("rei", (-1.0, 0.2, 0), -30)],
         cam=((2.5, -4.8, 1.5), (0, -0.5, 1.4), 30), mov="deriva",
         ev=[dict(tipo="fumaca", em="enganar", onde=(-0.6, -0.2, 0.8), cor="#7A3AC8", n=35, brilho=3)]),
    dict(ancora="A fama do jovem", cen="espaco:orbita", cam=((0, -38, 8), (0, 0, 2), 35), mov="orbita_e"),
    dict(ancora="Ele ganha uma bolsa", cen="cartela:nova_york", cam=((0, -9, 1.3), (0, 0, 1.0), 35), mov="crash", forca=0.6),
    dict(ancora="E é lá que ele conhece", cen="laboratorio:normal", pers=[RC], cam=((-0.4, -4.6, 1.6), (-0.9, -1.5, 1.7), 32), mov="push", extra=LRR),
    dict(ancora="Um tal de Reed", cen="laboratorio:normal", pers=[RC], cam=RCAM, mov="parado", snap="Fantástico", extra=LRR),
    dict(ancora="Reed tenta se aproximar", cen="laboratorio:normal", pers=[RD, VJ], cam=((0, -5.2, 1.6), (0, -1.5, 1.55), 32), mov="deriva"),
    dict(ancora="Para ele, Reed", cen="laboratorio:normal", pers=[RD, VJ], cam=((-0.5, -2.2, 1.7), (0.9, -1.5, 1.75), 40), mov="dutch",
         extra=LR((-0.2, -2.6, 2.4), (0.9, -1.5, 1.75), 120)),
    dict(ancora="Escondido, Victor", cen="laboratorio:normal", pers=[("victor_jovem", (1.6, -0.6, 0), 160)],
         cam=((5.5, -6.3, 3.2), (-0.5, 2, 1.6), 20), mov="grua_desce", forca=0.5),
    dict(ancora="atravessar para o outro", cen="laboratorio:ligada", cam=((0.6, -2.2, 0.5), (0, 1.5, 2.4), 22), mov="crash", forca=0.7),
    dict(ancora="Reed olha os cálculos", cen="laboratorio:normal", pers=[RD, VJ], cam=((-2.6, -3.6, 1.5), (-0.6, -1.5, 1.6), 30), mov="orbita_d", extra=LRR),
    dict(ancora="Victor ignora", cen="laboratorio:normal", pers=[("victor_jovem", (0, -1.0, 0), 0)],
         cam=((0.25, -3.2, 1.7), (0, -1.0, 1.72), 38), mov="push", forca=0.5, extra=LR((0.9, -2.8, 2.4), (0, -1.0, 1.75), 120)),
    dict(ancora="Afinal, quem é Reed", cen="laboratorio:normal", pers=[("victor_jovem", (0, -1.0, 0), 0)],
         cam=((-0.5, -2.6, 1.45), (0, -1.0, 1.75), 38), mov="dutch", snap="corrigir", extra=LR((0.9, -2.8, 2.4), (0, -1.0, 1.75), 140)),
    dict(ancora="A máquina é ligada", cen="laboratorio:ligada", pers=[VJ_P], cam=((-1.6, -5.0, 1.6), (-2.8, -3.8, 1.25), 40), mov="crash"),
    dict(ancora="E explode", cen="laboratorio:ligada", cam=((3.5, -5.0, 2.2), (0, 1.5, 2.0), 24), mov="push",
         ev=[dict(tipo="fumaca", em="explode", onde=(0, 1.2, 1.0), cor="#FF7A1A", n=110, brilho=9),
             dict(tipo="fumaca", em="explode", onde=(0.5, 0.5, 0.6), cor="#5A5450", n=60, brilho=0.3)],
         extra={"tremor": [dict(em="explode", frames=26, forca=0.12)]}),
    dict(ancora="Victor sobrevive", cen="laboratorio:normal", pers=[("victor_jovem", (0, -1.0, 0), 20)],
         cam=((0.9, -3.0, 1.2), (0, -1.0, 1.6), 34), mov="dutch",
         ev=[dict(tipo="fumaca", t=0.0, onde=(0.2, -0.4, 0.3), cor="#4A4642", n=50, brilho=0.2)],
         extra={**LR((0.9, -2.8, 2.4), (0, -1.0, 1.75), 90), "exposicao": -0.4}),
    dict(ancora="Ele é expulso", cen="laboratorio:normal", cam=((5.5, -6.3, 3.2), (-0.5, 2, 1.6), 20), mov="recua", extra={"exposicao": -0.9}),
    dict(ancora="E, a partir daquele dia", cen="laboratorio:normal", pers=[("victor_jovem", (0, -1.0, 0), 0)],
         cam=((0.2, -3.6, 1.65), (0, -1.0, 1.72), 34), mov="push", extra={**LR((0.9, -2.8, 2.4), (0, -1.0, 1.75), 110), "exposicao": -0.3}),
    dict(ancora="Para Victor, o culpado", cen="laboratorio:normal", pers=[RC], cam=RCAM, mov="dutch", snap="Richards", extra=LRR),
]
