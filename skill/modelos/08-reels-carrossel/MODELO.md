# Modelo 8 — Reels Carrossel

Esteira de painéis verticais deslizando para a esquerda, sem corte, ocupando a altura toda (1,5 painel na tela).
Fotos de resultado em cor, com zoom lento no sorriso. Vídeos de bastidor em P&B. Duração: 8 a 30 s, conforme a quantidade de painéis.

## Material
| campo | o que é | precisa? |
|---|---|---|
| `paineis` | lista na ordem: fotos (resultado) e vídeos (bastidor). Vídeo: `{"arquivo": ..., "inicio": s}` | **obrigatório**, 4 a 10 itens |
| `boca` | correção do centro da boca de uma foto: `{"foto.jpg": [fx, fy]}` | opcional |
| `musica` | `musica.py "modelo 8"` | **obrigatório** |

Monte a lista alternando foto / vídeo / foto / vídeo. Comece e termine com foto do sorriso.
Só fotos? Pode, mas fica melhor com pelo menos 2 vídeos de bastidor.
Foto horizontal é girada para ocupar o painel (avise o usuário). Nas fotos, o sorriso aparece sempre inteiro.

## Rodar
```bash
python3 <skill>/lib/musica.py "modelo 8"
python3 <skill>/modelos/08-reels-carrossel/render.py material.json /mnt/user-data/outputs/Reels_Carrossel.mp4
```
Leva de 1 a 2 minutos.
