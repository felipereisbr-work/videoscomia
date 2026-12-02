# Recursos de IA (lib/ia.py) — rodam no Claude do aluno, baixados do GitHub (pasta modelos-ia)

Preparar: `python3 <skill>/lib/setup.py --fala --3d --extras`

Licenças: tudo livre para uso comercial (MIT, Apache, BSD), exceto o recorte em vídeo (RVM, GPL-3.0).

| função | o que faz | tempo |
|---|---|---|
| `transcrever(video)` | palavras com tempo (Whisper base) | ~10 s / 30 s de fala |
| `transcrever_preciso(video)` | idem com Whisper small: erra menos a grafia | ~3x mais lento |
| `falantes(video, n=2)` | quem fala em cada trecho (dentista x paciente) | ~5 s / 20 s |
| `limpar_voz(video)` | voz sem ruído de fundo (.wav) | ~2 s |
| `Recorte()` / `RecorteVideo()` | recorte da pessoa (foto / vídeo estável) | 0,2–1 s / quadro |
| `profundidade(img)` + `foto3d(...)` | foto 3D com paralaxe | 1,5 s / foto |
| `malha(img)` | 478 pontos 3D do rosto (lábios, olhos, contorno) | instantâneo |
| `dentes_sam(img)` | contorno real de cada dente de cima | ~15 s / foto |
| `melhorar_foto(img)` | foto de celular mais nítida (Real-ESRGAN) | 10–40 s / foto |
| `interpolar(a, b, n)` | quadros intermediários: câmera lenta suave | ~0,3 s / quadro |

**lib/rosto.py** (rosto, mãos e sorriso — `setup.py --3d`)

| função | o que faz | tempo |
|---|---|---|
| `Rastreador()` | segue o rosto (478 pontos + expressões) e as mãos quadro a quadro | ~0,1 s / quadro |
| `medidor(video)` / `melhor_sorriso(video)` / `inicio_auto(video)` | nota do sorriso no tempo; momentos com o sorriso mais aberto | ~15 s / 15 s de vídeo |
| `guias(P)` | medidas reais: pupilas, linha média, comissuras, terços, largura do sorriso | instantâneo |
| `labios(P)` / `mascara_labios(P, h, w)` | contorno e máscara só dos lábios | instantâneo |
| `Rosto3D(img).render(giro, inclinação)` | o rosto de UMA foto vira 3D e gira, com luz e malha | ~0,2 s / quadro |
| `malha_volume(f, P, arestas)` | malha com volume (perto = mais clara) | instantâneo |
| `card_sorriso(foto)` | card quadrado padronizado: sorriso no centro, foto ruim melhorada | 1–20 s / foto |
| `cabelo(img)` | máscara fina do cabelo | ~0,1 s |

**lib/dentes.py**: `reais(img)` = contorno REAL de cada dente (Segment Anything) no formato do `mapear()`; `conferencia_real(img, mp, saida)`.

Use `melhorar_foto` em foto de antes escura/pequena antes de montar qualquer modelo; `limpar_voz` quando a gravação tiver ruído;
`transcrever_preciso` quando a legenda for o destaque do vídeo; `falantes` para achar a fala do paciente no modelo História.
