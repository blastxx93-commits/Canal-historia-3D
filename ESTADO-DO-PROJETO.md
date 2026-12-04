# Estado do projeto (atualizado em 03/12/2026)

Resumo para retomar o trabalho em qualquer sessão. Regras fixas em `REGRAS-DO-CANAL.md`.

## O canal
- Nome: **a definir** (provisório "Canal História 3D"). Repositório: `canal-historia-3d`.
- Formato: animação 3D estilo cartoon cabeçudo, "a história completa" de personagens, em português, 10–15 min, 16:9.
- Produção: tudo montado por script no Blender (personagens, cenários, câmera); **render final no PC do dono**;
  montagem, legendas e mixagem feitas pelo Claude.

## Decisões tomadas
| Tema | Decisão |
|---|---|
| Personagem do EP01 | Doutor Destino **estilizado** (dono ciente do risco com a Marvel); nada de material oficial |
| Referência 1 (vídeo "History of Doctor Doom") | ritmo e câmera base; análise em `referencias/analise-doctor-doom-camera.md` |
| Referência 2 (vídeo vertical enviado) | **só a direção de câmera**; nada de visual, personagens, história, legendas ou composições dele |
| Direção | três camadas: base lenta e viva (~60 %), ênfase (~30 %), set pieces (1–2 por capítulo); marcas no roteiro |
| Destino × Doombots | variantes diferentes no mesmo arquivo: Doombot sem capa, verde apagado, olhos vermelhos, rosto sem expressão, luz no peito |
| Trilha | só bibliotecas **gratuitas e liberadas** (Biblioteca de Áudio do YouTube, domínio público com gravação livre, efeitos CC0); cues por momento; nunca competir com a voz; tudo sincronizado pela narração |
| Duração EP01 | ~10,8 min (1.510 palavras); gancho enxugado para ~53 s |
| Data de oportunidade | *Vingadores: Doomsday* estreia em **18/12/2026** |

## Arquivos
| Arquivo | O que é |
|---|---|
| `blender/lib.py` | base: materiais, primitivas, tecido (capuz/capa), keyframes lineares, render (compatível com versões novas do Blender) |
| `blender/model_sheet.py` | folha de modelo: `blender -b -P blender/model_sheet.py -- destino <saida> 100 [doombot\|lado_a_lado]` |
| `blender/chars/destino.py` | Doutor Destino (aprovado, v3) e variante Doombot |
| `blender/chars/humano.py` | construtor de humanos por ficha (cabelo, barba, roupa, acessórios, expressão, escala) |
| `blender/chars/elenco.py` | fichas do elenco do EP01 (10 personagens) |
| `blender/elenco_sheet.py` | foto de elenco + retratos: `blender -b -P blender/elenco_sheet.py -- <saida> 60` |
| `agent/` + `.github/workflows/narrar.yml` | agente de narração Fish Audio (PT-BR) + transcrição palavra a palavra; `agent/extrair_narracao.py` gera `narracao/*.txt` do roteiro |
| `blender/cenarios/acampamento.py` | acampamento cigano, `build("noite"\|"dia")`: tendas em cúpula, carroça-casa, fogueira e lanternas com tremulação, pinheiros, montanhas, céu |
| `blender/cenarios/comum.py` | peças comuns: fogo que tremula, pinheiros, floresta, montanhas, céus, chão, neve caindo |
| `blender/cenarios/castelo.py` | castelo da Latvéria: `exterior` (penhasco, torres, estandartes) e `trono` (sala do trono, braseiros verdes) |
| `blender/cenarios/laboratorio.py` | laboratório da universidade com a máquina (`normal` / `ligada`) |
| `blender/cenarios/montanha.py` | montanha nevada (`tempestade` com neve caindo / `amanhecer`) |
| `blender/cenarios/mosteiro.py` | mosteiro no Tibete (`exterior`) e a `forja` com a máscara na bigorna |
| `blender/cenarios/vila.py` | praça da vila com estátua de bronze do Destino e Doombots (`dia` / `tarde`) |
| `blender/cenarios/inferno.py` | portal do inferno, rio de lava, Mefisto em silhueta (`portal` / `libertacao`) |
| `blender/cenarios/espaco.py` | planeta Terra estilizado + `latlon()` para marcar lugares (Latvéria, Nova York) |
| `blender/texturas/` | mapa da Terra gerado do Natural Earth (domínio público) + script gerador |
| `agent/reparar_narracao.py` | reparo por frase: gera de novo só a frase com defeito e encaixa nas pausas |
| `blender/cenario_preview.py` | prévia de cenário em 3 ângulos com personagens: `blender -b -P blender/cenario_preview.py -- acampamento noite <saida> 40` |
| `agent/checar_narracao.py`, `agent/limpar_narracao.py`, `agent/qc_loop.py` | controle de qualidade da narração: limpa, checa som e fala contra o roteiro, refaz capítulo com defeito; relatório em `qc/` |
| `episodios/<ep>/pronuncia.json` | grafias fonéticas para a voz (nomes estrangeiros) |
| `blender/demos/camera_dinamica.py` | demo técnica: close nos olhos → grua revelando anel de Doombots → crash zoom com motion blur e dutch |
| `episodios/ep01-doutor-destino/roteiro.md` | roteiro PT-BR com indicações de cena, marcas de câmera e checagem de fatos |
| `episodios/ep01-doutor-destino/trilha.md` | plano de trilha: cues, desenho de som, sincronia, mixagem, lista de busca |
| `referencias/` | análises das duas referências e folhas de aprovação (Destino v3, Destino × Doombot) |

