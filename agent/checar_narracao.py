#!/usr/bin/env python3
"""Controle de qualidade da narração (vozes de IA costumam ter falhas): som e fala.

Para cada capítulo, compara o áudio com o texto do roteiro e procura:
  SOM  — distorção (clipping), estalos/glitches, chiado ou zumbido nos silêncios, saltos de volume,
         voz "quebrando" (salto brusco de tom), silêncios estranhos, corte no início/fim.
  FALA — palavras puladas, repetidas, trocadas ou ininteligíveis (transcrição × roteiro), palavras esticadas,
         trechos rápidos/lentos demais.
Gera <saida>/qc_<capitulo>.md + qc_resumo.md + qc.json. Sai com código 2 se houver defeito crítico.

Uso: python3 agent/checar_narracao.py <pasta_audio> <pasta_textos> <saida> [--model small] [--so ch00_gancho]
"""
import argparse, difflib, glob, json, os, re, shutil, subprocess, unicodedata
import numpy as np

ap = argparse.ArgumentParser()
ap.add_argument("audio_dir"); ap.add_argument("text_dir"); ap.add_argument("out_dir")
ap.add_argument("--model", default="small"); ap.add_argument("--lang", default="pt")
ap.add_argument("--so", default="")
ap.add_argument("--pron", default="", help="pronuncia.json do episódio (aceita a grafia fonética como certa)")
ap.add_argument("--modelo2", default="medium", help="transcritor maior para a 2ª opinião dos críticos ('' desliga)")
a = ap.parse_args()
os.makedirs(a.out_dir, exist_ok=True)
FF = shutil.which("ffmpeg")
if not FF:
    import imageio_ffmpeg
    FF = imageio_ffmpeg.get_ffmpeg_exe()
SR = 44100


