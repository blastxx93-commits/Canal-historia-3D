#!/usr/bin/env bash
# Renderiza partes do episódio no servidor (qualidade rapida, igual à do notebook) e publica o MP4 no branch assets
# (video/<parte>_rapida.mp4). O renderizar.py do notebook usa esses MP4 e pula as partes.
# Uso: agent/render_servidor.sh <ep> <dir_narracao> <dir_trabalho> <parte:capitulo> [<parte:capitulo> ...]
EP="$1"; NARR="$2"; WORK="$3"; shift 3
REPO="$(cd "$(dirname "$0")/.." && pwd)"
for pc in "$@"; do
  P="${pc%%:*}"; C="${pc#*:}"; PL="$REPO/episodios/$EP/planos_$P.json"; W="$NARR/words/$C.words.json"; O="$WORK/$P"
  mkdir -p "$O"; echo "== $P $(date +%T)"
  python3 -c "import json;print('\n'.join(p['id'] for p in json.load(open('$PL'))['planos']))" | \
    xargs -P2 -I{} sh -c "cd '$REPO' && n=\$(python3 -c \"import json,os;f='$O/{}/info.json';print(json.load(open(f))['frames'] if os.path.exists(f) else -1)\"); \
      [ \"\$(ls '$O/{}' 2>/dev/null | grep -c '^fr_')\" = \"\$n\" ] || xvfb-run -a blender -b -P blender/render_plano.py -- '$PL' {} '$W' '$O' 67 12 --sem-blur > '$O/{}.log' 2>&1; echo '   {}' \$(ls '$O/{}' | grep -c '^fr_') frames \$(date +%T)"
  mkdir -p "$WORK/pub/video"
  python3 "$REPO/agent/montar_capitulo.py" "$PL" "$O" "$NARR/narration_audio/$C.flac" "$WORK/pub/video/${P}_rapida.mp4" --crf 20 | tail -1 || { echo "FALHA montagem $P"; continue; }
  (mkdir -p "$WORK/pubroot" && cd "$WORK/pubroot" && rm -f main && ln -s "$REPO" main && \
   bash "$REPO/agent/publish_assets.sh" "$WORK/pub" "$EP" "Servidor: $P renderizado (rapida)" | tail -1)
  rm -rf "$WORK/pub/video"/*
done
echo FIM $(date +%T)
