# Modelo 5 — Caras e Bocas

Vídeos curtos de expressões e sorriso do paciente, com ritmo elegante e clima de beleza e luxo, cortando na batida
de música sofisticada. A estrutura é esta:
1. Abre com o DEPOIS bem impactante.
2. Entra um pouco do ANTES em P&B, com "travadinha".
3. Volta pro depois em cor, com um flash quente.
4. Termina com antes | depois lado a lado.

Duração: 12 a 20 s.

## Material
| campo | o que é | precisa? |
|---|---|---|
| `depois_videos` | 2 a 7 vídeos curtos do depois: sorrindo, rindo, close da boca, olhando pro lado. `[{"arquivo":..., "inicio": s}]` | **obrigatório** (mínimo 1) |
| `antes` | 1 ou 2 vídeos ou fotos do antes (viram P&B) | **obrigatório** |
| `final_antes` / `final_depois` | foto de frente do antes e do depois, para o lado a lado final | opcional (recomendado) |
| `musica` | `musica.py "caras e bocas"` | **obrigatório** |

**`inicio` dos vídeos:** deixe sem `inicio` (ou `"inicio": "auto"`) e o **medidor de sorriso** escolhe sozinho os momentos com o sorriso mais aberto (precisa de `setup.py --3d`; o render avisa o segundo escolhido). Para forçar um momento, passe o segundo. Confira alguns quadros (`ffmpeg -ss <s> -i v -frames:v 1 q.jpg`).

**Foco sempre no sorriso.** Nada de trecho com close só no olho; se um vídeo só mostra olho, não use esse trecho.
Com só 1 ou 2 vídeos do depois, o script reaproveita trechos diferentes deles.

## Rodar
```bash
python3 <skill>/lib/musica.py "caras e bocas"
python3 <skill>/modelos/05-caras-e-bocas/render.py material.json /mnt/user-data/outputs/Caras_e_Bocas.mp4
```
Leva de 1 a 2 minutos.