def load(path, sr=SR):
    raw = subprocess.run([FF, "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype=np.float32).copy()


def db(x):
    return 20 * np.log10(np.maximum(x, 1e-9))


def ts(t):
    return f"{int(t // 60)}:{t % 60:05.2f}"


HESITACOES = {"hum", "hmm", "hm", "mh", "mhm", "ah", "eh", "uh", "um", "ahn", "ehh", "humm", "aham"}


def norm(w):
    w = unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]", "", w)


def por_extenso(palavras):
    """'60' → 'sessenta' (a transcrição escreve números em algarismos; o roteiro, por extenso)."""
    try:
        from num2words import num2words
    except ImportError:
        return palavras
    out = []
    for w in palavras:
        m = re.fullmatch(r"(\d+)([.,!?]*)", w)
        if m:
            out += num2words(int(m.group(1)), lang="pt_BR").replace("-", " ").split()
        else:
            out.append(w)
    return out


def nomes_proprios(texto):
    """Dica para a transcrição: só os nomes próprios (o texto inteiro faria a IA 'pular' o que já leu)."""
    nomes = re.findall(r"\b[A-ZÀ-Ý][\wÀ-ÿ]+(?:\s(?:von|van|de|da|do|del)?\s?[A-ZÀ-Ý][\wÀ-ÿ.]+)*", texto)
    nomes = [n for n in nomes if " " in n or n not in COMUNS] + [k for k in PRON if k in texto]
    return ", ".join(dict.fromkeys(nomes))[:220]


COMUNS = {"Ele", "Ela", "Mas", "E", "O", "A", "Os", "As", "Um", "Uma", "Em", "No", "Na", "Num", "Hoje", "Já", "Por",
          "Para", "Que", "Se", "Com", "Sem", "Até", "Depois", "Durante", "Quando", "Talvez", "Afinal", "Agora", "Antes"}


# ------------------------------------------------------------------ SOM
def check_som(x):
    out = []
    hop = int(0.02 * SR); n = len(x) // hop
    fr = x[:n * hop].reshape(n, hop); rms = np.sqrt((fr ** 2).mean(1)); rdb = db(rms)
    fala = rdb > (np.percentile(rdb, 90) - 30)                      # quadros com voz
    # distorção
    clip = np.flatnonzero(np.abs(x) >= 0.995)
    if len(clip) > 3:
        grupos = np.split(clip, np.flatnonzero(np.diff(clip) > SR * 0.05) + 1)
        for g in grupos[:10]:
            out.append(("crítico", g[0] / SR, f"distorção (clipping): {len(g)} amostras no teto"))
    # estalos: salto entre amostras muito acima do normal local (fora do padrão da fala)
    d = np.abs(np.diff(x)); loc = np.convolve(d, np.ones(441) / 441, mode="same") + 1e-6
    picos = np.flatnonzero((d > 0.25) & (d > 12 * loc))
    if len(picos):
        grupos = np.split(picos, np.flatnonzero(np.diff(picos) > SR * 0.03) + 1)
        for g in grupos[:15]:
            out.append(("crítico", g[0] / SR, f"estalo/glitch (salto de {d[g].max():.2f} entre amostras)"))
    # ruído nos silêncios (chiado) e zumbido de rede (50/60 Hz)
    sil = ~fala
    sil[:5] = sil[-5:] = False
    piso = None
    if sil.sum() > 10:
        piso = float(np.median(rdb[sil]))
        if piso > -55:
            out.append(("crítico" if piso > -45 else "aviso", 0, f"ruído de fundo alto nos silêncios: {piso:.0f} dBFS (ideal < -60)"))
        seg = fr[sil].ravel()[: SR * 10]
        if len(seg) > SR:
            spec = np.abs(np.fft.rfft(seg * np.hanning(len(seg)))); f = np.fft.rfftfreq(len(seg), 1 / SR)
            for hz in (50, 60):
                band = (f > hz - 2) & (f < hz + 2); viz = (f > hz - 15) & (f < hz + 15) & ~band
                if band.any() and db(spec[band].max()) - db(np.median(spec[viz])) > 20:
                    out.append(("aviso", 0, f"zumbido de {hz} Hz nos silêncios"))
    # silêncios internos longos e cortes
    t = 0
    corrida = 0
    for i, s in enumerate(sil):
        corrida = corrida + 1 if s else 0
        if corrida == int(1.6 / 0.02):
            out.append(("aviso", (i - corrida) * 0.02, "silêncio interno acima de 1,6 s"))
    if rdb[:3].max() > np.percentile(rdb[fala], 30) if fala.any() else False:
        out.append(("crítico", 0, "áudio começa no meio de um som (corte no início)"))
    if fala.any() and rdb[-3:].max() > np.percentile(rdb[fala], 30):
        out.append(("crítico", len(x) / SR, "áudio termina no meio de um som (corte no fim)"))
    # saltos de volume entre frases (janelas de 1,5 s só com voz)
    w = int(1.5 / 0.02); niveis = []
    for k in range(0, n - w, w):
        m = fala[k:k + w]
        if m.sum() > w * 0.4:
            niveis.append((k * 0.02, float(np.mean(rdb[k:k + w][m]))))
    for (t0, l0), (t1, l1) in zip(niveis, niveis[1:]):
        if abs(l1 - l0) > 7:
            out.append(("aviso", t1, f"salto de volume de {l1 - l0:+.0f} dB entre trechos"))
    # voz "quebrando": salto brusco de tom dentro de um trecho contínuo de voz
    try:
        import librosa
        y = load_cache.get("16k")
        f0, vflag, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000, frame_length=1024, hop_length=320)
        st = 12 * np.log2(np.where(vflag, f0, np.nan) / 100)
        dj = np.abs(np.diff(st))
        for i in np.flatnonzero(dj > 8)[:10]:
            if vflag[i] and vflag[i + 1]:
                out.append(("aviso", i * 0.02, f"voz quebra: salto de {dj[i]:.0f} semitons"))
    except Exception as e:  # librosa ausente: segue sem esta checagem
        out.append(("info", 0, f"checagem de tom não rodou ({type(e).__name__})"))
    return out, piso


