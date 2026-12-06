# Modelo 7 — Reels Protocolo Fotográfico

Um visor de câmera focado na boca "tira" as fotos do protocolo na batida: frontal, lateral D e lateral E.
Primeiro do ANTES, depois do DEPOIS. O depois entra em foco no "drop" da música.
Termina com a grade antes | depois ângulo por ângulo (só as bocas) e o final lento no maior sorriso. Duração: ~15 a 20 s.
Exemplo aprovado: Rayssa.

## Regras
- **Final (regra 10):** a foto AMPLIADA do maior sorriso, devagar (~3,4 s). O script escolhe sozinho entre `retrato_final`, `depois_fotos` e as fotos do depois.
- A grade final compara só as **bocas**, ângulo por ângulo. Nunca o rosto inteiro lado a lado.
- **Mesmo ângulo nos pares:** a lateral do antes e do depois viradas pro mesmo lado e com giro parecido (3/4 com 3/4, perfil com perfil).
- A boca é achada pela malha do rosto, que acerta até de perfil. Confira na folha que a boca está inteira no quadro dourado.
- **Escolher as fotos:** o protocolo de estúdio costuma vir com dezenas de fotos.
  - Monte uma folha de miniaturas e separe antes, depois, frente, lateral direita, lateral esquerda, close da boca e intraoral.
  - Em cada ângulo, escolha a foto do sorriso mais aberto e natural.

## Material
Só **fotos oficiais** (de estúdio), nunca foto de celular ou informal. Antes e depois do mesmo paciente.

| campo | o que é | precisa? |
|---|---|---|
| `antes.frontal` / `depois.frontal` | sorriso de frente | **obrigatório** |
| `antes.lateral_d` / `depois.lateral_d` | sorriso de lado (direito) | opcional, só entra se tiver no antes E no depois |
| `antes.lateral_e` / `depois.lateral_e` | sorriso de lado (esquerdo) | opcional, idem |
| `retrato_final` / `depois_fotos` | fotos do depois de rosto inteiro. A do maior sorriso fecha o vídeo | recomendado |
| `boca` | correção do centro da boca, se a detecção errar: `{"antes_lateral_d": [fx, fy]}` em frações da foto (0 a 1) | opcional |
| `musica` | caminho da música (`musica.py "modelo 7"`) | **obrigatório** |

O script acha a boca sozinho pelo rosto. Depois do render, olhe a folha de quadros: em cada foto do visor, a boca
tem que estar inteira e no meio do quadro dourado. Se uma lateral ficou fora do centro, passe `boca` para aquela foto
(ex.: `[0.52, 0.66]` = 52% da largura, 66% da altura) e gere de novo.

## Rodar
```bash
python3 <skill>/lib/musica.py "modelo 7"
python3 <skill>/modelos/07-reels-protocolo-fotografico/render.py material.json /mnt/user-data/outputs/Reels_Protocolo_Fotografico.mp4
```
Leva de 2 a 4 minutos.
