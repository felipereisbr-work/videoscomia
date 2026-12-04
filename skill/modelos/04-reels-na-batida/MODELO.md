# Modelo 4 — Reels na Batida

Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.
A revelação do depois cai exatamente no "drop" da música. Duração: 12 a 25 s, conforme o ritmo da faixa.

## SUBCATEGORIAS do Reels na Batida
| subcategoria | script | como é | referências |
|---|---|---|---|
| **Na Batida MOSAICO** (padrão) | `render.py` | quadradinhos 2x2 na tela inicial, bastidores em P&B nos quadros, drop no depois, cortina, bocas, mosaico final | Jaquelina, Ana Cristina, Ana Paula |
| **Na Batida FRAMES** | `frames.py` | tela cheia o tempo todo, **um quadro por vez**, alternando **P&B** (antes/bastidor) e **COR** (depois), ~2 s cada, na mesma pose | Ana Carolina, Lethicia, Rosana |

O aluno escolhe a subcategoria: "modelo 4 mosaico" ou "modelo 4 frames". Se ele não disser, use a MOSAICO.

### Padrões da Na Batida FRAMES (Ana Carolina, Lethicia, Rosana) — seguir todos
1. **Tela cheia o tempo todo.** Um quadro por vez, sem quadradinhos, sem tela dividida e sem cartão.
2. **Alternância P&B ↔ COR:** quadro P&B (antes ou bastidor), depois quadro COR (o depois). O P&B é sempre o "antes da transformação" e a COR é sempre o resultado.
3. **~2 s por quadro** (múltiplo exato da batida), com o 1º quadro um pouco mais curto (~1,5 s). **Corte seco na batida.** Nada de flash, fusão ou linha de luz.
4. **Mesma pose nos pares:** antes de frente → depois de frente, boca do antes → boca do depois, 3/4 → 3/4.
5. **Zoom bem lento** em cada quadro, foto ou vídeo.
6. **O que entra em P&B:** a foto do antes, a boca do antes e bastidores com ação (câmera da sessão de fotos, consultório, procedimento, a paciente na cadeira).
7. **O que entra em COR:** fotos do depois, o vídeo do depois rindo, selfie do depois e a boca do depois.
8. **Close da boca em tela cheia:** a boca inteira, com os dois cantos e margem, centralizada, com um pouco de nariz e queixo.
9. **Final (regra 10):** a foto AMPLIADA do maior sorriso, devagar (~3,4 s), com imagem e música saindo juntas.
10. **Sem texto, logo ou legenda.** 12 a 18 s.

Ordem que o `frames.py` monta sozinho (se não vier `"sequencia"`):
1. bastidor P&B
2. depois de frente
3. antes de frente P&B
4. vídeo do depois
5. bastidor P&B
6. foto do depois
7. boca do antes P&B
8. boca do depois
9. **final no maior sorriso**

Se a música for curta, o script tira quadros soltos e mantém os pares.

### Mix de atendimento (referência de bastidores, para usar dentro das duas)
- Rajada de bastidores em P&B bem rápida, de 0,1 a 0,8 s cada: procedimento, câmera, consultório, a dentista atendendo.
- Título escrito à mão sobre textura de madeira ("sorriso de...").
- Foto dentro de uma moldura em arco, com o resto da tela escuro.

## Músicas das referências (na pasta `musicas/04-reels-na-batida`)
| arquivo | duração | de qual referência |
|---|---|---|
| `17-nabatida-ref-anacristina.mp3` | 16,0 s | mosaico (tem um "lá lá lá" cantado) |
| `18-nabatida-ref-anapaula.mp3` | 7,3 s | mosaico curtinho |
| `19-nabatida-ref-anacarolina.mp3` | 11,9 s | frames |
| `20-nabatida-ref-jaquelina.mp3` | 16,6 s | mosaico |
| `21-nabatida-ref-lethicia.mp3` | 14,7 s | frames |
| `22-nabatida-ref-mixatendimento.mp3` | 6,7 s | bastidores rápidos |
| `23-nabatida-ref-rosana.mp3` | 15,7 s | frames |

Essas faixas são curtas (7 a 17 s). Para a FRAMES, rode `musica.py "na batida" --duracao 12`, e elas entram na rodada. A MOSAICO precisa de ~33 batidas: use as faixas longas (o padrão de 25 s do `musica.py` já filtra).


# Na Batida MOSAICO (render.py)

## REGRAS OBRIGATÓRIAS

