# EP01 — Trilha sonora e desenho de som

Tempos estimados pelo roteiro (~150 palavras/min + pausas). Os tempos finais saem da narração gravada,
pela transcrição palavra a palavra; nada é posicionado "no olho".

## 1. Mapa de trilhas (cue sheet)

| Cue | Trecho | ~Tempo | Clima | Instrumentação de busca | Entrada / saída | Batidas de sincronia |
|---|---|---|---|---|---|---|
| **M1** | Gancho | 0:00–1:14 | épico sombrio, tensão crescente | orquestra grave, coro masculino baixo, percussão taiko, pulsação de sintetizador | entra seca no primeiro frame; **corta em silêncio** 1 compasso antes de "vamos abrir a história completa" | impacto no SNAP dos olhos; sobe a cada pergunta aberta |
| **M2** | Cap. 1 — o filho da bruxa | 1:14–2:32 | folclore do Leste Europeu, mistério, calor de fogueira | violino solo, címbalo (cimbalom), acordeão, contrabaixo em pizzicato | entra no CRASH da Latvéria; vira escura em "chama um demônio" | grave + coro reverso no Mefisto |
| **M3** | Cap. 2 — a noite na neve | 2:32–3:40 | luto, frio, perseguição → silêncio | cordas lentas, piano esparso, vento; trecho de perseguição com percussão de cavalos | cordas sobem na fuga; **só vento** em "o pai, não"; volta em piano nas duas promessas | swell na GRUA da montanha |
| **M4** | Cap. 3 — o gênio e o rival | 3:40–4:55 | curiosidade inteligente → tensão → explosão | pizzicato e relojoaria (tique-taque), sintetizador analógico, cordas em ostinato acelerando | acelera do "laboratório escondido" até o botão; **corte total** no frame da explosão | riser de 2 compassos terminando no SNAP; explosão = SFX, não música |
| CTA | Pedido de inscrição do meio | 4:55–5:14 | respiro | reaproveita o zumbido final do M4 em volume baixo | — | — |
| **M5** | Cap. 4 — a máscara | 5:14–6:02 | místico, ritual, forja | drones graves, tigelas tibetanas, trompas longas, martelos de forja como percussão | entra no GRUA do mosteiro; **pausa total** de 2 s antes dos olhos acenderem | acorde maior-menor no SNAP dos olhos |
| **M6** | Cap. 5 — o trono | 6:02–8:03 | marcha imperial, poder, ameaça elegante | metais graves, caixa militar, órgão, cordas em staccato | entra na troca do rei pelo Destino; muda de humor (mais leve, irônico) no raio encolhedor; mais quente no Kristoff | batida da caixa nos passos dos Doombots |
| **M7** | Cap. 6 — a dívida com o Diabo | 8:03–8:51 | infernal → redenção → frieza | coro sombrio, órgão, sintetizador distorcido; piano e cordas na libertação da mãe | entra na TRANSIÇÃO-MOV pelo chão; vira cordas suaves na libertação; esfria em Valéria | — |
| **M8** | Cap. 7 — deus, herói, dono do mundo | 8:51–9:51 | cósmico, gigantesco, moderno | orquestra completa + sintetizadores grandes, percussão híbrida | entra no CRASH do Surfista; clímax no trono cósmico; respiro no Homem de Ferro; sobe no cinema | hits nas datas (1981, 2015, 2025, 2026) |
| **M9** | Final — o rosto | 9:51–10:40 | íntimo, revelação, melancolia | piano solo, violoncelo, uma única nota de coro | **começa do silêncio**; para tudo 1 compasso antes da cicatriz; acorde final em "forjou a máscara" | a máscara dissolve no tempo do acorde |
| **M10** | Encerramento | 10:40–11:00 | tema do Destino em versão final | M1 resolvido, sem tensão | sobe forte quando a voz termina; fade com o logo | — |

**Tema recorrente:** escolher no M1 uma melodia curta (4–5 notas) que seja "a cara do Destino" e reaparecer
nela em M5 (máscara), M6 (trono) e M10 (final), em outros arranjos. Na prática: uma faixa com versões
alternativas (biblioteca com stems/versões), ou a mesma tonalidade em cues diferentes.

## 2. Desenho de som (camada separada da música)

- **Whoosh** em toda GRUA e CRASH, com o pico do som **no frame do pouso**, não no começo do movimento.
- **Impacto grave** em cada SNAP; **riser** de 1–2 s antes dos set pieces.
- **Ambiência** contínua por cenário: fogueira e vento no acampamento, nevasca, laboratório (zumbido elétrico),
  forja, salão do trono (eco), inferno (rumor grave), espaço (tom baixo).
- **Foley** dos personagens: passos metálicos do Destino (diferentes dos passos dos Doombots), capa, servos dos robôs.
- **Silêncio é efeito:** antes da explosão, antes dos olhos acenderem e antes da cicatriz.

## 3. Como tudo fica sincronizado

1. **Narração primeiro.** A narração é gerada e transcrita palavra a palavra. Esse arquivo de tempos é o relógio de tudo.
2. **Linha do tempo única** (`episode.json`): cada plano ancorado numa palavra; os keyframes de câmera do Blender
   são gerados a partir desses tempos (frame = segundo × 24). O pouso de cada CRASH/SNAP cai na sílaba forte.
