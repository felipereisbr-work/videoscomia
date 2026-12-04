# Modelo 5 — Caras e Bocas

Vídeos de sorriso, risada e caras e bocas do depois, em **takes longos e elegantes** (~2 a 3 s), com clima de beleza e luxo e corte na batida. Duração: 15 a 22 s.
Exemplo aprovado: Lethicia. Referências do Felipe: Rayssa, Rosana e Ana Paula ("C&B").

## REGRAS OBRIGATÓRIAS (padrões das 3 referências + regras do Felipe)
1. **Takes longos (~2 a 3 s cada)**, cortando na batida. É um vídeo elegante, não uma rajada. Só a "travadinha" do antes é picotada.
2. **Abre com o depois bem impactante:** um vídeo dela rindo/sorrindo, em cor.
3. **Close da boca em vídeo** (`depois_boca_video`): a boca inteira, com os dois cantos e margem, recortada do vídeo em 4K (Ana Paula, Rosana).
4. **Respiro do antes em P&B com "travadinha"**: o quadro segura ~0,17 s, como a Rosana. Entram um vídeo do antes e o **close da boca do antes** (vídeo de preferência, como a Ana Paula).
5. **Flash quente na volta pra cor.** É o único flash do vídeo.
6. **Mais momentos do depois** em cor. Cada um tem que ser um **momento diferente**: outra pose, outro fundo, outro ângulo. Nunca o mesmo momento duas vezes.
7. **Bocas antes/depois uma em cima da outra** (Rosana): o depois em cima, o antes embaixo, a boca inteira nas duas, em cor. Use uma foto nítida da boca do antes (`bocas_antes`), onde dê pra ver bem a diferença.
8. **Final (regra 10):** a foto AMPLIADA do maior sorriso, devagar (~3,4 s). O script escolhe sozinho entre as `depois_fotos`.
9. **Nunca rosto inteiro do antes e do depois lado a lado.** A comparação é só pelas bocas empilhadas.
10. **Sem texto, sem legenda.** Música da pasta "caras e bocas" (sem propaganda).
11. Foco sempre no sorriso. Nada de trecho com close só no olho.
12. **Fotos do depois têm que ser REAIS** (câmera ou frame do vídeo). **Nunca use imagem gerada ou "tratada" por IA** (ChatGPT etc.) como resultado do paciente: mostra um resultado que não existe.

### Padrões de cada referência (para variar)
- **Rayssa C&B (26 s):** abre em P&B com a reação (mãos no rosto), tem uma rajada de 3 sorrisos rápidos, depois takes longos de risada (de perto, de perfil, de frente), um take em P&B no meio e termina no abraço em P&B.
- **Rosana C&B (11 s):** abre com o close da boca do depois, entra uma travadinha P&B do antes com dupla exposição, depois o sorriso de frente, o close da boca, um flash quente e termina com as bocas empilhadas, depois em cima e antes embaixo.
- **Ana Paula C&B (15 s):** só 5 takes de ~3 s: rosto do depois, close da boca, close dos olhos, boca do antes em P&B e rosto do depois.

## Ordem que o script monta
| take | o que é |
|---|---|
| 1 | depois em vídeo (impacto) |
| 2 | close da boca do depois em vídeo |
| 3 | antes P&B com travadinha (vídeo ou foto) |
| 4 | boca do antes P&B com travadinha |
| 5–6 | **flash quente** + outros momentos do depois em cor |
| 7 | bocas empilhadas: depois em cima, antes embaixo |
| fim | foto ampliada do maior sorriso, devagar |

## Material
| campo | o que é | precisa? |
|---|---|---|
| `depois_videos` | 2 a 4 momentos DIFERENTES do depois `[{"arquivo":..., "inicio": s}]`. Pode ser o mesmo vídeo em momentos diferentes. Sem `inicio`, o medidor de sorriso escolhe. | **obrigatório** |
| `depois_boca_video` | `{"arquivo":..., "inicio": s}`: momento com a boca bem aberta, que vira o close da boca | recomendado |
| `antes` | vídeo ou foto do antes (vira P&B) | **obrigatório** |
| `antes_boca` | close da boca do antes, vídeo de preferência | recomendado |
| `bocas_antes` | foto nítida da boca do antes para as bocas empilhadas | recomendado |
| `depois_fotos` | fotos REAIS do depois. A do maior sorriso fecha o vídeo | **obrigatório** (regra 10) |
| `musica` | `musica.py "caras e bocas"` | **obrigatório** |

## Músicas das referências (na pasta `musicas/05-caras-e-bocas`)
| arquivo | duração | referência |
|---|---|---|
| `ref-cb-rayssa.mp3` | 25,9 s | Rayssa C&B |
| `ref-cb-rosana.mp3` | 11,1 s | Rosana C&B |
| `ref-cb-anapaula.mp3` | 15,2 s | Ana Paula C&B (é cantada) |

Para usar as curtas: `musica.py "caras e bocas" --duracao 12`.

## Rodar
```bash
python3 <skill>/lib/musica.py "caras e bocas"
python3 <skill>/modelos/05-caras-e-bocas/render.py material.json /mnt/user-data/outputs/Caras_e_Bocas.mp4
python3 <skill>/lib/conferir.py /mnt/user-data/outputs/Caras_e_Bocas.mp4
```
Leva de 2 a 4 minutos, porque o close da boca é lido em 4K.
