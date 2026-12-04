#!/usr/bin/env python3
"""Renderiza NO SEU PC e monta o vídeo. Retoma de onde parou se for interrompido.

Uso (no terminal, dentro da pasta do repositório):
    python renderizar.py ep01-doutor-destino episodio      (o episódio inteiro, na ordem de ordem.json)
    python renderizar.py ep01-doutor-destino gancho        (só uma parte: planos_<parte>.json)
    python renderizar.py ep01-doutor-destino episodio --blender "C:\\Blender-4.0.2\\blender.exe"

Qualidade: --qualidade rapida (padrão, 1280x720, sem desfoque de movimento) | final (1080p) | previa (640x360).
Trabalho dividido: antes de cada parte o script atualiza a pasta de assets (git pull). Se a parte já estiver
renderizada lá (video/<parte>_<qualidade>.mp4, feita no servidor), ele usa e pula o render.
Precisa: Blender, Python 3 e ffmpeg. Assets em ../canal-historia-3d-assets (ou --assets).
"""
import argparse, glob, json, os, platform, shutil, subprocess, sys, time

ap = argparse.ArgumentParser()
ap.add_argument("episodio"); ap.add_argument("parte", help="'episodio' ou o nome de uma lista planos_<parte>.json")
ap.add_argument("--blender", default=""); ap.add_argument("--assets", default="")
ap.add_argument("--qualidade", choices=["final", "rapida", "previa"], default="rapida")
ap.add_argument("--sem-pull", action="store_true", help="não atualizar a pasta de assets")
ap.add_argument("--so-renderizar", action="store_true", help="só renderiza a parte (não monta o vídeo)")
a = ap.parse_args()
RAIZ = os.path.dirname(os.path.abspath(__file__))
EP = os.path.join(RAIZ, "episodios", a.episodio)
assets = a.assets or os.path.join(os.path.dirname(RAIZ), "canal-historia-3d-assets")
FF = shutil.which("ffmpeg") or sys.exit("ffmpeg não encontrado (winget install Gyan.FFmpeg)")


def acha_blender():
    if a.blender:
        return a.blender
    if shutil.which("blender"):
        return shutil.which("blender")
    if platform.system() == "Windows":
        c = sorted(glob.glob(r"C:\[Bb]lender*\blender.exe") + glob.glob(r"C:\[Bb]lender*\*\blender.exe")
                   + glob.glob(r"C:\Program Files\Blender Foundation\Blender*\blender.exe"))
        if c:
            return c[-1]
    if platform.system() == "Darwin" and os.path.exists("/Applications/Blender.app/Contents/MacOS/Blender"):
        return "/Applications/Blender.app/Contents/MacOS/Blender"
    sys.exit("Blender não encontrado. Use --blender \"caminho do blender.exe\"")


BL = acha_blender()
pct, samples, extra = {"final": (100, 48, []), "rapida": (67, 12, ["--sem-blur"]), "previa": (33, 10, ["--sem-blur"])}[a.qualidade]
SAIDA = os.path.join(RAIZ, "render", a.episodio)


def pull():
    if not a.sem_pull and os.path.isdir(os.path.join(assets, ".git")):
        subprocess.run(["git", "-C", assets, "pull", "-q"], check=False)


def parte(nome, cap):
    """Renderiza (ou reaproveita) uma parte e devolve o caminho do MP4 dela."""
    pull()
    pronto = os.path.join(assets, a.episodio, "video", f"{nome}_{a.qualidade}.mp4")
    if os.path.exists(pronto):
        print(f"== {nome}: já renderizada no servidor, usando {pronto}", flush=True); return pronto
    planos_arq = os.path.join(EP, f"planos_{nome}.json")
    palavras = os.path.join(assets, a.episodio, "words", f"{cap}.words.json")
    narracao = os.path.join(assets, a.episodio, "narration_audio", f"{cap}.flac")
    for f in (planos_arq, palavras, narracao):
        if not os.path.exists(f):
            sys.exit(f"Não achei {f}. Rode 'git pull' nas duas pastas (projeto e assets).")
    dados = json.load(open(planos_arq, encoding="utf-8"))
    saida = os.path.join(SAIDA, nome, a.qualidade); os.makedirs(saida, exist_ok=True)
    video = os.path.join(SAIDA, f"{nome}_{a.qualidade}.mp4")
    if os.path.exists(video):
        print(f"== {nome}: vídeo já montado, pulando", flush=True); return video
    print(f"== {nome}: {len(dados['planos'])} planos", flush=True)
    t_ini = time.time(); feitos = 0
    for p in dados["planos"]:
        d = os.path.join(saida, p["id"]); info = os.path.join(d, "info.json")
        if os.path.exists(info) and len(glob.glob(os.path.join(d, "fr_*.png"))) == json.load(open(info))["frames"]:
            continue
        if os.path.exists(pronto):   # o servidor terminou esta parte enquanto renderizávamos
            print(f"== {nome}: o servidor terminou esta parte; usando a dele"); return pronto
        t0 = time.time()
        subprocess.run([BL, "-b", "-P", os.path.join(RAIZ, "blender", "render_plano.py"), "--", planos_arq, p["id"],
                        palavras, saida, str(pct), str(samples)] + extra, check=True, stdout=subprocess.DEVNULL)
        n = json.load(open(info))["frames"]; feitos += n
        print(f"   {p['id']}: {n} frames em {time.time() - t0:.0f} s ({(time.time() - t0) / n:.1f} s/frame)", flush=True)
        if not a.sem_pull:
            pull()
    if feitos:
        print(f"   {nome}: {(time.time() - t_ini) / 60:.1f} min", flush=True)
    if a.so_renderizar:
        return None
    subprocess.run([sys.executable, os.path.join(RAIZ, "agent", "montar_capitulo.py"), planos_arq, saida, narracao, video,
                    "--crf", "20"], check=True)
    return video


if a.parte == "episodio":
    ordem = json.load(open(os.path.join(EP, "ordem.json"), encoding="utf-8"))["partes"]
    videos = [parte(o["parte"], o["capitulo"]) for o in ordem]
    lista = os.path.join(SAIDA, "lista.txt")
    open(lista, "w", encoding="utf-8").write("".join(f"file '{os.path.abspath(v)}'\n" for v in videos))
    final = os.path.join(SAIDA, f"{a.episodio}_{a.qualidade}.mp4")
    subprocess.run([FF, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
                    "-af", "loudnorm=I=-14:TP=-1:LRA=11", "-movflags", "+faststart", final], check=True)
    print("EPISÓDIO PRONTO:", final)
else:
    dados = json.load(open(os.path.join(EP, f"planos_{a.parte}.json"), encoding="utf-8"))
    print("vídeo:", parte(a.parte, dados["capitulo"]))
