---
name: videoclinica-ia
description: VideoClínica IA — edita Reels prontos para dentistas a partir das fotos e vídeos do paciente que estão no celular. Use quando o usuário pedir "modelo N", "efeito N", "menu", "Reels na Batida", "Reels Momentos", "Caras e Bocas" ou qualquer modelo/efeito da VideoClínica IA, ou mandar fotos/vídeos de antes e depois pedindo um Reels.
---

# VideoClínica IA

O usuário é um dentista (normalmente no celular). Ele escolhe um **modelo** (vídeo completo) ou um **efeito** pelo número ou nome
e manda o material do paciente. Você monta o vídeo com os scripts desta skill e entrega o arquivo .mp4 pronto pra postar.

Fale sempre em português do Brasil, curto e direto, sem termos técnicos (nada de "script", "render", "pasta", "librosa").
Durante o trabalho, no máximo uma frase de status. O usuário quer o vídeo, não a explicação.

## Menu

Quando pedirem "menu" (ou não disserem o que querem), mostre esta lista e pergunte qual modelo:

**Modelos de Reels**
1. **Reels História** — a história do paciente narrada pelo dentista ✅ (exige o **vídeo principal**: o dentista contando a história olhando pra câmera; sem ele, peça antes de montar)
2. **Reels História 2** — a História + efeitos (órbita, escrita à mão, texto atrás, recap) + legenda editorial ✅ (mesmo vídeo principal do modelo 1; leia as REGRAS OBRIGATÓRIAS no MODELO.md dele)
3. **Reels Momentos** — a fala e as reações do paciente conduzem; abre no momento de mais emoção (P&B), rajadas de bastidores, corte seco ✅ (leia as REGRAS OBRIGATÓRIAS no MODELO.md dele)
4. **Reels na Batida** — 2 subcategorias: **MOSAICO** (quadradinhos, drop, cortina, mosaico final) e **FRAMES** (tela cheia, um quadro por vez, P&B ↔ cor a cada ~2 s) ✅ (leia as REGRAS OBRIGATÓRIAS no MODELO.md dele)
5. **Caras e Bocas** — takes longos de sorriso e risada, close da boca em vídeo, antes P&B com travadinha, bocas empilhadas, final no maior sorriso ✅ (leia as REGRAS OBRIGATÓRIAS no MODELO.md dele)
6. **Reels Planejamento** — animação do planejamento digital do sorriso + revelação do depois ✅
7. **Reels Protocolo Fotográfico** — visor de câmera "tirando" as fotos do protocolo, antes e depois ✅
8. **Reels Carrossel** — esteira de fotos e bastidores deslizando sem corte ✅
9. **Atendimento 3 Telas** — abre com 3 telas ao mesmo tempo (dentista · boca · reação), atendimento na batida e a reação do paciente no espelho ✅
10. **Mosaico de Resultados** — bocas dos pacientes em pé montando um mosaico 3x3 na batida, depois tela cheia alternando P&B e cor ✅

**Pacote de efeitos**
- ✅ com fotos de antes e depois: 1 Scanner Vertical · 2 Scanner Horizontal · 3 Polaroid · 4 Zoom na Boca · 5 Contagem Regressiva
- ✅ sobre o vídeo do dentista falando (com legenda): 6 Texto Atrás da Cabeça · 7 Carimbo · 8 Checklist · 9 Câmera Foco · 10 Chuva de Manchetes · 11 Mensagens de Chat · 12 Barras de 100 ·
13 Saindo da Moldura · 14 Preto e Branco Dramático · 15 Zoom Seco · 16 Recorte Adesivo · 17 Lupa no Sorriso · 18 Órbita de Pacientes 3D
- ✅ 3D com fotos de antes e depois: 19 Rosto 3D (o rosto gira em 3D com malha, lábios e medidas reais)

Exemplo de cada um: `https://github.com/felipereisbr-work/videoscomia/tree/main/exemplos` (modelos/ e efeitos/, mesmo número do menu).

Se pedirem um item *em breve*, diga que ele chega na próxima atualização e ofereça um dos modelos com ✅.

## Regras que valem para TODOS os vídeos

1. **O sorriso é o protagonista.** O sorriso aparece sempre inteiro. Close de boca pode, mas a boca inteira cabe no quadro,
   com os dois cantos e uma margem. Nunca cortar o canto da boca. Nunca zoom só no olho.
2. **Nada de nome de paciente na tela.**
3. **Música:** sempre da biblioteca, pela pasta do tipo de vídeo (`lib/musica.py <modelo>`), ou a música que o usuário mandar.
   **Variar sempre:** o script sorteia e não repete faixa até usar todas da pasta. Nunca escolher música "na mão",
   nunca fixar uma faixa no código, nunca sintetizar música.