Branch de trabalho: `ep01-roteiro`; unido ao `main` em 04/12/2026 (avanço direto) com autorização do dono.

## Pendências
1. ~~Fatos a conferir~~ — confirmados.
2. **Aprovação final do roteiro** pelo dono.
3. **Narração**: agente pronto (branch `ep01-roteiro`; textos em `episodios/ep01-doutor-destino/narracao/`).
   GitHub Actions da conta está BLOQUEADO por cobrança (04/12/2026); a narração foi gerada nesta sessão (chave da Fish
   salva no ambiente). Voz NARRADOR, velocidade 0,85; 11 capítulos ≈ 9,5 min; todos aprovados no QC depois de
   reparos por frase (cap. 3 e 5) e do gancho da 2ª geração. Saída no branch `assets` (narração, palavras, qc).
4. **Música**: depois da narração, o dono baixa 2–3 opções por cue (lista em `trilha.md`) e envia.
5. **Modelagem**: elenco **aprovado** (`referencias/elenco_ep01_v1.jpg`). Acampamento **aprovado**; os outros 7 cenários prontos
   em prévia (castelo, laboratório, montanha, mosteiro/forja, vila, inferno, espaço). Faltam Doutor Estranho, trono cósmico,
   armadura de Homem de Ferro do Destino, efeitos (explosão, magia), rótulos e cartela Inscreva-se. Lista original: elenco e cenários listados no fim do roteiro (Victor criança e jovem, Werner, Cynthia,
   Barão, soldados, Reed jovem, monges, Mefisto, Doutor Estranho, Valéria, Kristoff, figurantes; acampamento,
   montanha nevada, castelo, universidade/laboratório, mosteiro + forja, praça, portal do inferno, espaço).
6. **Lista de planos**: gancho PRONTO como piloto (`planos_gancho.json`, 12 planos, 49,2 s, render `blender/render_plano.py`,
   prévia 640x360 renderizada nesta sessão — contato em `referencias/gancho_previa_v1_contato.jpg`). Falta: aprovação do dono,
   rótulos/legendas, trilha do M1, e as listas dos capítulos 1–9.
7. **Teste de render no PC do dono** para medir o tempo por frame em 1080p.
8. **Nome do canal**.
9. ~~Unir `ep01-roteiro` ao `main`~~ — feito.

## Sprint de entrega (prazo do dono: amanhã)
- Narração v3 frase por frase (agent/narrar_frases.py), 11 capítulos, QC 0 críticos (detector "som fora do texto").
- Planos de TODOS os capítulos via agent/gerar_planos.py + episodios/ep01-doutor-destino/decupagem/*.py (~160 planos),
  conferidos por folha de contato (agent/conferir_planos.sh).
- Render: notebook do dono (Ryzen 7 5825U, Radeon integrada) em modo `rapida` (1280x720, sem motion blur), do começo
  para o fim; servidor renderiza de trás para frente (agent/render_servidor.sh) e publica video/<parte>_rapida.mp4 no
  branch assets; `python renderizar.py ep01-doutor-destino episodio` junta tudo.
- Pendente: trilha (dono baixa), legendas/rótulos (versão 2).
