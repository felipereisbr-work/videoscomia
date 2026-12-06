# Modelo 8 — Reels Carrossel

Esteira de painéis verticais deslizando para a esquerda, sem corte, ocupando a altura toda (1,5 painel na tela).
Fotos de resultado em cor, com zoom lento no sorriso. Vídeos de bastidor em P&B. Duração: 15 a 28 s, conforme a quantidade de painéis.
Exemplo aprovado: Rayssa.

## Regras
- Alternar **foto do resultado (cor) / vídeo de bastidor (P&B)**: câmera da sessão, sessão de fotos, abraço, close rindo. Começar com foto do sorriso.
- Cada painel atravessa a tela em **2,2 a 3 s**: com música lenta o carrossel não arrasta.
- Fotos de estúdio diferentes em cada painel, sem repetir momento.
- **Use o abraço** (dentista com a paciente) se existir: é o momento de emoção do carrossel. Ele tem que ficar **inteiro no painel**, do começo ao fim do abraço, em câmera lenta (`"vel": 0.55`). Comece ~0,3 s antes de os braços fecharem.
- **Final (regra 10):** a esteira corta na batida para a foto AMPLIADA do maior sorriso, devagar (~3,4 s). O script escolhe entre `depois_fotos` (ou `final_foto`). Use uma foto que não esteja na esteira.
- Sorriso sempre inteiro, sem texto.

## Material
| campo | o que é | precisa? |
|---|---|---|
| `paineis` | lista na ordem: fotos (resultado) e vídeos (bastidor). Vídeo: `{"arquivo": ..., "inicio": s, "vel": 0.55}` (vel opcional: câmera lenta) | **obrigatório**, 4 a 10 itens |
| `depois_fotos` | 1 a 3 fotos do depois fora da esteira. A do maior sorriso fecha o vídeo | recomendado |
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
