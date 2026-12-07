# Modelo 8 — Reels Carrossel

Esteira de painéis verticais deslizando para a esquerda, sem corte, ocupando a altura toda (1,5 painel na tela).
Fotos de resultado em cor, com zoom lento no sorriso. Vídeos de bastidor em P&B. Duração: 15 a 28 s, conforme a quantidade de painéis.
Exemplo aprovado: Rayssa.

## REGRAS OBRIGATÓRIAS (Felipe)
**O que entra no carrossel:**
1. **Fotos de antes e depois (A/D):** o antes em P&B (`"pb": true`) e logo depois o depois em cor.
2. **Vídeos de sorriso espontâneo**, em cor (`"pb": false`).
3. **Caras e bocas**, em cor (`"pb": false`).
4. **Emoções: abraço e reações. Esses takes ficam no MEIO do carrossel,** em P&B. O abraço entra **inteiro no painel**, em câmera lenta (`"vel": 0.55`), começando ~0,3 s antes de os braços fecharem.

**Ordem: SEMPRE 1 FOTO, 1 VÍDEO, 1 FOTO, 1 VÍDEO... (alternando, nunca dois do mesmo tipo seguidos)**
| painel | tipo | o que é |
|---|---|---|
| 1 | foto | antes (P&B) |
| 2 | vídeo | sorriso espontâneo (cor) |
| 3 | foto | depois de frente |
| 4 | vídeo | caras e bocas (cor) |
| 5 | foto | depois |
| 6 | vídeo | **reação** (P&B), no meio |
| 7 | foto | depois |
| 8 | vídeo | **abraço inteiro em câmera lenta** (P&B), no meio |
| 9 | foto | depois |
| 10 | vídeo | caras e bocas (cor) |
| 11 | foto | depois |
| fim | | foto ampliada do maior sorriso, devagar |

Começa e termina a esteira com foto. Faltou vídeo pra alternar? Use outro momento diferente de um vídeo que já tem (sem repetir momento) ou diminua a quantidade de painéis, mantendo a alternância.

Se o material não tiver algum desses tipos, analise o que tem (folhas de quadros de todos os vídeos) e monte algo parecido: a mesma lógica de antes/depois no começo, sorrisos e caras e bocas, emoção no meio e sorrisos no fim.

**ANALISE CADA VÍDEO ANTES DE USAR (obrigatório):**
- Monte folhas de quadros (3 por segundo) e meça o movimento de cada vídeo.
- Cada painel de vídeo fica uns 6 s visível, e o vídeo tem que **ter movimento do começo ao fim**: rindo, virando o rosto, mexendo o cabelo, abraçando.
- **Nunca use um trecho parado**, a pessoa só sorrindo estática. Isso foi reprovado.
- O vídeo **não pode acabar nem repetir (loop) no meio do painel**:
  - o script puxa o início para caber
  - se o vídeo for curto demais, entra em câmera lenta
  - e avisa: "QUASE SEM MOVIMENTO" = troque o trecho
- Dá pra usar dois momentos **diferentes** do mesmo vídeo, sem sobrepor os trechos.

**Outras regras:**
- Cada painel atravessa a tela em **2,2 a 3 s**: com música lenta o carrossel não arrasta.
- Não repetir momento. Cada foto e cada trecho de vídeo aparece uma vez só.
- **Final (regra 10):** a esteira corta na batida para a foto AMPLIADA do maior sorriso, devagar (~3,4 s). O script escolhe entre `depois_fotos` (ou `final_foto`). Use uma foto que não esteja na esteira.
- Sorriso sempre inteiro, sem texto.

## Material
| campo | o que é | precisa? |
|---|---|---|
| `paineis` | lista na ordem: fotos (resultado) e vídeos (bastidor). Vídeo: `{"arquivo": ..., "inicio": s, "vel": 0.55, "pb": false}`. Vídeo sai em P&B por padrão; `"pb": false` = cor. Foto sai em cor; `"pb": true` = P&B (o antes) | **obrigatório**, 4 a 10 itens |
| `depois_fotos` | 1 a 3 fotos do depois fora da esteira. A do maior sorriso fecha o vídeo | recomendado |
| `boca` | correção do centro da boca de uma foto: `{"foto.jpg": [fx, fy]}` | opcional |
| `musica` | `musica.py "modelo 8"` | **obrigatório** |

Só fotos? Pode, mas fica melhor com pelo menos 2 vídeos de bastidor.
Foto horizontal é girada para ocupar o painel (avise o usuário). Nas fotos, o sorriso aparece sempre inteiro.

## Rodar
```bash
python3 <skill>/lib/musica.py "modelo 8"
python3 <skill>/modelos/08-reels-carrossel/render.py material.json /mnt/user-data/outputs/Reels_Carrossel.mp4
```
Leva de 1 a 2 minutos.