# ------------------------------------------------------------------ FALA
def check_fala(path, texto, model):
    out = []
    y16 = load_cache["16k"]
    dica = nomes_proprios(texto) or None
    segs, info = model.transcribe(y16, language=a.lang, word_timestamps=True, beam_size=5, vad_filter=False,
                                  condition_on_previous_text=False, initial_prompt=dica)
    ouvidas = []
    for s_ in segs:
        for w in (s_.words or []):
            partes = por_extenso([w.word.strip()])
            for k, p_ in enumerate(partes):
                ouvidas.append((p_, w.start, w.end, w.probability))
    roteiro = por_extenso(re.findall(r"[\wÀ-ÿ'.-]+", texto))
    A = [norm(w) for w in roteiro]; B = [norm(w[0]) for w in ouvidas]
    sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)

    def quando(j):
        return ouvidas[min(j, len(ouvidas) - 1)][1] if ouvidas else 0

    def vozeado(t0, t1):
        """Fração do trecho com voz (tom). Hesitação 'hum' é vozeada; respiração é sopro sem tom."""
        try:
            import librosa
            seg = y16[int(max(0, t0 - 0.05) * 16000): int((t1 + 0.05) * 16000)]
            if len(seg) < 1600:
                return 1.0
            _, vf, _ = librosa.pyin(seg, fmin=60, fmax=400, sr=16000, frame_length=1024, hop_length=160)
            return float(np.mean(vf))
        except Exception:
            return 1.0

    def confirma_pulada(i1, i2, j1):
        """Re-escuta só o trecho onde as palavras deveriam estar; devolve True se elas realmente faltam."""
        t0 = ouvidas[j1 - 1][2] - 0.6 if j1 > 0 else 0.0
        t1 = ouvidas[j1][1] + 0.6 if j1 < len(ouvidas) else len(y16) / 16000
        clip = y16[int(max(0, t0) * 16000): int(t1 * 16000)]
        if len(clip) < 1600:
            return True
        sg, _ = model.transcribe(clip, language=a.lang, beam_size=5, vad_filter=False, condition_on_previous_text=False)
        ouvido = norm(" ".join(por_extenso(" ".join(x.text for x in sg).split())))
        alvo = "".join(A[i1:i2])
        if not alvo:
            return False
        acerto = difflib.SequenceMatcher(a=alvo, b=ouvido).find_longest_match(0, len(alvo), 0, len(ouvido)).size
        return acerto / len(alvo) < 0.7

    mapa = {}  # índice do roteiro -> (início, fim) da palavra ouvida correspondente
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            for k in range(i2 - i1):
                mapa[i1 + k] = (ouvidas[j1 + k][1], ouvidas[j1 + k][2])

    def janela(i1, i2):
        """Trecho esperado (com 2 palavras de cada lado) e seu intervalo de tempo no áudio."""
        lo, hi = max(0, i1 - 2), min(len(roteiro), i2 + 2)
        antes = [mapa[i][0] for i in range(lo, -1, -1) if i in mapa][:1]
        depois = [mapa[i][1] for i in range(hi - 1, len(roteiro)) if i in mapa][:1]
        t0 = antes[0] if antes else 0.0
        t1 = depois[0] if depois else len(y16) / 16000
        return " ".join(roteiro[lo:hi]), max(0.0, t0 - 0.25), t1 + 0.25

    def nome_proprio(texto_span):
        ws = [w for w in texto_span.split() if w]
        return ws and all(w[:1].isupper() for w in ws) or texto_span.strip(" .,") in PRON

    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op == "equal":
            continue
        ra, ob = " ".join(roteiro[i1:i2]), " ".join(w[0] for w in ouvidas[j1:j2])
        parecido = difflib.SequenceMatcher(a="".join(A[i1:i2]), b="".join(B[j1:j2])).ratio()
        if op == "replace" and PRON:
            fon = norm("".join(PRON.get(w, w) for w in [" ".join(roteiro[i1:i2])]))
            if difflib.SequenceMatcher(a=fon, b="".join(B[j1:j2])).ratio() >= 0.7:
                continue  # a voz leu a grafia fonética, como planejado
        if op == "replace" and parecido >= 0.7:
            continue  # grafia diferente da transcrição (nomes estrangeiros etc.), mas soa igual
        if op == "replace" and max(len("".join(A[i1:i2])), len("".join(B[j1:j2]))) <= 2:
            continue  # palavras de 1–2 letras que soam iguais ("há" × "a", "e" × "é")
        curta = max(len("".join(A[i1:i2])), len("".join(B[j1:j2]))) <= 3
        if op == "delete":
            if confirma_pulada(i1, i2, j1):
                elisao = len("".join(A[i1:i2])) <= 2 and i1 > 0 and roteiro[i1 - 1][-1:].lower() in "aeiouáéíóúâêôãõ"
                if elisao:
                    out.append(("aviso", quando(j1), f"palavra curta colada à anterior (elisão natural?): «{ra}»"))
                else:
                    out.append(("crítico", quando(j1), f"palavra(s) pulada(s): «{ra}»", janela(i1, i2)))
        elif op == "insert":
            rep = any(B[j] in A[max(0, i1 - 3):i1 + 3] for j in range(j1, j2))
            hesit = any(B[j] in HESITACOES for j in range(j1, j2))
            if hesit and vozeado(ouvidas[j1][1], ouvidas[j2 - 1][2]) < 0.35:
                out.append(("aviso", quando(j1), f"respiração audível (não é hesitação): «{ob}»"))
                continue
            out.append(("aviso" if curta and not rep and not hesit else "crítico", quando(j1),
                        f"{'hesitação' if hesit else ('repetição' if rep else 'palavra a mais')}: «{ob}»", janela(i1, i1)))
        elif (i2 - i1) >= 3 and (j2 - j1) < 0.6 * (i2 - i1):
            out.append(("crítico", quando(j1), f"trecho engolido/cortado: roteiro «{ra}» → ouvido «{ob}»", janela(i1, i2)))
        else:
            grav = "crítico" if parecido < 0.45 and not curta and not nome_proprio(ra) else "aviso"
            out.append((grav, quando(j1), f"trocada/mal pronunciada: roteiro «{ra}» → ouvido «{ob}»", janela(i1, i2)))
    # pronúncia duvidosa, palavras esticadas, ritmo
    durs = []
    for w, s, e, p in ouvidas:
        letras = max(1, len(norm(w))); durs.append((e - s) / letras)
        if p < 0.2 and len(norm(w)) > 2:
            out.append(("aviso", s, f"pronúncia duvidosa (confiança {p:.2f}): «{w}»"))
    if durs:
        med = float(np.median(durs))
        for (w, s, e, p), d in zip(ouvidas, durs):
            if d > 3.5 * med and e - s > 0.6:
                out.append(("aviso", s, f"palavra esticada ({e - s:.1f} s): «{w}»"))
    frases, atual = [], []
    for item in ouvidas:
        atual.append(item)
        if item[0].endswith((".", "?", "!")):
            frases.append(atual); atual = []
    for f in frases:
        dur = f[-1][2] - f[0][1]
        if len(f) >= 5 and dur > 1.5:
            wpm = len(f) / dur * 60
            if wpm > 215 or wpm < 100:
                out.append(("aviso", f[0][1], f"ritmo {'rápido' if wpm > 215 else 'lento'} ({wpm:.0f} palavras/min)"))
    ritmo = len(ouvidas) / (ouvidas[-1][2] - ouvidas[0][1]) * 60 if len(ouvidas) > 2 else 0
    # som FORA das palavras: risada, balbucio, sílabas inventadas pela voz entre as frases (a transcrição ignora isso)
    hop = 160
    fr = np.lib.stride_tricks.sliding_window_view(np.pad(y16, (320, 320)), 640)[::hop]
    nv = db(np.sqrt((fr ** 2).mean(axis=1)))
    tt = np.arange(len(nv)) * hop / 16000
    dentro = np.zeros(len(tt), bool)
    for _, s, e, _ in ouvidas:
        dentro |= (tt >= s - 0.12) & (tt <= e + 0.12)
    fora = (nv > -36) & ~dentro
    i = 0
    while i < len(tt):
        if not fora[i]:
            i += 1; continue
        j = i
        while j < len(tt) and fora[j:j + 6].any():
            j += 1
        t0, t1 = tt[i], tt[j - 1]; i = j
        if t1 - t0 < 0.15:
            continue
        # re-escuta isolada: se for só o fim de uma palavra do roteiro (ex.: número longo), descarta
        clip = np.concatenate([np.zeros(8000, np.float32), y16[int(t0 * 16000): int(t1 * 16000) + 1], np.zeros(8000, np.float32)])
        sg, _ = (segunda() if a.modelo2 else model).transcribe(clip, language=a.lang, vad_filter=False,
                                                              condition_on_previous_text=False)
        ouvido = [norm(w) for w in " ".join(x.text for x in sg).split() if norm(w)]
        perto = {norm(w[0]) for w in ouvidas if abs(w[1] - t0) < 3}
        if ouvido and all(w in perto or w.isdigit() for w in ouvido):
            continue
        antes = [w for w in ouvidas if w[2] <= t0 + 0.05 and t0 - w[2] < 0.6]
        if antes and (re.search(r"\d", antes[-1][0]) or sum(1 for w in ouvidas if w[1:3] == antes[-1][1:3]) > 1):
            continue   # cauda de número longo ("mil novecentos e sessenta e dois"): a transcrição corta a palavra antes
        out.append(("crítico" if t1 - t0 >= 0.3 else "aviso", t0,
                    f"som fora do texto ({t1 - t0:.2f} s){': ouvido «' + ' '.join(ouvido) + '»' if ouvido else ''}"
                    " — risada/balbucio/sílaba inventada"))
    # 2ª opinião: cada crítico de fala é re-ouvido por um transcritor maior, só no trecho; se ele ouvir o roteiro, cai
    final = []
    for item in out:
        if item[0] == "crítico" and len(item) == 4 and a.modelo2:
            esperado, t0, t1 = item[3]
            clip = y16[int(t0 * 16000): int(t1 * 16000)]
            ok = False
            if len(clip) > 3200:
                sg, _ = segunda().transcribe(clip, language=a.lang, beam_size=5, vad_filter=False,
                                             condition_on_previous_text=False, initial_prompt=nomes_proprios(esperado) or None)
                ouvido2 = norm(" ".join(por_extenso(" ".join(x.text for x in sg).split())))
                alvos = [norm("".join(por_extenso(esperado.split())))]
                if PRON:
                    fon = esperado
                    for k_, v_ in PRON.items():
                        fon = fon.replace(k_, v_)
                    alvos.append(norm("".join(por_extenso(fon.split()))))
                ok = max(difflib.SequenceMatcher(a=al, b=ouvido2).ratio() for al in alvos) >= 0.82
            if ok:
                final.append(("info", item[1], item[2] + " — descartado: a 2ª escuta ouviu o roteiro certo"))
                continue
            final.append(("crítico", item[1], item[2] + (" — confirmado pela 2ª escuta" if len(clip) > 3200 else "")))
        else:
            final.append(item[:3])
    return final, ouvidas, ritmo


