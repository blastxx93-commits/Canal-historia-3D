# Regras do canal (definidas pelo dono)

## Comunicação
- Falar com o dono sempre em português. Conteúdo do canal em português do Brasil.

## Referências externas
- Referências servem **só para técnica** (no caso da referência 2, só a direção de câmera).
- **Nunca** trazer para o canal: visual, traço, paleta, personagens, história, legendas, roteiro
  ou composições específicas de vídeos de referência. Cada cena é encenada a partir do nosso roteiro.
- Na dúvida se algo é técnica ou conteúdo da referência, perguntar ao dono antes de usar.

## Personagens de terceiros (ex.: Marvel)
- Versões estilizadas próprias do canal; nada de imagem, cena, trilha ou logo oficial.
- Formato de biografia/comentário; títulos e miniaturas nunca parecem produto oficial.

## Formato
- Vídeos de 10 a 15 min, 16:9, render final no PC do dono.
- Câmera em três camadas: base lenta e viva (~60 %), ênfase (~30 %), set pieces (1–2 por capítulo).
  Detalhes em `referencias/analise-direcao-dinamica.md`, seção 3.

## Trilha sonora e som
- Trilha de alta qualidade, com uma faixa (cue) por momento do vídeo e um tema recorrente do personagem.
- A trilha **nunca compete com a narração**: ducking automático, corte na faixa da fala (1–4 kHz) enquanto há voz,
  melodia principal baixa sob a voz quando houver stems; a música cresce nas pausas e nos set pieces.
- **Tudo sincronizado** a partir da narração transcrita palavra a palavra: planos, câmera, trocas de música
  (no tempo forte) e efeitos (pico no frame do evento). Uma única linha do tempo gera vídeo e áudio.
- Fontes de música e efeitos: **só gratuitas e liberadas** (Biblioteca de Áudio do YouTube, domínio público com
  gravação livre, efeitos CC0). Nada com licença NC/ND, nada de IA, nada de trilha de filme/jogo/artista.
  Crédito de cada faixa em `creditos.csv`.
- Volume final: -14 LUFS, pico -1 dBTP. Silêncio é usado como efeito antes das grandes revelações.
- Plano completo do EP01 em `episodios/ep01-doutor-destino/trilha.md`.

## Narração (vozes de IA têm falhas)
- **Gerar sempre FRASE POR FRASE** (`agent/narrar_frases.py`): gerações longas da Fish inventam risadas, balbucios e
  sílabas entre as frases. Cada frase ganha até 6 tomadas e fica a mais limpa; as frases são unidas com pausas fixas.
- O QC reprova **som fora do texto** (energia onde não há palavra do roteiro) — foi o defeito que passou no gancho v1.
- **Toda narração passa pelo controle de qualidade antes de ser usada** (`agent/qc_loop.py`, automático na Action
  "Gerar narração"): limpeza (estalos, chiado, zumbido, silêncio sobrando) + checagem de som e de fala
  (palavras puladas, repetidas, trocadas, mal pronunciadas, esticadas, ritmo) contra o roteiro.
- Capítulo com defeito crítico é gerado de novo (até 3 vezes) e fica a melhor versão. O que continuar com defeito
  é revisado pelo Claude e corrigido (dicionário de pronúncia, ajuste de texto ou nova geração) antes da montagem.
- Voz do canal: **NARRADOR** da biblioteca da Fish (`d0a1020822f64d07905bd4f4cb37fba9`), velocidade **0,85**
  (~155 palavras/min). A chave da Fish fica no ambiente da sessão; a narração pode rodar aqui ou na Action.
- Evitar frases que, faladas rápido, viram outra coisa (ex.: "que acordo a mãe" soa "que a corda mãe").
- Nomes difíceis vão no `episodios/<ep>/pronuncia.json` (grafia fonética só para a voz; o roteiro não muda).
- Relatório em `qc/` no branch `assets`, junto com os áudios.
