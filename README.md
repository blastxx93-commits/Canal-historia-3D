# Canal História 3D (nome provisório)

Canal brasileiro de animação 3D estilo cartoon: a história completa de personagens, em português.
Vídeos de 10 a 15 min. Personagens estilizados próprios do canal; nada de material oficial (imagens, cenas, trilhas).

## Estrutura
```
blender/
  lib.py            materiais, primitivas, cascas de tecido, render, regra de keyframe linear
  model_sheet.py    folha de modelo (frente, 3/4, perfil, close) de um personagem
  chars/            um arquivo por personagem (build(loc) monta e devolve o empty raiz)
episodios/          um diretório por vídeo: roteiro, narração, lista de planos
referencias/        análises de referência e folhas de aprovação
```

## Fluxo de um episódio
1. Pesquisa e roteiro PT-BR (gancho forte, capítulos com mini-ganchos).
2. Narração (Fish Audio) + transcrição palavra a palavra.
3. Lista de planos ancorada nas frases.
4. Modelagem (uma vez por personagem/cenário, reaproveitável) — aprovação pela folha de modelo.
5. Animação + câmera por script (regras em `referencias/analise-doctor-doom-camera.md`, seção 5).
6. Render no PC do dono (Blender + GPU).
7. Montagem: narração, trilha, rótulos, legendas, -14 LUFS.

## Folha de modelo
```
blender -b -P blender/model_sheet.py -- destino saida/destino 100
```