_M2 = None
def segunda():
    global _M2
    if _M2 is None:
        _M2 = WhisperModel(a.modelo2, device="cpu", compute_type="int8")
    return _M2


# ------------------------------------------------------------------ principal
PRON = {}
if a.pron and os.path.exists(a.pron):
    PRON = json.load(open(a.pron, encoding="utf-8"))
from faster_whisper import WhisperModel
model = WhisperModel(a.model, device="cpu", compute_type="int8")
so = {x for x in a.so.split(",") if x}
resumo, tudo, critico = [], {}, False
audios = sorted(glob.glob(os.path.join(a.audio_dir, "*.flac")) + glob.glob(os.path.join(a.audio_dir, "*.wav"))
                + glob.glob(os.path.join(a.audio_dir, "*.mp3")))
vistos = set()
for path in audios:
    nome = os.path.splitext(os.path.basename(path))[0]
    if nome in vistos or (so and nome not in so):
        continue
    vistos.add(nome)
    tpath = os.path.join(a.text_dir, nome + ".txt")
    texto = open(tpath, encoding="utf-8").read() if os.path.exists(tpath) else ""
    x = load(path); load_cache = {"16k": load(path, 16000)}
    som, piso = check_som(x)
    fala, ouvidas, ritmo = check_fala(path, texto, model) if texto else ([("aviso", 0, "texto do roteiro não encontrado")], [], 0)
    itens = sorted(som + fala, key=lambda r: (r[0] != "crítico", r[1]))
    nc = sum(1 for r in itens if r[0] == "crítico"); na = sum(1 for r in itens if r[0] == "aviso")
    critico |= nc > 0
    dur = len(x) / SR
    lu = subprocess.run([FF, "-hide_banner", "-i", path, "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                        capture_output=True, text=True).stderr
    m = re.search(r'"input_i"\s*:\s*"([-\d.]+)"', lu); lufs = float(m.group(1)) if m else None
    linhas = [f"# QC da narração — {nome}", "",
              f"Duração {dur:.1f} s · ritmo {ritmo:.0f} palavras/min · volume {lufs} LUFS · ruído de fundo "
              f"{'%.0f dBFS' % piso if piso is not None else 'n/d'}", "",
              f"**{'REPROVADO' if nc else ('APROVADO com avisos' if na else 'APROVADO')}** — {nc} crítico(s), {na} aviso(s)", ""]
    if itens:
        linhas += ["| Tempo | Gravidade | Problema |", "|---|---|---|"]
        linhas += [f"| {ts(t)} | {g} | {msg} |" for g, t, msg in itens if g != "info" or "2ª escuta" in msg]
    open(os.path.join(a.out_dir, f"qc_{nome}.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
    tudo[nome] = dict(duracao=dur, ritmo=ritmo, lufs=lufs, ruido=piso, criticos=nc, avisos=na,
                      itens=[dict(gravidade=g, tempo=round(t, 2), problema=msg) for g, t, msg in itens])
    resumo.append(f"| {nome} | {dur:.1f} s | {'❌ reprovado' if nc else ('⚠️ avisos' if na else '✅ ok')} | {nc} | {na} |")
    print(f"{nome}: {nc} crítico(s), {na} aviso(s)", flush=True)

open(os.path.join(a.out_dir, "qc_resumo.md"), "w", encoding="utf-8").write(
    "# QC da narração — resumo\n\n| Capítulo | Duração | Resultado | Críticos | Avisos |\n|---|---|---|---|---|\n"
    + "\n".join(resumo) + "\n")
json.dump(tudo, open(os.path.join(a.out_dir, "qc.json"), "w"), ensure_ascii=False, indent=1)
raise SystemExit(2 if critico else 0)
