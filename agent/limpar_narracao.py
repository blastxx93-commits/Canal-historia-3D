#!/usr/bin/env python3
"""Limpeza automática da narração, sem mexer no timbre da voz.

Remove: ruído grave/DC (passa-altas 70 Hz), zumbido de rede (50/60 Hz e harmônicos), estalos (declick),
chiado de fundo (redução de ruído suave, só se o fundo estiver acima de -62 dBFS) e silêncio sobrando no
início/fim (deixa 0,25 s). Saída em FLAC 44,1 kHz mono.
Uso: python3 agent/limpar_narracao.py <entrada> <saida.flac>
"""
import re, shutil, subprocess, sys

FF = shutil.which("ffmpeg")
if not FF:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
src, dst = sys.argv[1], sys.argv[2]
# medir o fundo (silêncios) para decidir a redução de ruído
st = subprocess.run([FF, "-hide_banner", "-i", src, "-af", "astats=metadata=0:reset=0", "-f", "null", "-"],
                    capture_output=True, text=True).stderr
m = re.findall(r"RMS trough dB:\s*(-?[\d.]+|-inf)", st)
fundo = float(m[-1]) if m and m[-1] != "-inf" else -120.0
filtros = ["highpass=f=70", "bandreject=f=50:w=3", "bandreject=f=60:w=3", "bandreject=f=100:w=3",
           "bandreject=f=120:w=3", "adeclick=w=55:o=75"]
if fundo > -62:
    # redução calibrada pelo fundo medido + portão suave que só age nos silêncios (não corta começo de palavra)
    filtros.append(f"afftdn=nr=20:nf={max(-80, min(-20, fundo)):.0f}:tn=1")
    limiar = 10 ** ((fundo + 16) / 20)
    filtros.append(f"agate=threshold={limiar:.5f}:ratio=4:range=0.02:attack=4:release=150:knee=3")
filtros += ["silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.25",
            "areverse", "silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.25", "areverse",
            "adelay=250|250", "apad=pad_dur=0.3"]  # respiro fixo: 0,25 s antes da primeira palavra, 0,3 s no fim
subprocess.run([FF, "-v", "error", "-y", "-i", src, "-ac", "1", "-ar", "44100", "-af", ",".join(filtros), dst], check=True)
print(f"limpo: {dst} (fundo antes {fundo:.0f} dB{', redução de ruído aplicada' if fundo > -62 else ''})")
