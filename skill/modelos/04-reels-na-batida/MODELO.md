# Modelo 4 — Reels na Batida

Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.
A revelação do depois cai exatamente no "drop" da música. Duração: 12 a 25 s, conforme o ritmo da faixa.

## REGRAS OBRIGATÓRIAS (padrões tirados das 7 referências do Felipe: Ana Cristina, Ana Paula, Ana Carolina, Jaquelina, Lethicia, Mix de atendimento, Rosana)

### Padrões das referências (todos)
1. **Corte seco na batida, sempre.** Nada de fusão, flash, linha de luz ou efeito de transição. O ritmo vem do corte.
2. **P&B = antes e bastidores. Cor = depois.** O antes aparece em P&B, e o depois, sempre em cor, mais quente e vivo.
3. **Grade 2x2 montando quadro a quadro**, um quadrinho por batida, com um pulinho de entrada:
   - antes (cima, esquerda) → depois (cima, direita) → depois de lado (baixo, esquerda) → boca em close (baixo, direita)
   - o antes e o depois ficam em diagonal
   - nas referências o depois aparece logo na grade, sem segredo
4. **Boca em close girada em pé** ocupando o quadro: a boca horizontal vira vertical, inteira, com os dois cantos.
5. **Cartão por cima da grade (picture-in-picture):** uma foto do depois, menor e no centro, aparece por cima da grade por 2 batidas.
6. **Rajada de bastidores em P&B**, tela cheia, corte rápido (meia batida cada): câmera, consultório, procedimento, a dentista atendendo, a paciente no espelho.
7. **Antes em tela cheia (P&B) → corte seco no DROP → depois em tela cheia (cor)**, segurando bem o depois, com zoom lento. Use o vídeo do depois rindo se tiver.
8. **Alternância na mesma pose:** antes P&B → depois cor → antes P&B → depois cor, cada um 2 batidas, sempre com a **mesma pose** nos dois (de frente com de frente, 3/4 com 3/4).
9. **Boca antes P&B → boca depois cor**, em tela cheia, uma depois da outra.
10. **Final:** a grade piscando (um quadro aceso por vez) e a grade inteira apagando para o preto (~0,4 s). Nenhum texto, logo ou legenda.
11. **Tamanho:** 7 a 17 s. Os takes de tela cheia ficam de 1,5 a 2 s (ou mais, no depois). Só a rajada é rápida.

Outros padrões das referências, para variar quando o material permitir:
- Começar direto num bastidor em P&B (câmera, procedimento) antes do primeiro rosto (Lethicia, Rosana).
- Vídeo selfie do depois, rindo, em cor, fechando o vídeo (Rosana).
- Foto em moldura de arco, com o resto da tela escuro (Mix de atendimento).
- Título manuscrito sobre textura ("sorriso de...") no meio dos bastidores (Mix de atendimento).

### Regras do Felipe
- **Nunca antes e depois de rosto inteiro em tela dividida ao meio.** Lado a lado só nos quadrinhos da grade 2x2, como nas referências.
- **Montagem sem take parado** (a dentista em pé com a mão na boca da paciente) **e sem rosto ampliado ou cortado.**
- Não repetir momento: o vídeo do depois entra uma vez só (no drop). As outras aparições do depois são as fotos.
- Sorriso sempre inteiro, nunca cortado.
- Música da pasta "na batida", sem propaganda.
- Rode o conferente e olhe todas as folhas.

### Ordem que o script monta (≈ 33 batidas, o drop cai na batida 14)
| batidas | parte |
|---|---|
| 0–8 | grade 2x2 montando (padrão 3), com a boca em pé (padrão 4) |
| 8–10 | cartão do depois por cima da grade (5) |
| 10–12 | rajada de bastidores P&B (6) |
| 12–14 | antes em tela cheia P&B |
| 14–18 | **DROP:** depois em cor (7) |
| 18–26 | alternância antes P&B / depois cor na mesma pose (8) |
| 26–28 | boca antes P&B → boca depois cor (9) |
| 28–30 | grade piscando |
| 30–fim | grade apagando (10) |

## Material
| campo | o que é | precisa? |
|---|---|---|
| `antes_frente` | foto do antes, rosto de frente, sorrindo | **obrigatório** |
| `depois_frente` | foto do depois, rosto de frente, sorrindo | **obrigatório** |
| `antes_lado` | outra foto do antes (de frente com outra expressão, ou 3/4) | opcional |
| `depois_lado` | depois de 3/4 ou de lado | opcional |
| `antes_boca` / `depois_boca` | close só da boca, **horizontal**, boca inteira com margem e as duas na mesma escala | recomendado. Se não vier, recorte da foto de frente com a malha (`ia.malha`, pontos 61/291/0/17, largura = 1,75 x a boca, proporção 16:9) |
| `depois_extra` | outras fotos do depois. A **1ª deve ser de frente**, porque faz par com o antes 2 na alternância | opcional |
| `depois_video` | `{"arquivo": ..., "inicio": s}` vídeo do depois sorrindo/rindo | opcional, deixa o drop bem melhor |
| `bastidores` | lista `[{"arquivo": ..., "inicio": s}]`, até 4 vídeos **com ação** (câmera, sessão de fotos, procedimento, consultório); viram P&B | opcional |
| `musica` | caminho da música | **obrigatório** |

**Foto horizontal:** as fotos de frente precisam ser verticais. Foto deitada o script gira sozinho.
Foto de boca na horizontal: entra normal na tela dividida (boca antes em cima / depois embaixo) e, no quadro vertical
da montagem do antes, é girada 90° pra ocupar o quadro todo. Avise o usuário que vai girar; não peça outra foto.
Fotos de lado ou extras na horizontal são ignoradas, e o render avisa em `avisos`.

Pedido mínimo: 2 fotos (antes e depois de frente). Se o usuário só mandou isso, faça com isso.
Não peça os opcionais. No máximo diga uma vez: "se tiver vídeo do paciente sorrindo depois, fica ainda melhor".

**`inicio` dos vídeos:** olhe alguns quadros do vídeo e escolha o segundo onde começa o melhor momento:
- no depois, a risada ou o sorriso mais aberto;
- nos bastidores, o momento com ação (dentista atendendo, paciente se olhando no espelho).

Para ver os quadros: `ffmpeg -ss <s> -i video -frames:v 1 q.jpg`.

## Rodar
```bash
cd <pasta com o material>
python3 <skill>/lib/musica.py "na batida"          # pega "caminho"
# escreva material.json (caminhos relativos a esta pasta) com "musica": "<caminho>"
python3 <skill>/modelos/04-reels-na-batida/render.py material.json /mnt/user-data/outputs/Reels_na_Batida.mp4
```
O render leva de 1 a 3 minutos e devolve `video`, `duracao_s`, `bpm` e `folha` (folha de quadros pra conferir).

## Erros comuns
- **"não achei o rosto na foto antes_frente / depois_frente":** a foto de frente precisa mostrar o rosto inteiro.
  Peça outra ou troque por uma das outras fotos do paciente.
- **"música curta demais":** rode `musica.py` de novo; ele sorteia outra faixa.
- **"não consegui ler o vídeo":** o arquivo veio corrompido ou incompleto. Peça para enviar de novo.
