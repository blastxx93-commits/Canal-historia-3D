"""Encerramento + CTA."""
PARTE, PREFIXO = "fim", "FI_"
PLANOS = [
    dict(ancora="E você", cen="castelo:trono", pers=[("destino", (0, 22.8, 0.9), 0), ("doombot", (-2.2, 19.3, 0), 0), ("doombot", (2.2, 19.3, 0), 0)],
         camera=[dict(t=0, pos="V(0.1, 21.3, 2.72)", alvo="V(0, 22.46, 2.72)", lente=45, curva="expo_out"),
                 dict(t=1, pos="V(0, -0.5, 2.3)", alvo="V(0, 22, 2.8)", lente=24, curva="linear")]),
    dict(ancora="Deixa sua resposta", cen="castelo:exterior", cam=((-45, -75, 28), (0, 0, 30), 35), mov="escala", forca=1.2),
    dict(ancora="E se você quer", cen="cartela:inscreva", cam=((0, -9, 1.3), (0, 0, 1.0), 35), mov="push"),
    dict(ancora="Me conta", cen="espaco:orbita", cam=((0, -38, 8), (0, 0, 2), 35), mov="escala", forca=1.0),
]
