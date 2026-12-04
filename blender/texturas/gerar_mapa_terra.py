"""Gera a textura estilizada da Terra (equirretangular 4096x2048) a partir do Natural Earth (domínio público).
Cores chapadas de cartoon: oceano azul, terra verde, desertos areia, gelo branco; Latvéria (fictícia) marcada.
Uso: python3 blender/texturas/gerar_mapa_terra.py  (precisa de geopandas==0.14.4, que traz o naturalearth_lowres)"""
import os, warnings, hashlib
warnings.filterwarnings("ignore")
import geopandas as gpd
from PIL import Image, ImageDraw, ImageFilter

W, H = 4096, 2048
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "terra_estilizada.png")
DESERTO = {"Egypt", "Libya", "Algeria", "Mali", "Niger", "Chad", "Mauritania", "W. Sahara", "Sudan", "Saudi Arabia",
           "Oman", "Yemen", "United Arab Emirates", "Iraq", "Jordan", "Kuwait", "Qatar", "Mongolia", "Australia",
           "Namibia", "Botswana", "Turkmenistan", "Uzbekistan", "Afghanistan", "Iran", "Pakistan", "Syria", "Israel"}
GELO = {"Antarctica", "Greenland", "Fr. S. Antarctic Lands"}


def px(lon, lat):
    return ((lon + 180) / 360 * W, (90 - lat) / 180 * H)


def cor(nome):
    if nome in GELO:
        return (238, 243, 248)
    if nome in DESERTO:
        return (214, 182, 120)
    h = int(hashlib.md5(nome.encode()).hexdigest()[:2], 16) / 255   # leve variação entre países
    return (int(86 + 18 * h), int(160 + 16 * h), int(78 + 10 * h))


mundo = gpd.read_file(gpd.datasets.get_path("naturalearth_lowres"))
img = Image.new("RGB", (W, H), (47, 111, 176))
d = ImageDraw.Draw(img)
# faixa de água rasa (contorno claro em volta da terra)
raso = Image.new("L", (W, H), 0); dr = ImageDraw.Draw(raso)
for geom in mundo.geometry:
    for poly in getattr(geom, "geoms", [geom]):
        dr.polygon([px(*c) for c in poly.exterior.coords], fill=255)
raso = raso.filter(ImageFilter.MaxFilter(13)).filter(ImageFilter.GaussianBlur(4))
img.paste((88, 150, 205), mask=raso.point(lambda v: 255 if v > 40 else 0))
for nome, geom in zip(mundo.name, mundo.geometry):
    for poly in getattr(geom, "geoms", [geom]):
        d.polygon([px(*c) for c in poly.exterior.coords], fill=cor(nome))
# Latvéria (fictícia): pequena região entre Hungria, Romênia e Sérvia, em verde mais escuro + borda tracejada
lat_poly = [(20.6, 46.6), (22.4, 46.9), (23.3, 46.2), (22.8, 45.3), (21.4, 45.0), (20.5, 45.6)]
d.polygon([px(*c) for c in lat_poly], fill=(46, 125, 79))
pts = [px(*c) for c in lat_poly + lat_poly[:1]]
for a, b in zip(pts, pts[1:]):
    n = 10
    for k in range(0, n, 2):
        x0 = a[0] + (b[0] - a[0]) * k / n; y0 = a[1] + (b[1] - a[1]) * k / n
        x1 = a[0] + (b[0] - a[0]) * (k + 1) / n; y1 = a[1] + (b[1] - a[1]) * (k + 1) / n
        d.line([(x0, y0), (x1, y1)], fill=(240, 220, 140), width=3)
img.save(OUT)
print("textura:", OUT, img.size)
