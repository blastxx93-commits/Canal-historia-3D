#!/usr/bin/env python3
"""Narração FRASE POR FRASE, com várias tomadas por frase e escolha automática da mais limpa.

Por quê: gerações longas da Fish às vezes "inventam" som entre as frases (risada, balbucio, sílabas soltas) e
esganiçam a voz. Gerações curtas erram muito menos, e quando uma tomada sai ruim só ela é descartada.

Cada tomada é avaliada por:
  - texto: a transcrição (Whisper medium) tem de bater com a frase (≥ 92 %);
  - som estranho: energia fora das palavras transcritas (risada, balbucio, respiração alta, clique) ≤ 0,12 s;
  - voz esganiçada: trechos com tom > 1,55× o tom mediano da voz;
  - ritmo: perto de 155 palavras/min.
As frases escolhidas são unidas com pausas fixas (frase 0,45 s, parágrafo 0,85 s) e volume igualado, e o arquivo
final passa pela limpeza (limpar_narracao.py).

Uso: python3 agent/narrar_frases.py ep01-doutor-destino ch00_gancho --out <dir> [--tomadas 6] [--speed 0.85]
Saída: <out>/<ep>/narration_audio/<cap>.flac, <out>/<ep>/frases/<cap>/ (todas as tomadas + relatorio.md)
"""
import argparse, difflib, json, os, re, shutil, subprocess, sys, unicodedata
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tts

ap = argparse.ArgumentParser()
ap.add_argument("episode"); ap.add_argument("capitulo"); ap.add_argument("--out", default="assets_out")
ap.add_argument("--tomadas", type=int, default=6); ap.add_argument("--speed", type=float, default=0.85)
ap.add_argument("--min_tomadas", type=int, default=2, help="gera pelo menos isto por frase, mesmo se a 1ª for boa")
ap.add_argument("--refazer", default="", help="índices de frases a gerar de novo (ex.: 10,19): apaga as tomadas e exige 3")
a = ap.parse_args()
REFAZER = {int(x) for x in a.refazer.split(",") if x.strip()}
SR = 24000
FF = tts.ffmpeg()
key, voice = os.environ.get("FISH_API_KEY", "").strip(), os.environ.get("FISH_VOICE_ID", "").strip()
model = os.environ.get("FISH_MODEL", "").strip() or "s2.1-pro"
if not key or not voice:
    sys.exit("Defina FISH_API_KEY e FISH_VOICE_ID")
EP = os.path.join(HERE, "..", "episodios", a.episode)
pron_p = os.path.join(EP, "pronuncia.json")
pron = json.load(open(pron_p, encoding="utf-8")) if os.path.exists(pron_p) else {}
texto = open(os.path.join(EP, "narracao", a.capitulo + ".txt"), encoding="utf-8").read().strip()
base = os.path.join(a.out, a.episode); pasta = os.path.join(base, "frases", a.capitulo)
os.makedirs(pasta, exist_ok=True); os.makedirs(os.path.join(base, "narration_audio"), exist_ok=True)


def load(path):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", w)


def palavras(t):
    from num2words import num2words
    out = []
    for w in t.split():
        m = re.fullmatch(r"\W*(\d+)\W*", w)
        out += num2words(int(m.group(1)), lang="pt_BR").replace("-", " ").split() if m else [w]
    return [x for x in (norm(w) for w in out) if x]


def frases(t):
    """[(frase, fim_de_paragrafo)]"""
    res = []
    for par in [p.strip() for p in re.split(r"\n\s*\n", t) if p.strip()]:
        fs = [f.strip() for f in re.split(r"(?<=[.!?])\s+", par.replace("\n", " ")) if f.strip()]
        res += [(f, i == len(fs) - 1) for i, f in enumerate(fs)]
    return res


def apara(x, lim_db=-45):
    e = np.convolve(x ** 2, np.ones(240) / 240, "same")
    idx = np.where(10 * np.log10(e + 1e-12) > lim_db)[0]
    if not len(idx):
        return x
    i0, i1 = max(0, idx[0] - int(0.03 * SR)), min(len(x), idx[-1] + int(0.06 * SR))
    y = x[i0:i1].copy(); f = int(0.01 * SR)
    y[:f] *= np.linspace(0, 1, f); y[-f:] *= np.linspace(1, 0, f)
    return y


_wm = None


def whisper():
    global _wm
    if _wm is None:
        os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
        from faster_whisper import WhisperModel
        _wm = WhisperModel("medium", compute_type="int8")
    return _wm


