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

## Como renderizar no seu PC (Windows)

Faça uma vez:
1. Instale **Git**, **Python 3** e **ffmpeg**. No PowerShell:
   `winget install Git.Git Python.Python.3.12 Gyan.FFmpeg` (depois feche e abra o PowerShell de novo).
2. Baixe o **Blender 4.0.2** (a versão em que os scripts foram testados; a partir da 4.2 o motor EEVEE mudou e o
   visual pode sair diferente): https://download.blender.org/release/Blender4.0/ → `blender-4.0.2-windows-x64.zip`.
   Descompacte, por exemplo, em `C:\Blender-4.0.2`.
3. Baixe o projeto e os áudios (duas pastas lado a lado):
   ```
   cd $HOME\Documents
   git clone https://github.com/blastxx93-commits/Canal-historia-3D canal-historia-3d
   git clone -b assets --single-branch https://github.com/blastxx93-commits/Canal-historia-3D canal-historia-3d-assets
   ```

Para renderizar:
```
cd $HOME\Documents\canal-historia-3d
git pull
python renderizar.py ep01-doutor-destino gancho --blender "C:\Blender-4.0.2\blender.exe"
```
- Padrão = `rapida` (1280x720, sem desfoque de movimento): é o modo para notebook. `--qualidade final` = 1080p
  (lento em placa integrada). `--qualidade previa` = 640x360, só para conferir.
- Para os áudios novos: `cd ..\canal-historia-3d-assets; git pull; cd ..\canal-historia-3d`.
- Depois do render: `py finalizar.py ep01-doutor-destino` coloca a trilha (com ducking) e entrega em 2K/24 fps
  (`render\ep01-doutor-destino\ep01-doutor-destino_FINAL.mp4`). Créditos da trilha para a descrição:
  `episodios\ep01-doutor-destino\creditos_trilha.txt`.
- Deixe o notebook **na tomada**, em modo **Desempenho máximo** (Configurações > Sistema > Energia).
- O script mostra o tempo por frame de cada plano; se for interrompido, rode de novo que ele continua de onde parou.
- O vídeo sai em `render\ep01-doutor-destino\gancho_final.mp4`.
