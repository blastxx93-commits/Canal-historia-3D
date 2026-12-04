#!/usr/bin/env python3
"""Gera a lista de planos de um capítulo a partir de uma DECUPAGEM curta (episodios/<ep>/decupagem/<cap>.py).

A decupagem lista os planos em ordem; cada um diz em que frase começa, onde está, quem aparece, qual enquadramento
base e qual movimento. O gerador:
  - acha a palavra-âncora na transcrição (palavras/<cap>.words.json) — robusto a narração refeita;
  - aplica o MOVIMENTO (gramática do canal) sobre o enquadramento base, com rolagem alternada;
  - SNAP/olhos/magia etc. ancorados em palavras pelo texto ("em": "embaixo").

Formato de um plano na decupagem (dict):
  ancora: começo da frase/trecho onde o plano começa (ex.: "Num acampamento de ciganos")
  cen: "modulo:variante"
  cam: (pos, alvo, lente)  — enquadramento base (pode usar strings com pts[...] / V(...))
  mov: push | recua | grua_sobe | grua_desce | orbita_e | orbita_d | crash | escala | dutch | deriva | parado | tilt_sobe
  forca: intensidade do movimento (padrão 1.0)
  pers: [(nome, (x,y,z), rz) ou dict]
  snap: "palavra" → zoom seco de 4 frames nessa palavra (×1.7 na lente)
  ev: lista de eventos do render_plano, com "em": "palavra" no lugar de índice
  extra: dict copiado no plano (luz_rosto, exposicao, tremor com "em", fstop...)
Uso: python3 agent/gerar_planos.py <ep> <cap> <palavras.json>
"""
import importlib.util, json, math, os, re, sys, unicodedata

EP, CAP, WJ = sys.argv[1:4]
RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "episodios", EP)
spec = importlib.util.spec_from_file_location("dec", os.path.join(RAIZ, "decupagem", CAP + ".py"))
dec = importlib.util.module_from_spec(spec); spec.loader.exec_module(dec)
W = json.load(open(WJ, encoding="utf-8"))
norm = lambda w: re.sub(r"[^a-z0-9]", "", unicodedata.normalize("NFKD", w.lower()).encode("ascii", "ignore").decode())
NW = [norm(w["w"]) for w in W]


def num_norm(txt):
    out = []
    for w in txt.split():
        if re.fullmatch(r"\W*\d+\W*", w):
            out.append(norm(w))
        else:
            out.append(norm(w))
    return [x for x in out if x]


def acha(txt, desde=0):
    """Primeira posição ≥ desde onde a transcrição 'soa como' o texto (tolerante a grafias: Mephisto, Bem -vindo)."""
    import difflib
    alvo = "".join(num_norm(txt))
    for lim in (0.86, 0.75):
        for i in range(desde, len(NW)):
            cand = "".join(NW[i:i + 12])[:len(alvo)]
            if cand[:1] == alvo[:1] and difflib.SequenceMatcher(None, alvo, cand).ratio() >= lim:
                return i
    sys.exit(f"[{CAP}] âncora não encontrada depois da palavra {desde}: «{txt}»")


def vec(v):
    return v if isinstance(v, str) else f"V({v[0]:.3f}, {v[1]:.3f}, {v[2]:.3f})"


def lerp(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def rot_z(p, c, graus):
    a = math.radians(graus); x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a), p[2])


def movimento(mov, pos, alvo, lente, f, roll0):
    """Devolve as chaves de câmera (t 0..1) para um movimento sobre o enquadramento base."""
    if isinstance(pos, str) or isinstance(alvo, str):   # expressões: só movimentos de lente/rolagem
        return [dict(t=0, pos=pos, alvo=alvo, lente=lente, roll=roll0, curva="linear"),
                dict(t=1, pos=pos, alvo=alvo, lente=lente * (1 + 0.12 * f), roll=-roll0, curva="linear")]
    d = math.dist(pos, alvo)
    K = lambda t, p, a=alvo, l=lente, r=roll0, c="linear": dict(t=t, pos=vec(p), alvo=vec(a), lente=round(l, 1), roll=round(r, 2), curva=c)
    if mov == "push":
        return [K(0, pos), K(1, lerp(pos, alvo, 0.16 * f), r=-roll0)]
    if mov == "recua":
        return [K(0, lerp(pos, alvo, 0.16 * f)), K(1, pos, r=-roll0)]
    if mov == "grua_sobe":
        p0 = (pos[0], pos[1], pos[2] - 0.35 * d * f)
        return [K(0, p0, a=(alvo[0], alvo[1], alvo[2] - 0.15 * d * f), c="expo_out"), K(1, pos)]
    if mov == "grua_desce":
        p0 = (pos[0], pos[1], pos[2] + 0.35 * d * f)
        return [K(0, p0, c="seno"), K(1, pos, r=roll0 * 0.5)]
    if mov in ("orbita_e", "orbita_d"):
        g = (14 if mov == "orbita_e" else -14) * f
        return [K(0, rot_z(pos, alvo, -g / 2)), K(1, rot_z(pos, alvo, g / 2), r=-roll0)]
    if mov == "crash":   # segura, e no último terço avança rápido (expo_in) para perto
        return [K(0, pos), K(0.62, lerp(pos, alvo, 0.05), c="expo_in"), K(1, lerp(pos, alvo, 0.55 * f), l=lente * 1.15, r=roll0 * 2)]
    if mov == "escala":  # começa perto e recua revelando o tamanho (expo_out)
        return [K(0, lerp(pos, alvo, 0.6 * f), c="expo_out"), K(1, pos, r=0)]
    if mov == "dutch":
        return [K(0, pos, r=9 * (1 if roll0 >= 0 else -1)), K(1, lerp(pos, alvo, 0.12 * f), r=12 * (1 if roll0 >= 0 else -1))]
    if mov == "tilt_sobe":
        return [K(0, pos, a=(alvo[0], alvo[1], alvo[2] - 0.4 * d * f), c="seno"), K(1, pos)]
    if mov == "parado":
        return [K(0, pos), K(1, lerp(pos, alvo, 0.03), r=roll0 * 0.5)]
    # deriva: deslize lateral lento
    lado = (-(alvo[1] - pos[1]) / d, (alvo[0] - pos[0]) / d, 0)
    s = 0.07 * d * f
    return [K(0, (pos[0] - lado[0] * s, pos[1] - lado[1] * s, pos[2])),
            K(1, (pos[0] + lado[0] * s, pos[1] + lado[1] * s, pos[2]), r=-roll0)]