4. Antes e depois do **mesmo paciente**. Prefira as fotos oficiais (de estúdio) para o antes e o depois de frente.
5. **Nunca usar foto horizontal em quadro vertical** (tela cheia, mosaico, quadradinhos).
   - Foto vertical que chegou deitada: gire até ficar em pé. Os scripts já fazem isso sozinhos (`vc.foto`).
   - Foto horizontal de verdade (ex.: close da boca na horizontal): em **tela dividida** (antes em cima / depois embaixo)
     entra normal, inteira. Se precisar dela fora da tela dividida (quadro vertical, tela cheia), **gire 90°** pra ela
     ocupar a tela toda (`vc.em_pe`). Avise o usuário em uma frase: "sua foto da boca está na horizontal, vou girar
     pra ela ocupar a tela toda". Não é problema e não precisa pedir outra foto.
   - Se a foto obrigatória de frente for horizontal, peça a mesma foto na vertical.
6. **Troca de take com tempo mínimo.** Nada de cortes rápidos demais: cada take fica pelo menos ~1 s na tela
   (os scripts usam no máximo 120 batidas por minuto; música mais rápida é cortada em uma batida sim, outra não).
7. Formato de saída: vertical 1080x1920, 30 fps, áudio em -14 LUFS (os scripts já fazem isso).
8. **Nunca repetir cena** (cena = o momento, não o arquivo) e **nunca deixar take travar** no fim. Todo vídeo passa pelo conferente (passo 6).
9. **Fala perfeita (regra básica de TODO vídeo com alguém falando — dentista, paciente, depoimento, reação):**
   transcreva SEMPRE e tire tudo que atrapalha: vícios de linguagem ("né", "tipo", "assim", "hã", "então" repetido),
   pausas e espaços, gaguejos, recomeços ("clique no perfil aqui do meu... então clique no link" → fica só o segundo),
   palavra repetida, falso começo, frase errada ou que não termina. O corte é sempre no silêncio entre as palavras,
   nunca no meio de uma, e o final respira (~0,8 s). Use `lib/limpar_fala.py` (passo 4) e confira no conferente (passo 6).
   A legenda também sai correta: corrija as palavras que a transcrição errou.
10. **Final devagar no maior sorriso (regra do Felipe):** o vídeo termina na foto AMPLIADA da pessoa com o maior sorrisão que tiver, em tela cheia, com o rosto e o sorriso inteiros, zoom bem lento e imagem e música saindo devagar (~3 s). Nunca final seco.
    - Já está no modelo 4, onde o script escolhe a foto sozinho.
    - Entra em cada modelo quando ele for refeito com material real.
    - Modelos 1 e 2 terminam no card do perfil, que é regra deles.
11. **Nunca use fotos ou vídeos com AFASTADOR** (intraoral, com o lábio afastado), em nenhum modelo ou efeito (regra do Felipe). Para mostrar a boca, use o close do sorriso com os lábios: a boca inteira, natural.

## Exemplos para CONSULTAR (resultados aprovados + referências do Felipe)
Antes de montar um modelo, e sempre que ficar em dúvida sobre estilo, ritmo, efeito ou final, **consulte os exemplos**. Eles ficam no mesmo repositório, fora da pasta `skill`. Baixe só a pasta que precisar:
```bash
git -C /tmp/vc sparse-checkout add exemplos/modelos                 # 1 vídeo OFICIAL APROVADO por modelo (qualidade cheia)
git -C /tmp/vc sparse-checkout add exemplos/referencias-enviadas    # vídeos prontos que o Felipe mandou como referência
git -C /tmp/vc sparse-checkout add exemplos/todos-os-videos         # todas as versões geradas (inclui as reprovadas)
```
| pasta | o que tem | quando olhar |
|---|---|---|
| `exemplos/modelos/` | `01-reels-historia.mp4` … `10-mosaico-de-resultados.mp4` e `04-reels-na-batida-frames.mp4`: os **aprovados** | sempre: é o padrão a copiar |
| `exemplos/referencias-enviadas/01-02-reels-historia/` | Reels História prontos (Andreza, Anna Carolina, Cintia, Henrique, Karinne) | modelos 1 e 2 |
| `exemplos/referencias-enviadas/03-reels-momentos/` | Momentos (MTS): Ana Paula, João Gabriel, Rayssa, Giovanna | modelo 3 |
| `exemplos/referencias-enviadas/04-reels-na-batida/` | Na Batida (NBT): Ana Cristina, Ana Paula, Ana Carolina, Jaquelina, Lethicia, Mix, Rosana | modelo 4 (mosaico e frames) |
| `exemplos/referencias-enviadas/05-caras-e-bocas/` | Caras e Bocas (C&B): Rayssa, Rosana, Ana Paula | modelo 5 |
| `exemplos/referencias-enviadas/efeitos-e-outros/` | reels de referência dos efeitos e planejamentos | efeitos 1–19 |
| `exemplos/todos-os-videos/` | todas as versões (v1, v2…) geradas na criação; **a última de cada é a aprovada** | para ver o que foi corrigido |
| `exemplos/videos-finais-exemplo/` | `video-final-reels-historia-1.mp4` (referência 100% do modelo 1) | modelo 1 |

Para estudar um exemplo, monte uma folha de quadros e olhe:
`ffmpeg -i exemplo.mp4 -vf "fps=4,scale=-2:240,tile=10x4" -frames:v 1 folha.jpg`

