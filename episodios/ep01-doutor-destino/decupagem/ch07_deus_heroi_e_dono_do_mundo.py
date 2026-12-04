"""Capítulo 7 — Deus, herói e dono do mundo."""
PARTE, PREFIXO = "cap07", "C7_"
LR = lambda p, a, e=140: {"luz_rosto": {"pos": p, "alvo": a, "energia": e, "tamanho": 1.5}}
DT = ("destino", (0, 22.8, 0.9), 0)
CART = ((0, -9, 1.3), (0, 0, 1.0), 35)
PLANOS = [
    dict(ancora="Com o tempo", cen="castelo:trono", pers=[DT, ("doombot", (-2.2, 19.3, 0), 0), ("doombot", (2.2, 19.3, 0), 0)],
         cam=((0.9, 18.0, 0.45), (0, 22.8, 2.4), 24), mov="grua_sobe", forca=0.4),
    dict(ancora="Nos anos", cen="cartela:1960s", cam=CART, mov="crash", forca=0.6),
    dict(ancora="ele rouba o poder", cen="castelo:trono", pers=[DT], cam=((1.4, 19.6, 1.4), (0, 22.6, 2.4), 30), mov="crash", forca=0.7,
         ev=[dict(tipo="magia", quem="destino", em="poder", lado="R", cor="#D8ECFF", angulo=-80, tam=1.5),
             dict(tipo="olhos", quem="destino", em="prateado", de=4, para=30, frames=4)], extra=LR((1.5, 20.0, 3.4), (0, 22.5, 2.6), 80)),
    dict(ancora="Em Guerras Secretas", cen="cartela:2015", cam=CART, mov="push"),
    dict(ancora="ele reconstrói", cen="espaco:orbita", pers=[{"nome": "destino", "loc": (0, 26, -8.5), "rz": 0, "escala": 14}],
         camera=[dict(t=0, pos="V(0, -17, 3)", alvo="V(0, 0, 4)", lente=35, curva="expo_out"),
                 dict(t=1, pos="V(0, -66, 9)", alvo="V(0, 10, 9)", lente=35, curva="linear")],
         ev=[dict(tipo="olhos", quem="destino", em="deus", de=4, para=40, frames=10)],
         extra={"luz_rosto": {"pos": "V(0, -20, 30)", "alvo": "V(0, 26, 15)", "energia": 12000, "tamanho": 20}}),
    dict(ancora="E quem o derruba", cen="laboratorio:normal", pers=[("reed_jovem", (-0.9, -1.5, 0), 0)],
         cam=((-0.7, -3.9, 1.75), (-0.9, -1.5, 1.8), 38), mov="parado", snap="Richards",
         extra={"luz_rosto": {"pos": "V(0.0, -3.2, 2.5)", "alvo": "V(-0.9, -1.5, 1.8)", "energia": 120, "tamanho": 1.5}}),
    dict(ancora="Ele é tão grande", cen="castelo:exterior", cam=((10, -32, 8), (0, 2, 40), 22), mov="grua_sobe"),
    dict(ancora="Em 1981", cen="cartela:1981", cam=CART, mov="push"),
    dict(ancora="os maiores heróis", cen="castelo:trono", pers=[DT, ("doombot", (-2.2, 19.3, 0), 0), ("doombot", (2.2, 19.3, 0), 0)],
         cam=((4.5, 1, 10.5), (0, 17, 1), 20), mov="orbita_d"),
    dict(ancora="Depois de Guerras", cen="castelo:trono", pers=[DT], cam=((-1.5, 19.2, 2.2), (0, 22.6, 2.4), 30), mov="deriva"),
    dict(ancora="Entre 2016", cen="cartela:2016", cam=CART, mov="crash", forca=0.5),
    dict(ancora="assume o manto", cen="vila:dia", pers=[("destino_ferro", (0, -1.5, 0), 0)],
         cam=((1.2, -4.8, 0.5), (0, -1.5, 1.9), 24), mov="grua_sobe", forca=0.5,
         ev=[dict(tipo="olhos", quem="destino_ferro", em="Ferro", de=4, para=30, frames=4)]),
    dict(ancora="Não dura", cen="vila:dia", pers=[("destino_ferro", (0, -1.5, 0), 0)],
         cam=((0.4, -3.4, 1.8), (0, -1.5, 1.82), 40), mov="dutch",
         ev=[dict(tipo="fumaca", t=0.1, onde=(0.3, -1.6, 0.3), cor="#5A5450", n=50, brilho=0.3)]),
    dict(ancora="Em 2025", cen="cartela:2025", cam=CART, mov="push"),
    dict(ancora="ele vai além", cen="espaco:orbita", cam=((0, -38, 8), (0, 0, 2), 35), mov="orbita_e", forca=1.5),
    dict(ancora="E agora, em dezembro", cen="cartela:cinema", cam=CART, mov="crash", forca=0.5),
    dict(ancora="interpretado por", cen="castelo:trono", pers=[DT], cam=((0.3, 20.6, 2.7), (0, 22.46, 2.72), 45), mov="push", forca=0.6,
         ev=[dict(tipo="olhos", quem="destino", em="Ferro", de=4, para=30, frames=6)], extra=LR((1.0, 20.5, 3.4), (0, 22.5, 2.7), 60)),
]
