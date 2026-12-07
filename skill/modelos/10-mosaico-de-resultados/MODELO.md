# Modelo 10 — Mosaico de Resultados

**Como fica:** close do sorriso de cada paciente, com a **boca girada em pé** (sorriso inteiro, os dois cantos com folga), montando um **mosaico 3x3** na batida, um quadradinho por vez, em preto e branco.
Primeiro a linha de cima ganha cor. Depois as bocas vão trocando e piscando entre cor e P&B.
No drop vira **tela cheia**: um sorriso por vez, alternando P&B e cor, com leve aproximação. Fecha num sorriso colorido, com a assinatura embaixo se tiver.

## Material
| campo | o que é | |
|---|---|---|
| `fotos` | 6 a 30 fotos de **resultado**: rosto de frente sorrindo (o modelo acha a boca sozinho) ou close da boca. Quanto mais pacientes diferentes, melhor (ideal 9 ou mais) | **obrigatório** |
| `assinatura` | @ da clínica ou do dentista, pequeno no último sorriso | opcional |
| `giro` | `"anti-horario"` (padrão: lábio de cima vai para a esquerda, como a referência) ou `"horario"` | opcional |
| `musica` | `python3 <skill>/lib/musica.py "modelo 10"` | **obrigatório** |

## Regras
- Só fotos **do depois** (é um mosaico de resultados). Fotos oficiais, nítidas, sorriso aberto. Sem nome de paciente.
- A boca é recortada pela malha do rosto (precisa de `setup.py --3d`) e girada 90° para ficar em pé.
  Sem `--3d`, ou em foto de close sem o rosto, usa a foto inteira (close horizontal é girado).
- Foto com a boca pequena demais é melhorada antes de ampliar. Avise o usuário se mandar foto de baixa qualidade.
- Na tela cheia cada sorriso fica ~1 s ou mais (regra das trocas). Os quadradinhos do mosaico podem entrar mais rápido porque se acumulam na tela.

## Regras (aprovadas)
- **Uma foto por paciente, pacientes diferentes** (de 8 a 30). Use só foto REAL do depois, de frente sorrindo ou o close da boca com os lábios. **Nunca afastador. Nunca imagem gerada por IA.**
- Sem fotos de estúdio de vários pacientes? Tire de vídeos/reels de resultado da própria clínica:
  - procure o quadro COLORIDO com o maior sorriso e o rosto grande
  - pelo `ia.malha`: largura da boca + 2 × abertura ÷ largura do rosto
- Cada boca é girada em pé, inteira, com os dois cantos.
- O mosaico monta em P&B na meia batida, ganha cor, e no drop vira tela cheia, um sorriso por vez alternando P&B e cor.
- **Final (regra 10):** a foto AMPLIADA do maior sorriso (rosto inteiro), devagar (~3,4 s). O script escolhe entre as `fotos` ou usa `"final_foto"`.

## Rodar
```bash
python3 <skill>/lib/setup.py --3d
python3 <skill>/lib/musica.py "modelo 10"
python3 <skill>/modelos/10-mosaico-de-resultados/render.py material.json /mnt/user-data/outputs/Mosaico_de_Resultados.mp4
```
Confira a folha de quadros: toda boca inteira (os dois cantos visíveis) em pé, nenhuma foto repetida lado a lado no mosaico, último sorriso colorido.
