# Modelo 4 — Reels na Batida

Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.
A revelação do depois cai exatamente no "drop" da música. Duração: 12 a 25 s, conforme o ritmo da faixa.

Estrutura:
1. montagem do antes em 4 quadros
2. bastidores em P&B
3. antes em tela cheia
4. **DROP: depois** (o vídeo rindo, se tiver)
5. **cortina:** o antes em tela cheia e uma linha de luz passa revelando o depois, no mesmo enquadramento
6. poses do depois (fotos)
7. boca do antes em cima e do depois embaixo
8. pisca-pisca
9. mosaico final só com fotos do depois

## Regras (aprovadas pelo Felipe)
- **Nunca o rosto inteiro do antes e do depois lado a lado.** Não fica bonito. A comparação é feita pela cortina de luz (mesmo enquadramento) e pelas bocas uma em cima da outra.
- **Não repetir momento:** o vídeo do depois entra só no drop. As poses usam as fotos do depois (`depois_lado` e `depois_extra`).
- **Montagem do começo:** só imagens com vida ou com um recorte bonito. **Nada de take parado** (a dentista em pé com a mão na boca da paciente) **nem rosto ampliado/cortado.**
  - Use as fotos do antes, de frente e outra do antes.
  - A boca do antes vai em close horizontal, que gira e ocupa o quadro em pé. Recorte com a malha a boca inteira com margem e salve como `antes_boca` e `depois_boca`, na mesma escala.
  - No 4º quadro entra um bastidor em movimento: a câmera mostrando a foto, a sessão de fotos.
- Bastidores em P&B: só takes com ação. Se tiver menos de 4, o script completa com o antes em P&B (não repete take).
- Música da pasta "na batida", sem propaganda.
- Rode o conferente e olhe todas as folhas.

## Material
| campo | o que é | precisa? |
|---|---|---|
| `antes_frente` | foto do antes, rosto de frente, sorrindo | **obrigatório** |
| `depois_frente` | foto do depois, rosto de frente, sorrindo | **obrigatório** |
| `antes_lado` / `depois_lado` | 3/4 ou de lado | opcional |
| `antes_boca` / `depois_boca` | close só da boca | opcional (sem elas, a boca é recortada da foto de frente) |
| `depois_extra` | lista de outras fotos do depois (risada, pose) | opcional |
| `depois_video` | `{"arquivo": ..., "inicio": s}` vídeo do depois sorrindo/rindo | opcional, deixa o drop bem melhor |
| `bastidores` | lista `[{"arquivo": ..., "inicio": s}]`, até 4 vídeos da clínica/atendimento (viram P&B) | opcional |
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
