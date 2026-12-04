"""CTA do meio."""
PARTE, PREFIXO = "cta", "CT_"
PLANOS = [
    dict(ancora="Um segundo antes", cen="laboratorio:normal", pers=[("victor_jovem", (0, -1.0, 0), 0)],
         cam=((0.2, -3.4, 1.65), (0, -1.0, 1.72), 34), mov="push", extra={"exposicao": -0.6,
         "luz_rosto": {"pos": "V(0.9, -2.8, 2.4)", "alvo": "V(0, -1.0, 1.75)", "energia": 100, "tamanho": 1.5}}),
    dict(ancora="Se essa história", cen="cartela:inscreva", cam=((0, -9, 1.3), (0, 0, 1.0), 35), mov="push", snap="sininho"),
    dict(ancora="É de graça", cen="castelo:trono", pers=[("destino", (0, 22.8, 0.9), 0), ("doombot", (-2.2, 19.5, 0), 0), ("doombot", (2.2, 19.5, 0), 0)],
         cam=((4.5, 1, 10.5), (0, 17, 1), 20), mov="orbita_e"),
    dict(ancora="Agora, de volta", cen="espaco:orbita", cam=((0, -38, 8), (0, 0, 2), 35), mov="crash"),
]
