# Modelo 7 — Reels Protocolo Fotográfico

Um visor de câmera focado na boca "tira" as fotos do protocolo na batida: frontal, lateral D e lateral E.
Primeiro do ANTES, depois do DEPOIS. O depois entra em foco no "drop" da música.
Termina com a grade antes | depois ângulo por ângulo e o retrato do depois. Duração: ~15 a 20 s.

## Material
Só **fotos oficiais** (de estúdio), nunca foto de celular ou informal. Antes e depois do mesmo paciente.

| campo | o que é | precisa? |
|---|---|---|
| `antes.frontal` / `depois.frontal` | sorriso de frente | **obrigatório** |
| `antes.lateral_d` / `depois.lateral_d` | sorriso de lado (direito) | opcional, só entra se tiver no antes E no depois |
| `antes.lateral_e` / `depois.lateral_e` | sorriso de lado (esquerdo) | opcional, idem |
| `retrato_final` | foto do depois de rosto inteiro, pro final | opcional (senão usa a frontal do depois) |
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
