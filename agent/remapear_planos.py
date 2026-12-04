#!/usr/bin/env python3
"""Quando a narração é refeita, as posições das palavras mudam. Isto alinha a transcrição antiga com a nova e
corrige "inicio" e "palavra" da lista de planos (e a "duracao").
Uso: python3 agent/remapear_planos.py <planos.json> <palavras_antigas.json> <palavras_novas.json>
"""
import difflib, json, re, sys, unicodedata
pl, wa, wn = sys.argv[1:4]
norm = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
A = [norm(w["w"]) for w in json.load(open(wa))]; N = json.load(open(wn)); B = [norm(w["w"]) for w in N]
mapa = {}
for op, i1, i2, j1, j2 in difflib.SequenceMatcher(None, A, B, autojunk=False).get_opcodes():
    for k in range(i2 - i1):
        mapa[i1 + k] = j1 + min(k, max(0, j2 - j1 - 1))
dados = json.load(open(pl, encoding="utf-8")); mud = []
def troca(d):
    if isinstance(d, dict):
        for k in ("inicio", "palavra"):
            if k in d and isinstance(d[k], int) and mapa.get(d[k], d[k]) != d[k]:
                mud.append(f"{k} {d[k]}→{mapa[d[k]]} ({N[mapa[d[k]]]['w']})"); d[k] = mapa[d[k]]
        for v in d.values(): troca(v)
    elif isinstance(d, list):
        for v in d: troca(v)
troca(dados)
if "duracao" in dados:
    dados["duracao"] = round(N[-1]["e"] + 0.8, 2); mud.append(f"duracao → {dados['duracao']}")
json.dump(dados, open(pl, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("\n".join(mud))
