#!/usr/bin/env python3
"""Ciclo de qualidade da narração: limpa → checa → se houver defeito crítico, gera de novo (até N vezes) e
fica com a melhor versão. Roda no GitHub Actions logo depois do agent/tts.py.

Entrada: <out>/<ep>/narration_audio/<cap>.flac e <out>/<ep>/texto_falado/<cap>.txt (gerados pelo tts.py).
Saída:   narration_audio/<cap>.flac (limpo e aprovado), audio/<cap>.mp3, qc/qc_<cap>.md, qc/qc_resumo.md, qc/qc.json
Uso: python3 agent/qc_loop.py <ep> --out ../out [--only ch00_gancho] [--tentativas 3] [--speed 1.0]
"""
import argparse, glob, json, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import tts  # reaproveita synth() e ffmpeg()

ap = argparse.ArgumentParser()
ap.add_argument("episode"); ap.add_argument("--out", default="assets_out"); ap.add_argument("--only", default="")
ap.add_argument("--tentativas", type=int, default=3); ap.add_argument("--speed", type=float, default=1.0)
a = ap.parse_args()
base = os.path.join(a.out, a.episode)
full, small, falado, qc = (os.path.join(base, d) for d in ("narration_audio", "audio", "texto_falado", "qc"))
os.makedirs(qc, exist_ok=True)
FF = tts.ffmpeg()
key, voice = os.environ.get("FISH_API_KEY", "").strip(), os.environ.get("FISH_VOICE_ID", "").strip()
model = os.environ.get("FISH_MODEL", "").strip() or "s2.1-pro"
only = {x for x in a.only.split(",") if x}
textos = os.path.join(HERE, "..", "episodios", a.episode, "narracao")            # texto original do roteiro
pron = os.path.join(HERE, "..", "episodios", a.episode, "pronuncia.json")         # grafias fonéticas aceitas


def avaliar(cap, flac):
    """Limpa e checa um candidato; devolve (pontuação, dados do qc, caminho limpo)."""
    d = os.path.join(base, "_cand", f"{cap}_{os.path.basename(os.path.dirname(flac))}")
    shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    limpo = os.path.join(d, cap + ".flac")
    subprocess.run([sys.executable, os.path.join(HERE, "limpar_narracao.py"), flac, limpo], check=True)
    rel = os.path.join(d, "qc")
    subprocess.run([sys.executable, os.path.join(HERE, "checar_narracao.py"), d, textos, rel, "--so", cap,
                    "--pron", pron])
    dados = json.load(open(os.path.join(rel, "qc.json")))[cap]
    return (dados["criticos"], dados["avisos"]), dados, limpo, rel


resumo = []
for orig in sorted(glob.glob(os.path.join(full, "*.flac"))):
    cap = os.path.splitext(os.path.basename(orig))[0]
    if only and cap not in only:
        continue
    os.makedirs(os.path.join(base, "_t1"), exist_ok=True)
    primeiro = os.path.join(base, "_t1", cap + ".flac"); shutil.copy(orig, primeiro)
    melhor = avaliar(cap, primeiro); tent = 1
    while melhor[0][0] > 0 and tent < a.tentativas and key and voice:
        tent += 1
        print(f"{cap}: {melhor[0][0]} defeito(s) crítico(s) → gerando de novo (tentativa {tent})", flush=True)
        texto = open(os.path.join(falado, cap + ".txt"), encoding="utf-8").read()
        wav = tts.synth(key, voice, model, texto, a.speed)
        dt = os.path.join(base, f"_t{tent}"); os.makedirs(dt, exist_ok=True)
        cand = os.path.join(dt, cap + ".flac"); tmp = cand[:-5] + ".wav"
        open(tmp, "wb").write(wav)
        subprocess.run([FF, "-v", "error", "-y", "-i", tmp, cand], check=True); os.remove(tmp)
        novo = avaliar(cap, cand)
        if novo[0] < melhor[0]:
            melhor = novo
    (crit, avis), dados, limpo, rel = melhor
    shutil.copy(limpo, os.path.join(full, cap + ".flac"))
    subprocess.run([FF, "-v", "error", "-y", "-i", limpo, "-ac", "1", "-ar", "16000", "-c:a", "libmp3lame", "-b:a", "48k",
                    os.path.join(small, cap + ".mp3")], check=True)
    shutil.copy(os.path.join(rel, f"qc_{cap}.md"), os.path.join(qc, f"qc_{cap}.md"))
    estado = "❌ precisa de revisão" if crit else ("⚠️ aprovado com avisos" if avis else "✅ aprovado")
    resumo.append(dict(capitulo=cap, tentativas=tent, criticos=crit, avisos=avis, estado=estado, duracao=dados["duracao"]))
    print(f"{cap}: {estado} ({tent} tentativa(s))", flush=True)

for d in glob.glob(os.path.join(base, "_t*")) + glob.glob(os.path.join(base, "_cand")):
    shutil.rmtree(d, ignore_errors=True)
linhas = ["# QC da narração — resumo", "", "| Capítulo | Duração | Tentativas | Críticos | Avisos | Resultado |",
          "|---|---|---|---|---|---|"]
linhas += [f"| {r['capitulo']} | {r['duracao']:.1f} s | {r['tentativas']} | {r['criticos']} | {r['avisos']} | {r['estado']} |"
           for r in resumo]
open(os.path.join(qc, "qc_resumo.md"), "w", encoding="utf-8").write("\n".join(linhas) + "\n")
json.dump(resumo, open(os.path.join(qc, "qc.json"), "w"), ensure_ascii=False, indent=1)
