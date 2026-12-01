# Modelo 4 — Reels na Batida

Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.
A revelação do depois cai exatamente no "drop" da música. Duração: 12 a 25 s, conforme o ritmo da faixa.

Estrutura: montagem do antes em 4 quadros → bastidores em P&B → antes em tela cheia → **DROP: depois** →
antes | depois lado a lado → poses do depois → boca antes (em cima) / depois (embaixo) → pisca-pisca → mosaico final.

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