### Estrutura aprovada pelo Felipe (é o que o script monta)
| batidas | parte |
|---|---|
| 0–8 | **TELA INICIAL** em 4 quadrinhos, cada um entrando com um pulinho: **antes em foto → depois em foto → VÍDEO da paciente** (`abertura_video`) **→ boca do antes em close girada em pé** |
| 8–12 | bastidores em P&B entrando um por batida por cima dos quadrinhos; o vídeo da paciente é o último a ser coberto (se faltar bastidor, completa com o antes em P&B) |
| 12–14 | antes em tela cheia, zoom lento |
| 14–18 | **DROP:** o depois em cor (vídeo rindo em câmera lenta, se tiver) |
| 18–22 | **cortina:** o antes em tela cheia e uma linha de luz passa revelando o depois, no mesmo enquadramento |
| 22–26 | poses do depois (fotos) |
| 26–28 | boca do antes em cima, boca do depois embaixo (mesma escala, faixa inteira, boca inteira) |
| 28–30 | pisca-pisca |
| 30–33 | **mosaico do depois** montando na meia batida → **cartão do depois** por cima (foto menor no centro) |
| 33–fim (~3,4 s) | **FIM: a foto AMPLIADA da pessoa com o MAIOR SORRISO**, zoom bem lento e escurecendo devagar (música sai junto) |

### Regras do Felipe
- **SEMPRE terminar na foto ampliada da pessoa com o maior sorrisão que tiver, e terminar DEVAGAR.**
  - O script escolhe sozinho a foto do depois com o sorriso mais aberto, pela malha do rosto. Para forçar outra, use `"final_foto": "arquivo.jpg"`.
  - O final segura ~3,4 s, com zoom lento e o escurecimento e a música saindo em ~1,5 s. Nada de final seco.
- **A TELA INICIAL TEM QUE TER: um antes em foto, um depois em foto e pelo menos UM VÍDEO da paciente.** Nunca só o antes.
  - Ordem de preferência do vídeo: ela se emocionando (revelação, choro, risada), se olhando no espelho, ou, se não tiver, um vídeo de sorriso (sorrindo, caras e bocas).
  - Use `abertura_video` com `zoom` e `centro` para aproximar nela quando o vídeo é aberto.
  - O vídeo da abertura tem que ser um momento diferente do vídeo do drop.
  - Sem nenhum vídeo da paciente: só fotos (outra foto do depois no lugar).
- Na MOSAICO, misturar a grade com a alternância antes P&B / depois cor foi testado e **reprovado**. A alternância é a subcategoria **FRAMES** (`frames.py`), separada.
- **Nunca antes e depois de rosto inteiro em tela dividida ao meio.**
- **Montagem sem take parado** (a dentista em pé com a mão na boca da paciente) **e sem rosto ampliado ou cortado.**
- Não repetir momento: o vídeo do depois entra só no drop. As poses usam as fotos.
- Sorriso sempre inteiro, nunca cortado.
- Música da pasta "na batida", sem propaganda.
- Rode o conferente e olhe todas as folhas.

### O que foi aproveitado das 7 referências (Ana Cristina, Ana Paula, Ana Carolina, Jaquelina, Lethicia, Mix de atendimento, Rosana)
- Quadrinhos entrando com um pulinho.
- Boca em close girada em pé num quadro.
- Cartão do depois por cima da grade.
- Mosaico final montando na batida e apagando pro preto.
- Corte seco no drop. Sem texto, logo ou legenda.

Outros padrões das referências (só usar se o Felipe pedir):
- grade com antes e depois desde o início
- alternância antes P&B / depois cor na mesma pose
- rajada de bastidores em tela cheia
- começar num bastidor
- selfie do depois fechando
- moldura de arco
- título manuscrito sobre textura

## Material
| campo | o que é | precisa? |
|---|---|---|
| `antes_frente` | foto do antes, rosto de frente, sorrindo | **obrigatório** |
| `depois_frente` | foto do depois, rosto de frente, sorrindo | **obrigatório** |
| `antes_lado` | outra foto do antes (de frente com outra expressão, ou 3/4) | opcional |
| `depois_lado` | depois de 3/4 ou de lado | opcional |
| `antes_boca` / `depois_boca` | close só da boca, **horizontal**, boca inteira com margem e as duas na mesma escala | recomendado. Se não vier, recorte da foto de frente com a malha (`ia.malha`, pontos 61/291/0/17, largura = 1,75 x a boca, proporção 16:9) |
| `depois_extra` | outras fotos do depois. A **1ª, de frente**, vira o cartão do final | opcional |
| `abertura_video` | `{"arquivo": ..., "inicio": s, "zoom": 1.6, "centro": [x, y]}`: vídeo da paciente se emocionando / no espelho / sorrindo para a TELA INICIAL (momento diferente do drop) | **obrigatório se existir vídeo da paciente** |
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
**FRAMES:** `python3 <skill>/modelos/04-reels-na-batida/frames.py material.json /mnt/user-data/outputs/Na_Batida_Frames.mp4`. Usa o mesmo material.json.

**MOSAICO:**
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
