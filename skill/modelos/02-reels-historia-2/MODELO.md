# Modelo 2 — Reels História 2

É o **Reels História (modelo 1)** com efeitos escolhidos de acordo com o roteiro. Usa o mesmo script:
`<skill>/modelos/01-reels-historia/render.py`. Leia primeiro `modelos/01-reels-historia/MODELO.md`
e siga tudo de lá. A diferença é que o plano ganha `efeitos` e `recap`:

## REGRAS OBRIGATÓRIAS do modelo 2 (pedidas pelo Felipe; seguir sempre)
1. **Todas as regras do modelo 1 valem.** Isso inclui:
   - vídeo principal obrigatório
   - fala perfeita, sem vícios, pausas nem recomeços
   - b-roll casando com a fala
   - nada de cena repetida nem take travando
   - emoção só nas falas de resultado
   - vida pessoal com prioridade
   - ~20% dos takes em P&B
   - card do perfil cortadinho no fim
   - conferente no final
2. **Legenda editorial** (`"legenda_estilo": "editorial"`): palavra-chave grande serifada creme e linhas finas brancas, ou uma linha só. Cada palavra sai do desfoque quando é falada.
3. **Sem headline/manchete.** A legenda começa no início do vídeo.
4. **Escrita à mão nas enumerações.** Quando a fala lista qualidades ou passos ("mais madura, mais forte, versão 2.0"; "evoluir, refinar, elevar"; "forte, elegante, profissional"):
   - usar `escrita`, um item por linha, cada um escrito na hora em que é falado
   - enquanto a escrita está na tela a **legenda para**, e volta depois
   - a escrita entra no lugar do checklist, para não repetir
   - usar de 3 a 5 vezes no vídeo, só onde couber
5. **Som da escrita:** um "toc" suave e redondo (notinha de madeira) quando cada item começa a ser escrito, uma nota mais aguda a cada linha. **Nada de "tac" por letra.**
6. **Tela escurece um pouco** (~22%, entrando e saindo suave) enquanto a escrita está na tela.

| momento da fala | efeito (`efeitos` / `recap`) |
|---|---|
| quando a fala apresenta quem é o paciente | `orbita`: fotos e vídeos da vida dele girando em volta do dentista |
| quando a fala enumera o que o paciente queria | `escrita` à mão, item por item, com o "toc" (veja abaixo); ou `checklist` em pílulas |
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
- **Sem manchete:** a legenda começa no início do vídeo. Só use `"manchete"` se o aluno pedir.
- **Com a legenda editorial, o resto se ajusta sozinho:**
  - o checklist em pílulas sobe para y 380 (acima da cabeça)
  - o "recap" sobe
  - no print do perfil a legenda vira uma linha só, logo acima do card
- Para conferir antes de gerar tudo: `render.py plano.json saida.mp4 --quadros 10.5,25,79` grava só esses quadros.

## Escrita à mão (modelo 2): interrompe a legenda
Nos momentos em que a fala **enumera qualidades ou passos**, use `escrita` no lugar da legenda e do checklist. Exemplos:
- "mais madura, mais forte, versão 2.0" (o que ela queria)
- "evoluir, refinar, elevar" (o que foi feito)
- "forte, elegante, profissional" (o resultado)

Como funciona:
- Cada item é uma linha (`"linha": 0, 1, 2`) e começa a ser escrito na hora em que é falado (`"de"`, em segundos da narração).
- Todos os itens saem juntos no `"ate"`, logo antes da próxima frase.
- Enquanto a escrita está na tela a legenda para, e volta depois.
- Cada item faz um "toc" suave e redondo quando começa a ser escrito, uma nota mais aguda a cada linha (desligue com `"som_escrita": false`).
- A tela escurece um pouquinho (22%) enquanto a escrita está na tela (`"escurecer_escrita": 0.22`; use 0 para desligar).
- Use de 3 a 5 vezes no vídeo, só onde couber. Fala corrida continua com legenda.

```json
"escrita": [{"de": 34.9, "ate": 39.1, "texto": "mais madura", "linha": 0},
            {"de": 35.8, "ate": 39.1, "texto": "mais forte", "linha": 1},
            {"de": 37.5, "ate": 39.1, "texto": "versão 2.0", "linha": 2}]
```
