# Modelo 6 — Reels Planejamento ("Do projeto à realidade")

Reels na Batida com a animação do planejamento digital do sorriso sobre a foto do ANTES. A sequência é:
1. Guias faciais: linha bipupilar, linha média, comissuras e arco do sorriso.
2. Zoom na boca e contorno dos dentes, um por batida.
3. Os dentes viram o desenho do novo sorriso, em dourado.
4. DROP: o DEPOIS em tela cheia.
5. Antes / planejamento / depois empilhados.
6. Poses do depois.
7. **Final (regra 10):** a foto AMPLIADA com o maior sorriso, com zoom lento e escurecendo devagar (~3,4 s). O script escolhe a foto sozinho, entre `depois_frente` e `depois_extra`, e tira essa foto das poses pra não repetir. Para forçar outra: `"final_foto"`.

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

## Conferir os dentes ANTES de gerar (obrigatório)
O contorno dos dentes é detectado sozinho. Antes de gerar o vídeo, confira o mapeamento:
```bash
python3 <skill>/modelos/06-reels-planejamento/render.py material.json /mnt/user-data/outputs/Reels_Planejamento.mp4 --conferir
```
O comando gera `Reels_Planejamento_dentes.jpg`: a boca ampliada, com régua e os contornos brancos numerados (11, 21, 12...).
Abra a imagem e confira se cada contorno está em cima do dente certo, do tamanho do dente.
- **Está certo:** gere o vídeo normalmente.
- **Errado, ou `"ok": false`:** leia na régua as posições e coloque no material.json:
  ```json
  "dentes": {"divisas": [x1, x2, ...], "gengiva": y, "borda": y}
  ```
  - `divisas`: o x de cada espaço entre dentes, da esquerda pra direita da imagem, começando na borda de fora do
    primeiro dente visível. Use pelo menos do 12 ao 22: são 5 divisas. Até o 14/24 são 9.
  - `gengiva`: o y da linha da gengiva, ou do lábio de cima, nos dentes da frente.
  - `borda`: o y da ponta (borda) dos dentes da frente de cima.

  Depois rode o `--conferir` de novo e confira. Corrija no máximo 2 vezes.
- **Se a foto não mostra bem os dentes de cima** (boca fechada, foto escura, aparelho): peça outra foto oficial
  sorrindo, mostrando os dentes.

## Rodar
```bash
python3 <skill>/lib/musica.py "modelo 6"
python3 <skill>/modelos/06-reels-planejamento/render.py material.json /mnt/user-data/outputs/Reels_Planejamento.mp4
```
Leva de 1 a 2 minutos.