3. **Grade de compassos da música:** cada faixa é analisada (andamento e tempos fortes).
   - Cortes e trocas de cue acontecem **no tempo forte** mais próximo do ponto do roteiro.
   - Se o tempo forte e a palavra ficarem a mais de ~150 ms, ajusta-se a música (estica/encolhe até ±3 %, sem mudar o tom)
     ou desloca-se a pausa entre frases da narração; nunca a palavra.
   - Loops e encurtamentos sempre em fim de frase musical (4 ou 8 compassos).
4. **Efeitos** posicionados pelo frame do evento visual, com o pico alinhado.
5. **Uma só renderização de áudio** gerada a partir da mesma linha do tempo do vídeo: não existe ajuste manual
   separado que possa sair de sincronia.

## 4. Mixagem: a trilha nunca compete com a voz

| Elemento | Com narração | Sem narração (pausas, set pieces) |
|---|---|---|
| Voz | referência (alvo final -14 LUFS do vídeo, pico -1 dBTP) | — |
| Música | ~18–22 dB abaixo da voz, com **ducking** automático (ataque ~40 ms, retorno ~500 ms) | sobe até ~6–8 dB abaixo do nível da voz |
| Música (frequências) | **corte de 2–4 dB entre 1 e 4 kHz** só enquanto há voz (faixa de inteligibilidade da fala) | sem corte |
| Melodia | com stems: melodia principal desligada ou baixa sob a voz, entra nas pausas | melodia completa |
| Efeitos | -20 a -28 dB, nunca sobre palavra-chave | podem ser altos nos set pieces |
| Ambiência | -30 dB ou menos | -24 dB |

Conferência final: medição de loudness por capítulo, checagem de picos e audição em fone e em alto-falante de celular.

## 5. De onde vem a música — decisão: **bibliotecas gratuitas, faixas liberadas**

"Sem direitos autorais" na prática = faixa com licença que permite usar e **monetizar** no YouTube sem reclamação.
Só entram faixas destas fontes, nesta ordem de preferência:

| Fonte | Por quê | Cuidado |
|---|---|---|
| **Biblioteca de Áudio do YouTube** (YouTube Studio → Biblioteca de áudio) | do próprio YouTube: não gera reclamação de direitos | usar o filtro **"Atribuição não obrigatória"**; se a faixa pedir atribuição, o crédito vai na descrição |
| **Clássicos em domínio público** (compositor morto há mais de 70 anos **e** gravação liberada, ex.: Musopen) | qualidade orquestral real, de graça | a **gravação** também precisa ser livre; gravações de terceiros podem receber reclamação de Content ID (contestável, mas melhor evitar) |
| Efeitos sonoros: Biblioteca do YouTube (aba Efeitos sonoros) e Freesound **só com filtro CC0** | grátis e sem atribuição | nada de efeito com licença "NC" (não comercial) |

Fica fora: músicas de filmes/jogos/artistas, "sem copyright" de canais aleatórios, licenças NC ou ND, IA.
Toda faixa usada entra em `creditos.csv` (faixa, autor, fonte, licença, link) — a montagem confere antes de gerar o vídeo.

### Lista de busca por cue

Na Biblioteca do YouTube, filtros sugeridos: **Gênero** Cinematográfico (ou o indicado), **Humor** indicado,
**Duração** acima de 2 min, **Atribuição não obrigatória**. Baixe 2–3 opções por cue; eu escolho pela análise de andamento
e encaixe. Se faltar opção, um cue pode reaproveitar faixa de outro em trecho diferente (sem problema ter poucas faixas).

| Cue | Busca na Biblioteca do YouTube | Alternativa em domínio público |
|---|---|---|
| M1 Gancho | Cinematográfico · Sombrio / Dramático · palavras: *epic, dark, trailer* | Verdi — *Requiem: Dies Irae* |
| M2 Acampamento | Cinematográfico ou World · Misterioso · palavras: *violin, folk, gypsy, eastern* | Monti — *Csárdás* (parte lenta inicial) |
| M3 Neve | Cinematográfico · Triste · palavras: *strings, piano, sad, winter* | Chopin — Prelúdio op. 28 nº 4 |
| M4 Laboratório | Cinematográfico · Dramático / Inspirador · palavras: *tension, build, clock, suspense* | Grieg — *Na Gruta do Rei da Montanha* (acelera sozinha até o clímax) |
| M5 Tibete / forja | Ambiente · Calmo / Sombrio · palavras: *drone, meditation, bowls, mystic* | — |
| M6 Trono | Cinematográfico · Dramático · palavras: *march, empire, brass, villain* | — |
| M7 Inferno | Cinematográfico · Sombrio · palavras: *choir, dark, horror* | Mussorgsky — *Uma Noite no Monte Calvo* |
| M8 Cósmico | Cinematográfico · Inspirador / Dramático · palavras: *epic, space, hybrid* | — |
| M9 Final | Clássico ou Cinematográfico · Triste · palavras: *piano, emotional, solo* | Satie — *Gnossienne nº 1* |
| M10 Encerramento | mesma faixa do M1 (trecho final ou versão alternativa) | — |
| Efeitos | Efeitos sonoros: *whoosh, impact, riser, wind, fire, forge, explosion, footsteps metal* | Freesound (CC0) |

Envio: coloque os arquivos com o nome do cue (ex.: `M2_opcao1.mp3`), em qualquer formato. Prefira WAV quando a
biblioteca oferecer.
