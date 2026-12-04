#!/usr/bin/env python3
"""Reparo por frase: gera de novo SÓ a(s) frase(s) com defeito e encaixa no lugar, cortando no meio das pausas
naturais, com volume igualado e transição suave. Usado quando um capítulo inteiro segue com defeito depois das
tentativas (ou para não gastar créditos refazendo capítulos longos).

Uso: python3 agent/reparar_narracao.py <capitulo.flac> <texto_falado.txt> <saida.flac> --tempos 54.5,97.9
     (tempos = momentos dos defeitos em segundos, como no relatório do QC)
Precisa de FISH_API_KEY e FISH_VOICE_ID (como o tts.py).
"""
import argparse, difflib, os, re, subprocess, sys, tempfile
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import tts

ap = argparse.ArgumentParser()
ap.add_argument("audio"); ap.add_argument("texto"); ap.add_argument("saida")
ap.add_argument("--tempos", required=True); ap.add_argument("--speed", type=float, default=0.85)
ap.add_argument("--tentativas", type=int, default=4); ap.add_argument("--lang", default="pt")
a = ap.parse_args()
FF = tts.ffmpeg(); SR = 44100
key, voice = os.environ.get("FISH_API_KEY", ""), os.environ.get("FISH_VOICE_ID", "")
model_id = os.environ.get("FISH_MODEL", "").strip() or "s2.1-pro"


def load(path, sr=SR):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def norm(w):
    import unicodedata
    return re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())


from faster_whisper import WhisperModel
asr = WhisperModel("small", device="cpu", compute_type="int8")
x = load(a.audio)
y16 = load(a.audio, 16000)
segs, _ = asr.transcribe(y16, language=a.lang, word_timestamps=True, beam_size=5, condition_on_previous_text=False)
ouv = [(w.word.strip(), w.start, w.end) for s in segs for w in (s.words or [])]
texto = open(a.texto, encoding="utf-8").read().strip()
frases = [f for f in re.split(r"(?<=[.!?])\s+", texto.replace("\n", " ")) if f.strip()]
# índice de palavra do roteiro -> frase; alinhamento roteiro × ouvido
pal, de_frase = [], []
for k, f in enumerate(frases):
    for w in f.split():
        pal.append(norm(w)); de_frase.append(k)
sm = difflib.SequenceMatcher(a=pal, b=[norm(o[0]) for o in ouv], autojunk=False)
tempo_de = {}
for op, i1, i2, j1, j2 in sm.get_opcodes():
    if op == "equal":
        for d in range(i2 - i1):
            tempo_de[i1 + d] = (ouv[j1 + d][1], ouv[j1 + d][2])
lim = []  # (início, fim) de cada frase pelo que foi casado
for k in range(len(frases)):
    idx = [i for i in range(len(pal)) if de_frase[i] == k and i in tempo_de]
    lim.append((tempo_de[idx[0]][0], tempo_de[idx[-1]][1]) if idx else None)

alvo = set()
for t in (float(v) for v in a.tempos.split(",") if v):
    for k, l in enumerate(lim):
        if l and l[0] - 0.8 <= t <= l[1] + 0.8:
            alvo.add(k)
    if not any(l and l[0] - 0.8 <= t <= l[1] + 0.8 for l in lim):  # cai numa pausa/frase não casada: pega as vizinhas
        prox = min((abs((l[0] + l[1]) / 2 - t), k) for k, l in enumerate(lim) if l)[1]; alvo.add(prox)
if not alvo:
    sys.exit("nenhuma frase encontrada nesses tempos")
grupos, atual = [], [min(alvo)]
for k in sorted(alvo)[1:]:
    if k == atual[-1] + 1:
        atual.append(k)
    else:
        grupos.append(atual); atual = [k]
grupos.append(atual)


