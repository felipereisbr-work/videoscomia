# Modelo 5 — Caras e Bocas

Vídeos de sorriso, risada e caras e bocas do depois, em **takes longos e elegantes** (~2 a 3 s), com clima de beleza e luxo e corte na batida. Duração: 15 a 22 s.
Exemplo aprovado: Lethicia. Referências do Felipe: Rayssa, Rosana e Ana Paula ("C&B").

## REGRAS OBRIGATÓRIAS (padrões das 3 referências + regras do Felipe)
**Versão com poucos efeitos foi REPROVADA. O Caras e Bocas tem que ter TODOS os efeitos abaixo.**
1. **Abertura em P&B no momento de emoção** (`abertura_pb`): reação, consulta, mãos no rosto (Rayssa).
2. **Rajada de caras e bocas** (`rajada`): 3 ou 4 momentos rápidos do depois, meia batida cada, em cor (Rayssa).
3. **Depois impactante**, um take longo (~2 a 3 s) rindo.
4. **Close da boca em vídeo** (`depois_boca_video`): a boca inteira, recortada do 4K (Rosana, Ana Paula).
5. **Antes em P&B com "travadinha" e BRILHOS**: riscos de luz diagonais e estrelinhas piscando por cima (Rosana).
6. **Dupla exposição na volta pra cor**: o P&B fica de fantasma por cima do depois e some em ~0,45 s, e o depois entra em **câmera lenta** (Rosana).
7. **Boca do antes em P&B** com travadinha e brilhos (Ana Paula).
8. **Mais momentos do depois** em cor, cada um num momento diferente (outra pose, outro fundo).
9. **Flash LARANJA quente** entrando nas **bocas empilhadas**: o depois em cima e o antes embaixo, as duas em cor (Rosana).
10. **Final (regra 10):** a foto AMPLIADA do maior sorriso, devagar (~3,4 s).
11. Nunca rosto inteiro do antes e do depois lado a lado. Sem texto. Foco no sorriso, nunca close só de olho.
12. **Fotos do depois têm que ser REAIS.** Nunca use imagem gerada ou "tratada" por IA (ChatGPT etc.) como resultado do paciente.
13. Música da pasta "caras e bocas", sem propaganda. 18 a 25 s.

### Padrões de cada referência (para variar)
- **Rayssa C&B (26 s):** abre em P&B com a reação (mãos no rosto), tem uma rajada de 3 sorrisos rápidos, depois takes longos de risada (de perto, de perfil, de frente), um take em P&B no meio e termina no abraço em P&B.
- **Rosana C&B (11 s):** abre com o close da boca do depois, entra uma travadinha P&B do antes com dupla exposição, depois o sorriso de frente, o close da boca, um flash quente e termina com as bocas empilhadas, depois em cima e antes embaixo.
- **Ana Paula C&B (15 s):** só 5 takes de ~3 s: rosto do depois, close da boca, close dos olhos, boca do antes em P&B e rosto do depois.

## Ordem que o script monta
| take | o que é |
|---|---|
| 1 | abertura P&B (emoção) |
| 2 | rajada de caras e bocas em cor |
| 3 | depois impactante |
| 4 | close da boca do depois em vídeo |
| 5 | antes P&B com travadinha e brilhos |
| 6 | dupla exposição → depois em câmera lenta |
| 7 | boca do antes P&B com brilhos |
| 8 | outro momento do depois |
| 9 | flash laranja → bocas empilhadas |
| fim | foto ampliada do maior sorriso, devagar |

## Material
| campo | o que é | precisa? |
|---|---|---|
| `depois_videos` | 2 a 4 momentos DIFERENTES do depois `[{"arquivo":..., "inicio": s}]`. Pode ser o mesmo vídeo em momentos diferentes. Sem `inicio`, o medidor de sorriso escolhe. | **obrigatório** |
| `depois_boca_video` | `{"arquivo":..., "inicio": s}`: momento com a boca bem aberta, que vira o close da boca | recomendado |
| `abertura_pb` | `{"arquivo":..., "inicio": s}`: momento de emoção (reação, consulta) | recomendado |
| `rajada` | 3 ou 4 momentos rápidos do depois `[{"arquivo":..., "inicio": s}]` | recomendado |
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
