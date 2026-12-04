#!/usr/bin/env python3
"""Renderiza um capítulo inteiro NO SEU PC e monta o vídeo. Retoma de onde parou se for interrompido.

Uso (no terminal, dentro da pasta do repositório):
    python renderizar.py ep01-doutor-destino gancho
    python renderizar.py ep01-doutor-destino gancho --qualidade previa      (rápido, 640x360, para conferir)
    python renderizar.py ep01-doutor-destino gancho --blender "C:\\Program Files\\Blender Foundation\\Blender 4.2\\blender.exe"

Precisa: Blender instalado, Python 3 e ffmpeg (no PATH). Os áudios e os tempos das palavras vêm da pasta do branch
`assets` (baixe/clone o branch assets ao lado deste repositório, em ../canal-historia-3d-assets, ou indique --assets).
"""
import argparse, glob, json, os, platform, shutil, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("episodio"); ap.add_argument("parte", help="nome da lista: planos_<parte>.json (ex.: gancho)")
ap.add_argument("--blender", default=""); ap.add_argument("--assets", default="")
ap.add_argument("--qualidade", choices=["final", "rapida", "previa"], default="rapida",
                help="final = 1080p (lento em notebook); rapida = 720p sem desfoque de movimento; previa = 640x360")
ap.add_argument("--capitulo", default="", help="nome do áudio (padrão: o 'capitulo' da lista)")
a = ap.parse_args()
RAIZ = os.path.dirname(os.path.abspath(__file__))


def acha_blender():
    if a.blender:
        return a.blender
    if shutil.which("blender"):
        return shutil.which("blender")
    if platform.system() == "Windows":
        c = sorted(glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"))
        if c:
            return c[-1]
    if platform.system() == "Darwin" and os.path.exists("/Applications/Blender.app/Contents/MacOS/Blender"):
        return "/Applications/Blender.app/Contents/MacOS/Blender"
    sys.exit("Blender não encontrado. Use --blender \"caminho do blender.exe\"")


BL = acha_blender()
planos_arq = os.path.join(RAIZ, "episodios", a.episodio, f"planos_{a.parte}.json")
dados = json.load(open(planos_arq, encoding="utf-8"))
cap = a.capitulo or dados["capitulo"]
assets = a.assets or os.path.join(os.path.dirname(RAIZ), "canal-historia-3d-assets")
palavras = os.path.join(assets, a.episodio, "words", f"{cap}.words.json")
narracao = os.path.join(assets, a.episodio, "narration_audio", f"{cap}.flac")
for f in (palavras, narracao):
    if not os.path.exists(f):
        sys.exit(f"Não achei {f}. Baixe o branch 'assets' para {assets} (ou use --assets).")
pct, samples, extra = {"final": (100, 48, []), "rapida": (67, 12, ["--sem-blur"]), "previa": (33, 10, ["--sem-blur"])}[a.qualidade]
saida = os.path.join(RAIZ, "render", a.episodio, a.parte, a.qualidade)
os.makedirs(saida, exist_ok=True)

inicio_total = time.time(); feitos = 0
for p in dados["planos"]:
    d = os.path.join(saida, p["id"]); info = os.path.join(d, "info.json")
    if os.path.exists(info):
        n = json.load(open(info))["frames"]
        if len(glob.glob(os.path.join(d, "fr_*.png"))) == n:
            print(f"{p['id']}: já pronto, pulando"); continue
    t0 = time.time()
    subprocess.run([BL, "-b", "-P", os.path.join(RAIZ, "blender", "render_plano.py"), "--", planos_arq, p["id"],
                    palavras, saida, str(pct), str(samples)] + extra, check=True,
                   stdout=subprocess.DEVNULL)
    n = json.load(open(info))["frames"]; feitos += n
    print(f"{p['id']}: {n} frames em {time.time() - t0:.0f} s ({(time.time() - t0) / n:.1f} s/frame)", flush=True)

print(f"render: {(time.time() - inicio_total) / 60:.1f} min" + (f" · média {(time.time() - inicio_total) / feitos:.1f} s/frame" if feitos else ""))
video = os.path.join(RAIZ, "render", a.episodio, f"{a.parte}_{a.qualidade}.mp4")
subprocess.run([sys.executable, os.path.join(RAIZ, "agent", "montar_capitulo.py"), planos_arq, saida, narracao, video], check=True)
print("vídeo:", video)
