#!/usr/bin/env bash
# Renderiza 1 quadro (2/3 do plano) de cada plano em baixa resolução e monta uma folha de contato.
# Uso: agent/conferir_planos.sh <planos.json> <palavras.json> <saida_dir> [paralelo=2]
P="$1"; W="$2"; O="$3"; J="${4:-2}"; mkdir -p "$O"
cd "$(dirname "$0")/.."
python3 -c "import json;print('\n'.join(p['id'] for p in json.load(open('$P'))['planos']))" | \
  xargs -P"$J" -I{} sh -c "xvfb-run -a blender -b -P blender/render_plano.py -- '$P' {} '$W' '$O' 25 4 --still --um --sem-blur >'$O/{}.log' 2>&1 || echo ERRO {}"
i=0; rm -f "$O"/_c_*.png
for d in $(python3 -c "import json;print(' '.join(p['id'] for p in json.load(open('$P'))['planos']))"); do
  f=$(ls "$O/$d"/still_*.png 2>/dev/null | head -1)
  if [ -n "$f" ]; then ffmpeg -v error -y -i "$f" -vf "scale=480:270,drawtext=text='$d':x=8:y=8:fontsize=22:fontcolor=yellow:box=1:boxcolor=black@0.6" "$O/_c_$(printf %03d $i).png"; i=$((i+1)); fi
done
ffmpeg -v error -y -framerate 1 -i "$O/_c_%03d.png" -vf "tile=4x$(( (i+3)/4 ))" -frames:v 1 "$O/contato.jpg" && echo "folha: $O/contato.jpg ($i planos)"
