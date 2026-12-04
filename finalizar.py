#!/usr/bin/env python3
"""Finaliza o episódio: coloca a trilha (com ducking sob a narração) e entrega em 2K (2560x1440, 24 fps) para o YouTube.
NÃO renderiza nada de novo: usa o MP4 do episódio já montado pelo renderizar.py.

Uso:  py finalizar.py ep01-doutor-destino
      py finalizar.py ep01-doutor-destino --sem-2k        (mantém 720p, bem mais rápido)
Entrada: render/<ep>/<ep>_rapida.mp4 (ou --video), músicas em ../canal-historia-3d-assets/<ep>/musica/,
         mapa da trilha em episodios/<ep>/trilha_mix.json.
Saída:   render/<ep>/<ep>_FINAL.mp4
"""
import argparse, glob, json, os, shutil, subprocess, sys

ap = argparse.ArgumentParser()
ap.add_argument("episodio"); ap.add_argument("--video", default=""); ap.add_argument("--assets", default="")
ap.add_argument("--qualidade", default="rapida"); ap.add_argument("--sem-2k", action="store_true")
ap.add_argument("--musica_db", type=float, default=None, help="volume geral da música (padrão do mapa)")
a = ap.parse_args()
RAIZ = os.path.dirname(os.path.abspath(__file__)); EP = os.path.join(RAIZ, "episodios", a.episodio)
assets = a.assets or os.path.join(os.path.dirname(RAIZ), "canal-historia-3d-assets")
FF = shutil.which("ffmpeg") or sys.exit("ffmpeg não encontrado")
video = a.video or os.path.join(RAIZ, "render", a.episodio, f"{a.episodio}_{a.qualidade}.mp4")
if not os.path.exists(video):
    sys.exit(f"Não achei o vídeo do episódio: {video}  (rode antes: py renderizar.py {a.episodio} episodio)")
subprocess.run(["git", "-C", assets, "pull", "-q"], check=False)
mapa = json.load(open(os.path.join(EP, "trilha_mix.json"), encoding="utf-8"))
ordem = json.load(open(os.path.join(EP, "ordem.json"), encoding="utf-8"))["partes"]

# duração exata de cada parte = frames do render / 24 (mesma conta do render_plano.py)
inicio, t = {}, 0.0
for o in ordem:
    d = json.load(open(os.path.join(EP, f"planos_{o['parte']}.json"), encoding="utf-8"))
    dur = round(d["duracao"] * 24) / 24
    inicio[o["parte"]] = (t, dur); t += dur
print(f"episódio: {t / 60:.1f} min")

entradas, filtros, rotulos = ["-i", video], [], []
geral = mapa.get("volume_db", 0) if a.musica_db is None else a.musica_db
for k, c in enumerate(mapa["cues"]):
    t0 = inicio[c["de"]][0]
    fim_p = c.get("ate", c["de"]); t1 = inicio[fim_p][0] + inicio[fim_p][1]
    D = t1 - t0
    arq = glob.glob(os.path.join(assets, a.episodio, "musica", c["faixa"] + ".*"))
    if not arq:
        sys.exit(f"Música {c['faixa']} não encontrada em {assets}/{a.episodio}/musica (faça git pull nos assets)")
    entradas += ["-stream_loop", "-1", "-i", arq[0]]
    i = k + 1
    fi, fo = c.get("fade_in", 1.5), c.get("fade_out", 2.0)
    filtros.append(f"[{i}:a]atrim=start={c.get('inicio_faixa', 0)}:duration={D:.3f},asetpts=PTS-STARTPTS,"
                   f"aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-22:TP=-3:LRA=9,aresample=48000,volume={geral + c.get('ajuste_db', 0)}dB,"
                   f"afade=t=in:d={fi},afade=t=out:st={max(0, D - fo):.3f}:d={fo},adelay={int(t0 * 1000)}|{int(t0 * 1000)}[m{k}]")
    rotulos.append(f"[m{k}]")
    print(f"  {c['de']:>7} → {fim_p:<7} {t0:7.1f}–{t1:7.1f} s  {c['faixa']}")
filtros.append(f"{''.join(rotulos)}amix=inputs={len(rotulos)}:normalize=0:duration=longest[bed]")
filtros.append("[0:a]aresample=48000,aformat=channel_layouts=stereo,asplit=2[voz][vk]")
filtros.append("[bed][vk]sidechaincompress=threshold=0.02:ratio=8:attack=40:release=600:makeup=1[duck]")
filtros.append("[duck]equalizer=f=2500:t=q:w=1.2:g=-4,equalizer=f=1200:t=q:w=1:g=-2[mus]")
filtros.append(f"[voz][mus]amix=inputs=2:normalize=0:duration=first,loudnorm=I=-14:TP=-1:LRA=11[aout]")
if a.sem_2k:
    vf = ["-map", "0:v", "-c:v", "copy"]
else:
    filtros.append("[0:v]scale=2560:1440:flags=lanczos,fps=24[vout]")
    vf = ["-map", "[vout]", "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p", "-r", "24"]
saida = os.path.join(RAIZ, "render", a.episodio, f"{a.episodio}_FINAL.mp4")
os.makedirs(os.path.dirname(saida), exist_ok=True)
cmd = [FF, "-v", "error", "-stats", "-y"] + entradas + ["-filter_complex", ";".join(filtros)] + vf + \
      ["-map", "[aout]", "-c:a", "aac", "-b:a", "256k", "-t", f"{t:.3f}", "-movflags", "+faststart", saida]
subprocess.run(cmd, check=True)
print("\nPRONTO PARA O YOUTUBE:", saida)
print("Créditos da trilha (cole na descrição do vídeo): episodios/%s/creditos_trilha.txt" % a.episodio)