planos, pos_ant = [], 0
for n, d in enumerate(dec.PLANOS):
    ini = 0 if n == 0 else acha(d["ancora"], pos_ant)
    pos_ant = ini
    fim = acha(dec.PLANOS[n + 1]["ancora"], ini + 1) if n + 1 < len(dec.PLANOS) else len(W)
    em = lambda txt: acha(txt, ini) if acha(txt, ini) < max(fim, ini + 1) else acha(txt, ini)
    pos, alvo, lente = d.get("cam", ((0, -5, 1), (0, 0, 1), 35))
    roll0 = (1.5 if n % 2 == 0 else -1.5) * d.get("roll", 1.0)
    cam = movimento(d.get("mov", "deriva"), pos, alvo, lente, d.get("forca", 1.0), roll0)
    if "camera" in d:   # câmera escrita à mão (planos especiais)
        cam = [dict(k) for k in d["camera"]]
        for k in cam:
            if "em" in k:
                k["palavra"] = acha(k.pop("em"), ini)
    if d.get("snap"):   # zoom seco ancorado numa palavra, depois segura
        i = em(d["snap"]); base = dict(cam[-1]); cam = [k for k in cam if k["t"] == 0]
        cam[0]["curva"] = "linear"
        a1 = dict(base, palavra=i, desloc=-1, curva="expo_in"); a1.pop("t")
        a2 = dict(base, palavra=i, desloc=3, lente=round(base["lente"] * d.get("snap_x", 1.45), 1), curva="linear"); a2.pop("t")
        a3 = dict(a2, desloc=0); a3.pop("palavra"); a3.pop("desloc"); a3["t"] = 1; a3["roll"] = base["roll"] * 1.5
        cam += [a1, a2, a3]
    pers = []
    for p in d.get("pers", []):
        if isinstance(p, dict):
            q = dict(p); q["loc"] = vec(q["loc"]); pers.append(q)
        else:
            pers.append({"nome": p[0], "loc": vec(p[1]), "rz": p[2]})
    evs = []
    for e in d.get("ev", []):
        e = dict(e)
        if "em" in e:
            e["palavra"] = em(e.pop("em"))
        for k in ("onde", "para"):
            if k in e and isinstance(e[k], (tuple, list)):
                e[k] = vec(e[k])
        evs.append(e)
    P = {"id": f"{dec.PREFIXO}{n + 1:02d}", "inicio": ini, "cenario": d["cen"],
         "nota": " ".join(w["w"] for w in W[ini:min(fim, ini + 14)]) + " — " + d.get("mov", "deriva"),
         "personagens": pers, "eventos": evs, "camera": cam}
    for k, v in d.get("extra", {}).items():
        if k == "tremor":
            v = [dict(t, palavra=em(t.pop("em"))) if "em" in t else t for t in (dict(x) for x in v)]
        if k == "luz_rosto":
            v = {kk: (vec(vv) if kk in ("pos", "alvo") else vv) for kk, vv in v.items()}
        P[k] = v
    planos.append(P)

saida = os.path.join(RAIZ, f"planos_{dec.PARTE}.json")
json.dump({"capitulo": CAP, "duracao": round(W[-1]["e"] + 0.6, 2), "nota": "gerado por agent/gerar_planos.py", "planos": planos},
          open(saida, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
for p in planos:
    t0 = W[p["inicio"]]["s"]
    print(f"{p['id']} {t0:6.2f}s  {p['cenario']:22s} {p['nota'][:80]}")
print(f"{len(planos)} planos → {saida}")
