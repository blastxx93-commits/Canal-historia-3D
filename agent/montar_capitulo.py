#!/usr/bin/env python3
"""Monta um capítulo: junta os quadros de todos os planos (na ordem da lista), confere a sincronia com a narração
e gera o MP4 com o áudio. Trilha e efeitos entram por --musica (opcional), com ducking sob a voz.

Uso: python3 agent/montar_capitulo.py <planos.json> <dir_render> <narracao.flac> <saida.mp4> [--musica arq] [--crf 18]
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

ap = argparse.ArgumentParser()
ap.add_argument("planos"); ap.add_argument("render"); ap.add_argument("narracao"); ap.add_argument("saida")
ap.add_argument("--musica", default=""); ap.add_argument("--musica_db", type=float, default=-20)
ap.add_argument("--crf", default="18"); ap.add_argument("--fps", type=int, default=24)
a = ap.parse_args()
FF = shutil.which("ffmpeg") or sys.exit("ffmpeg não encontrado")
planos = json.load(open(a.planos, encoding="utf-8"))["planos"]

tmp = tempfile.mkdtemp()
n = 0; esperado = None; relatorio = []
for p in planos:
    d = os.path.join(a.render, p["id"]); info = json.load(open(os.path.join(d, "info.json")))
    if esperado is not None and info["frame_inicial"] != esperado:
        print(f"AVISO: {p['id']} começa no frame {info['frame_inicial']}, esperado {esperado} (buraco/sobreposição)")
    quadros = sorted(f for f in os.listdir(d) if f.startswith("fr_") and f.endswith(".png"))
    if len(quadros) != info["frames"]:
        sys.exit(f"{p['id']}: {len(quadros)} quadros renderizados, esperado {info['frames']} — render incompleto")
    for q in quadros:
        n += 1
        src, dst = os.path.abspath(os.path.join(d, q)), os.path.join(tmp, f"q_{n:06d}.png")
        try:
            os.link(src, dst)          # link físico: instantâneo e funciona no Windows sem administrador
        except OSError:
            shutil.copy(src, dst)
    esperado = info["frame_inicial"] + info["frames"]
    relatorio.append(f"{p['id']}: frames {info['frame_inicial']}–{esperado - 1} ({info['frames'] / a.fps:.2f} s)")

dur = n / a.fps
filtro = "[1:a]aresample=48000,aformat=channel_layouts=stereo,apad[voz]"
entradas = ["-framerate", str(a.fps), "-i", os.path.join(tmp, "q_%06d.png"), "-i", a.narracao]
if a.musica:
    entradas += ["-stream_loop", "-1", "-i", a.musica]
    filtro += (f";[2:a]aresample=48000,aformat=channel_layouts=stereo,volume={a.musica_db}dB[mus]"
               ";[voz]asplit=2[v1][vk];[mus][vk]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=500[duck]"
               ";[duck]equalizer=f=2500:t=q:w=1.2:g=-3[mus2];[v1][mus2]amix=inputs=2:normalize=0[mix]")
    final = "[mix]"
else:
    final = "[voz]"
filtro += f";{final}atrim=0:{dur:.3f},loudnorm=I=-14:TP=-1:LRA=11[aout]"
filtro += ";[0:v]scale=trunc(iw/2)*2:trunc(ih/2)*2[vout]"   # libx264 exige largura/altura pares
cmd = [FF, "-v", "error", "-y"] + entradas + ["-filter_complex", filtro, "-map", "[vout]", "-map", "[aout]",
       "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k",
       "-movflags", "+faststart", "-t", f"{dur:.3f}", a.saida]
subprocess.run(cmd, check=True)
shutil.rmtree(tmp)
print("\n".join(relatorio)); print(f"total: {n} frames = {dur:.2f} s → {a.saida}")