## Passo a passo (todo modelo)

`<skill>` = a pasta onde está este SKILL.md (no modo comando: `/tmp/vc/skill`).

1. **Preparar** (uma vez por conversa): `python3 <skill>/lib/setup.py`
   (para efeitos 6 a 18 e modelos com o dentista falando: `python3 <skill>/lib/setup.py --fala`)
   (efeitos 1, 2, 4, 19, modelo 6 e começo automático no sorriso dos modelos 3 e 5: some `--3d` — malha real do rosto,
   contorno real de cada dente e medidor de sorriso. Sem `--3d` os efeitos 1, 2, 4 e o modelo 6 ainda funcionam, na versão simples)
2. **Assistir TODO o material:** pra cada vídeo que o usuário mandou, gere uma folha com MUITOS quadros (2 por segundo,
   o vídeo inteiro) e olhe todas:
   `ffmpeg -i take.mov -vf "fps=2,scale=-2:300,tile=8x4" folha_take_%02d.jpg`
   Anote em uma linha por take: o que acontece, onde, com que roupa, e o melhor segundo. **Agrupe por momento** (mesmo lugar,
   roupa e ação = o mesmo momento, mesmo que em vários arquivos). Classifique (antes/depois, de frente/lado/boca, bastidor,
   emoção/reação, vida pessoal). Se faltar algo obrigatório, peça em uma frase só o que falta.
3. **Música:** `python3 <skill>/lib/musica.py "<modelo>"` → use o `caminho` devolvido. Se o usuário mandou música, use a dele.
4. **Limpar a fala (todo vídeo com alguém falando, ANTES de montar):**
   `python3 <skill>/lib/limpar_fala.py video.mov --palavras` → leia TODAS as palavras e os `suspeitos` (vícios, repetições, recomeços)
   e decida o que sai. Depois: `python3 <skill>/lib/limpar_fala.py video.mov video_limpo.mp4 '{"tirar": [[t0, t1], ...]}'`
   (`"de"`/`"ate"` pra usar só um trecho). Leia a `fala_limpa` inteira; sobrou algo? ajuste e gere de novo.
   Use o **vídeo limpo** no modelo/efeito. (Modelos 1 e 2 limpam dentro do próprio plano, com `trechos`/`tirar` — mesma regra.)
5. **Montar:** siga o `MODELO.md` da pasta do modelo (escreve o `material.json` e roda o `render.py`). Leia os `avisos` do render.
6. **Conferente automático (OBRIGATÓRIO, em TODO vídeo, antes de entregar):**
   `python3 <skill>/lib/conferir.py <video_final.mp4> <material_ou_plano.json>`
   Ele faz folhas com um quadro a cada 0,5 s do vídeo INTEIRO e acusa: take curto/travado, a mesma cena (momento) repetida,
   arquivo repetido, P&B demais, vício de linguagem ("né", "tipo"), palavra repetida e final seco.
   - **Corrija TODOS os `problemas`** e gere de novo, até voltar vazio.
   - **Abra e olhe TODAS as folhas** (não só algumas) e leia a `fala_do_video_pronto` inteira. Confira também o que o
     script não pega: sorriso inteiro em todos os quadros, nenhum canto de boca cortado, cada cena combinando com a fala,
     cena de emoção nas falas de emoção, nada esticado/deformado, take feio (teto, borrado, tremido).
   - Só entregue quando o conferente não acusar nada e você tiver olhado todas as folhas.
7. **Entregar:** salve o vídeo em `/mnt/user-data/outputs/` e mande o .mp4 com uma frase. Ofereça uma vez: "quer outra versão com outra música?".

Arquivos enviados pelo celular têm limite de 30 MB cada. Se o vídeo do usuário não subir, peça para mandar
um trecho mais curto (5 a 15 s) ou gravado em 1080p.

## Modelos disponíveis
- Modelo 1 — Reels História: `modelos/01-reels-historia/MODELO.md`
- Modelo 2 — Reels História 2: `modelos/02-reels-historia-2/MODELO.md`
- Modelo 3 — Reels Momentos: `modelos/03-reels-momentos/MODELO.md`
- Modelo 4 — Reels na Batida: `modelos/04-reels-na-batida/MODELO.md`
- Modelo 5 — Caras e Bocas: `modelos/05-caras-e-bocas/MODELO.md`
- Modelo 6 — Reels Planejamento: `modelos/06-reels-planejamento/MODELO.md`
- Modelo 7 — Reels Protocolo Fotográfico: `modelos/07-reels-protocolo-fotografico/MODELO.md`
- Modelo 8 — Reels Carrossel: `modelos/08-reels-carrossel/MODELO.md`
- Modelo 9 — Atendimento 3 Telas: `modelos/09-atendimento-3-telas/MODELO.md`
- Modelo 10 — Mosaico de Resultados: `modelos/10-mosaico-de-resultados/MODELO.md`

- Efeitos 1 a 19: `efeitos/EFEITOS.md`

Fontes (para textos na tela): pasta `fonts/` — use `vc.fonte(nome, tamanho, peso)`.
