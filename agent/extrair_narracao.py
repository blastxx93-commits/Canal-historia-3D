#!/usr/bin/env python3
"""Extrai do roteiro só o texto narrado, um arquivo por seção, para o agente de voz.

Lê episodios/<ep>/roteiro.md e grava episodios/<ep>/narracao/chNN_<nome>.txt.
Ignora títulos, indicações de cena (_[...]_), separadores e tudo a partir de "## Checagem".
Uso: python3 agent/extrair_narracao.py ep01-doutor-destino
"""
import os, re, sys, unicodedata

ep = sys.argv[1]
base = os.path.join("episodios", ep)
txt = open(os.path.join(base, "roteiro.md"), encoding="utf-8").read()
txt = re.split(r"\n## (Checagem|O que precisa)", txt)[0]
secoes = re.split(r"\n## ", txt)[1:]


def slug(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "_", s).strip("_")[:28]


out = os.path.join(base, "narracao"); os.makedirs(out, exist_ok=True)
for f in os.listdir(out):
    if f.endswith(".txt"):
        os.remove(os.path.join(out, f))
cap = 0
for sec in secoes:
    titulo, corpo = sec.split("\n", 1)
    titulo = re.sub(r"\(.*?\)", "", titulo).strip()
    m = re.match(r"CAP[IÍ]TULO (\d+)\s*[—-]\s*(.*)", titulo)
    if m:
        cap = int(m.group(1)); nome = f"ch{cap:02d}_{slug(m.group(2))}"
    elif titulo.startswith("GANCHO"):
        nome = "ch00_gancho"
    elif titulo.startswith("CTA"):
        nome = f"ch{cap:02d}b_cta_meio"
    elif titulo.startswith("FINAL"):
        cap += 1; nome = f"ch{cap:02d}_final"
    else:
        cap += 1; nome = f"ch{cap:02d}_{slug(titulo)}"
    paragrafos, atual = [], []
    for linha in corpo.split("\n"):
        l = linha.strip()
        if not l or l.startswith(("_[", "---", "#")):
            if atual:
                paragrafos.append(" ".join(atual)); atual = []
            continue
        atual.append(l)
    if atual:
        paragrafos.append(" ".join(atual))
    texto = "\n\n".join(paragrafos).strip()
    if texto:
        open(os.path.join(out, nome + ".txt"), "w", encoding="utf-8").write(texto + "\n")
        print(f"{nome}: {len(texto.split())} palavras")
