# Modelo 2 — Reels História 2

É o **Reels História (modelo 1)** com efeitos escolhidos de acordo com o roteiro. Usa o mesmo script:
`<skill>/modelos/01-reels-historia/render.py`. Leia primeiro `modelos/01-reels-historia/MODELO.md`
e siga tudo de lá. A diferença é que o plano ganha `efeitos` e `recap`:

| momento da fala | efeito (`efeitos` / `recap`) |
|---|---|
| quando a fala apresenta quem é o paciente | `orbita`: fotos e vídeos da vida dele girando em volta do dentista |
| quando a fala enumera o que o paciente queria | `checklist`: os itens marcam no ritmo da fala, sem cobrir o sorriso |
| palavra forte de virada (ex.: "naturalidade") | `texto_atras`: a palavra gigante atrás da cabeça do dentista |
| antes do print do Instagram | `recap`: a jornada rebobinando (espelho → depois → planejamento → bastidores → antes), 1 a 2 s |

Formato de cada efeito: `efeitos/EFEITOS.md`. Os tempos ficam em segundos da narração, os mesmos da lista de palavras.
Use 3 ou 4 efeitos no vídeo todo, nunca dois ao mesmo tempo.

## Legenda editorial (padrão do modelo 2)

No modelo 2 use `"legenda_estilo": "editorial"` no plano. O script monta tudo sozinho a partir da fala limpa:
- **Formato A:** a palavra-chave do bloco grande, em minúsculas, serifada creme (DM Serif Display 158). Até 3 palavras numa linha fina em cima (Inter Bold 57, alinhada à esquerda) e até 4 embaixo (alinhada à direita da palavra grande).
- **Formato B:** uma linha só, até 5 palavras, centralizada (Inter Bold 62 branca).
- **Palavra-chave:** palavras de ligação valem 0, palavra longa vale mais, palavra forte (sorriso, autoridade, naturalidade…) +4, número +5. Nunca mais de 3 blocos A seguidos.
- **Blocos:** até 6 palavras ou 2,4 s. O bloco acaba em ponto, em pausa maior que 0,35 s, ou em vírgula depois de 3 palavras. Não sobra palavra órfã. Quando a linha não cabe, o bloco é dividido; a letra nunca diminui.
- **Texto:** tudo minúsculo, menos o começo de frase e os nomes em `"nomes_proprios": [...]` (WhatsApp e similares ficam como são), sem pontuação.
- **Posição:** centro a 62% da altura (~1190 px), dentro de x 70–950. Sombra preta 80%, 4 px para baixo, desfoque 10.
- **Animação:** cada palavra aparece 0,03 s antes de ser falada e sai do desfoque em 0,22 s. O bloco some em 0,12 s. Se a pausa for menor que 0,7 s, não fica tela vazia.
- **Manchete (opcional):** `"manchete": {"texto": "Ela queria um sorriso de autoridade"}`. É uma caixa branca com letra preta (Plus Jakarta Sans ExtraBold 64) no topo, que sai perto dos 10 s, no começo de uma palavra.
- **Com a legenda editorial, o resto se ajusta sozinho:**
  - o checklist em pílulas sobe para y 380 (acima da cabeça)
  - o "recap" sobe
  - no print do perfil a legenda vira uma linha só, logo acima do card
  - não use `escrita` junto: ela disputa espaço com a palavra grande
- Para conferir antes de gerar tudo: `render.py plano.json saida.mp4 --quadros 10.5,25,79` grava só esses quadros.