def avalia(x, frase):
    import librosa
    pad = np.zeros(int(0.5 * SR), np.float32)
    x16 = librosa.resample(np.concatenate([pad, x, pad]), orig_sr=SR, target_sr=16000)
    seg, _ = whisper().transcribe(x16, language="pt", vad_filter=False, condition_on_previous_text=False,
                                  word_timestamps=True, beam_size=5)
    ws = [w for s in seg for w in s.words]
    ouvido = " ".join(w.word for w in ws)
    alvo, got = palavras(frase), palavras(ouvido)
    sim = difflib.SequenceMatcher(None, alvo, got).ratio()
    # som fora das palavras
    hop = 160
    db = 20 * np.log10(librosa.feature.rms(y=x16, frame_length=640, hop_length=hop)[0] + 1e-9)
    t = np.arange(len(db)) * hop / 16000
    dentro = np.zeros(len(t), bool)
    for w in ws:
        dentro |= (t >= w.start - 0.12) & (t <= w.end + 0.12)
    lixo = float(((db > -36) & ~dentro).sum() * hop / 16000)
    # tom esganiçado
    f0, vf, _ = librosa.pyin(x16, fmin=60, fmax=500, sr=16000, hop_length=hop, frame_length=1024)
    v = f0[vf & ~np.isnan(f0)]
    alto = float((v > 1.55 * 160).mean()) if len(v) else 0.0
    ritmo = len(alvo) / (len(x) / SR) * 60
    nota = (1 - sim) * 10 + lixo * 4 + alto * 6 + abs(ritmo - 155) / 155
    ok = sim >= 0.92 and lixo <= 0.12 and alto <= 0.06
    return dict(sim=round(sim, 3), lixo=round(lixo, 2), alto=round(alto, 3), ritmo=round(ritmo), nota=round(nota, 3),
                ok=ok, ouvido=ouvido.strip())


def nivel(x):
    e = np.convolve(x ** 2, np.ones(480) / 480, "same")
    v = e[e > np.percentile(e, 60)]
    return np.sqrt(v.mean()) if len(v) else 1e-3


lista = frases(texto)
rel = [f"# Narração por frases — {a.capitulo}\n", "| # | frase | tomadas | escolhida | texto | som fora | esganiçado | ritmo |",
       "|---|---|---|---|---|---|---|---|"]
escolhidas = []
for i, (f, fim_par) in enumerate(lista):
    falada = tts.aplicar_pronuncia(f, pron)
    tomadas = []
    if i in REFAZER:
        import glob as _g
        for f_ in _g.glob(os.path.join(pasta, f"f{i:02d}_t*.wav")):
            os.remove(f_)
    minimo = 3 if i in REFAZER else a.min_tomadas
    for k in range(a.tomadas):
        arq = os.path.join(pasta, f"f{i:02d}_t{k}.wav")
        if not os.path.exists(arq):
            open(arq, "wb").write(tts.synth(key, voice, model, falada, a.speed))
        x = apara(load(arq)); r = avalia(x, f); r["k"] = k
        tomadas.append((r, x))
        print(f"  frase {i:02d} tomada {k}: {r}", flush=True)
        if i in REFAZER:
            r["ok"] = r["ok"] and r["lixo"] <= 0.03
        if len([1 for rr, _ in tomadas if rr["ok"]]) >= 1 and k + 1 >= minimo:
            break
    r, x = min(tomadas, key=lambda z: (not z[0]["ok"], z[0]["nota"]))
    escolhidas.append((x, fim_par, r))
    aviso = "" if r["ok"] else " ⚠"
    rel.append(f"| {i} | {f[:60]} | {len(tomadas)} | t{r['k']}{aviso} | {r['sim']:.0%} | {r['lixo']:.2f} s | {r['alto']:.0%} | {r['ritmo']} |")
    print(f"frase {i:02d}: escolhida t{r['k']} {'OK' if r['ok'] else 'COM AVISO'} — {f[:50]}", flush=True)

alvo = np.median([nivel(x) for x, _, _ in escolhidas])
partes = []
for j, (x, fim_par, _) in enumerate(escolhidas):
    partes.append(x * np.clip(alvo / nivel(x), 0.5, 2.0))
    if j < len(escolhidas) - 1:
        partes.append(np.zeros(int((0.85 if fim_par else 0.45) * SR), np.float32))
y = np.concatenate(partes)
y = y / max(1.0, np.abs(y).max() / 0.95)
bruto = os.path.join(pasta, "unido.wav")
import soundfile as sf
sf.write(bruto, y, SR)
saida = os.path.join(base, "narration_audio", a.capitulo + ".flac")
subprocess.run([sys.executable, os.path.join(HERE, "limpar_narracao.py"), bruto, saida], check=True)
for d in ("audio", "texto_falado"):
    os.makedirs(os.path.join(base, d), exist_ok=True)
subprocess.run([FF, "-v", "error", "-y", "-i", saida, "-ac", "1", "-ar", "16000", "-c:a", "libmp3lame", "-b:a", "48k",
                os.path.join(base, "audio", a.capitulo + ".mp3")], check=True)
open(os.path.join(base, "texto_falado", a.capitulo + ".txt"), "w", encoding="utf-8").write(tts.aplicar_pronuncia(texto, pron))
ruins = sum(1 for *_, r in escolhidas if not r["ok"])
rel.append(f"\n**{len(lista)} frases · {ruins} com aviso** → `{saida}`")
open(os.path.join(pasta, "relatorio.md"), "w", encoding="utf-8").write("\n".join(rel) + "\n")
print("\n".join(rel))
