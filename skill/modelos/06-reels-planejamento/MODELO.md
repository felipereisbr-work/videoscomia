# Modelo 6 — Reels Planejamento ("Do projeto à realidade")

Reels na Batida com a animação do planejamento digital do sorriso sobre a foto do ANTES. A sequência é:
1. Guias faciais: linha bipupilar, linha média, comissuras e arco do sorriso.
2. Zoom na boca e contorno dos dentes, um por batida.
3. Os dentes viram o desenho do novo sorriso, em dourado.
4. DROP: o DEPOIS em tela cheia.
5. Antes / planejamento / depois empilhados.
6. Poses do depois.

Duração: 15 a 25 s. Em música rápida, a skill usa uma batida sim, outra não, pra animação não correr.

## Material
Use sempre as fotos **OFICIAIS** de antes e depois (estúdio). Nunca misture com foto de celular ou informal.

| campo | o que é | precisa? |
|---|---|---|
| `antes_frente` | antes, rosto de frente, sorrindo, foto vertical | **obrigatório** |
| `depois_frente` | depois, rosto de frente, sorrindo, foto vertical | **obrigatório** |
| `depois_extra` | 1 a 4 outras fotos oficiais do depois (risada, 3/4, pose) | opcional, recomendado |
| `depois_video` | `{"arquivo": ..., "inicio": s}` vídeo do depois, vai no final em câmera lenta | opcional (substitui as fotos do final) |
| `musica` | `musica.py "modelo 6"` | **obrigatório** |

O contorno dos dentes é detectado sozinho e é **ilustrativo**. O rodapé avisa: "animação ilustrativa do planejamento".
Na folha de quadros, confira se o contorno dourado está em cima dos dentes de cima. Se a foto não mostra os dentes
(boca fechada), o render avisa e usa um desenho padrão. Nesse caso, peça uma foto sorrindo mostrando os dentes.

## Rodar
```bash
python3 <skill>/lib/musica.py "modelo 6"
python3 <skill>/modelos/06-reels-planejamento/render.py material.json /mnt/user-data/outputs/Reels_Planejamento.mp4
```
Leva de 1 a 2 minutos.