def meio_da_pausa(t_a, t_b):
    """Ponto mais silencioso entre t_a e t_b (para cortar sem pegar som)."""
    i0, i1 = int(t_a * SR), int(t_b * SR)
    if i1 - i0 < 400:
        return (t_a + t_b) / 2
    seg = x[i0:i1] ** 2; win = int(0.02 * SR)
    e = np.convolve(seg, np.ones(win), mode="same")
    return (i0 + int(np.argmin(e))) / SR


def nivel(sig):
    s = sig[np.abs(sig) > 0.01]
    return float(np.sqrt(np.mean(s ** 2))) if len(s) else 1e-3


out = x.copy(); deslocamento = 0.0
for g in grupos:
    k0, k1 = g[0], g[-1]
    ini = meio_da_pausa(lim[k0 - 1][1] if k0 > 0 and lim[k0 - 1] else max(0, lim[k0][0] - 0.3), lim[k0][0])
    fim = meio_da_pausa(lim[k1][1], lim[k1 + 1][0] if k1 + 1 < len(lim) and lim[k1 + 1] else min(len(x) / SR, lim[k1][1] + 0.4))
    texto_novo = " ".join(frases[k0:k1 + 1])
    melhor = None
    for tent in range(a.tentativas):
        wav = tts.synth(key, voice, model_id, texto_novo, a.speed)
        with tempfile.TemporaryDirectory() as td:
            open(os.path.join(td, "f.wav"), "wb").write(wav)
            subprocess.run([sys.executable, os.path.join(HERE, "limpar_narracao.py"), os.path.join(td, "f.wav"),
                            os.path.join(td, "f.flac")], check=True, capture_output=True)
            novo = load(os.path.join(td, "f.flac"))
        novo16 = np.interp(np.arange(0, len(novo), SR / 16000), np.arange(len(novo)), novo).astype(np.float32)
        sg, _ = asr.transcribe(novo16, language=a.lang, beam_size=5, condition_on_previous_text=False)
        ouvido = norm(" ".join(s.text for s in sg)); esperado = norm(texto_novo)
        nota = difflib.SequenceMatcher(a=esperado, b=ouvido).ratio()
        hes = bool(re.search(r"\b(hum+|hm+|mh+|ah+|eh+|uh+)\b", " ".join(s.text for s in sg).lower()))
        print(f"frases {k0}-{k1} tentativa {tent + 1}: semelhança {nota:.2f}{' (hesitação)' if hes else ''}", flush=True)
        if melhor is None or (not hes and nota > melhor[0]):
            melhor = (nota if not hes else nota - 0.5, novo)
        if nota >= 0.9 and not hes:
            break
    novo = melhor[1]
    # tira o respiro fixo do limpar (0,25 s / 0,3 s) e iguala o volume ao do trecho original
    novo = novo[int(0.2 * SR): len(novo) - int(0.25 * SR)]
    original = x[int(ini * SR): int(fim * SR)]
    novo = novo * (nivel(original) / nivel(novo))
    pausa_a, pausa_b = lim[k0][0] - ini, fim - lim[k1][1]
    peca = np.concatenate([np.zeros(int(max(0.12, pausa_a) * SR)), novo, np.zeros(int(max(0.15, pausa_b) * SR))]).astype(np.float32)
    i0, i1 = int((ini + deslocamento) * SR), int((fim + deslocamento) * SR)
    xf = int(0.015 * SR)  # transições suaves nas emendas
    peca[:xf] *= np.linspace(0, 1, xf); peca[-xf:] *= np.linspace(1, 0, xf)
    out = np.concatenate([out[:i0], peca, out[i1:]])
    deslocamento += len(peca) / SR - (fim - ini)
    print(f"reparado: frases {k0 + 1}-{k1 + 1} ({ini:.2f}–{fim:.2f} s): «{texto_novo[:70]}...»", flush=True)

tmpwav = a.saida + ".tmp.wav"
import soundfile as sf
sf.write(tmpwav, out, SR)
subprocess.run([FF, "-v", "error", "-y", "-i", tmpwav, a.saida], check=True); os.remove(tmpwav)
print("salvo:", a.saida)
