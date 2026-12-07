# Prompts para copiar (site do aluno)

Cada prompt é colado numa conversa NOVA do Claude, junto com as fotos/vídeos do paciente.

Regras que valem pra todos: nunca foto ou vídeo com afastador, fala perfeita, nada de cena repetida, sorriso sempre inteiro e conferente no final. Também vale a **regra 10**: o vídeo termina devagar na foto ampliada do maior sorriso (nos modelos 1 e 2 o final é o card do perfil).
Aprovados com material real: modelos 1, 2, 3, 4 Mosaico, 4 Frames e 6 (Rayssa) e 5 (Lethicia), 7, 8 e 9 (Rayssa) e 10 (8 pacientes da clínica).


## Exemplos para consultar
Todo prompt de modelo manda o Claude consultar os exemplos quando precisar. Eles ficam no GitHub:
- `exemplos/modelos/`: o vídeo **aprovado** de cada modelo, que é o padrão a copiar.
- `exemplos/referencias-enviadas/`: os vídeos prontos de referência que o Felipe mandou, separados por modelo (História, Momentos/MTS, Na Batida/NBT, Caras e Bocas/C&B, efeitos).
- `exemplos/todos-os-videos/`: todas as versões geradas na criação. A última de cada modelo é a aprovada.

## Modelo 1 — Reels História (✅ aprovado com material real)

**O que mandar:** o **vídeo principal da história** (você sozinho, olhando pra câmera, contando a história do paciente do começo ao fim, de 40 s a 1min30, sem edição), fotos de antes e depois do rosto e o print do seu Instagram. Se tiver: vídeo do paciente falando, bastidores, clínica, sessão de fotos, momentos de vida.

```
VideoClínica IA — modelo 1 (Reels História). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 1 com as fotos e vídeos que estou mandando.
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 2 — Reels História 2 (✅ aprovado com material real)

**O que mandar:** o mesmo do modelo 1 + fotos/vídeos da vida do paciente (para a órbita).

**Como sai:** legenda editorial (palavra-chave grande serifada) desde o início, sem headline. Nas enumerações de qualidades entra a escrita à mão, com a legenda pausada, um "toc" suave e a tela levemente escurecida.

```
VideoClínica IA — modelo 2 (Reels História 2). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 2 com as fotos e vídeos que estou mandando, cumprindo TODAS as "REGRAS OBRIGATÓRIAS" de /tmp/vc/skill/modelos/02-reels-historia-2/MODELO.md:
- legenda editorial do início ao fim, sem headline
- escrita à mão nas enumerações, com a legenda pausada, um "toc" suave por item e a tela escurecendo um pouco
- fala perfeita
- nada de cena repetida
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 3 — Reels Momentos (✅ aprovado com material real)

**O que mandar:** o vídeo da revelação/reação do paciente COM SOM (tirando a mão da boca, primeira vez no espelho, falas e abraço), vídeos curtos de bastidor (sessão de fotos, câmera, procedimento), fotos de estúdio do depois e a foto do antes.

**Como sai:** abre no momento de mais emoção em P&B, rajadas de bastidores, falas do paciente em cor com legenda pequena, voz sobre o antes em P&B, abraço em P&B e final no sorriso. Só corte seco.

```
VideoClínica IA — modelo 3 (Reels Momentos). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 3 com as fotos e vídeos que estou mandando, cumprindo TODAS as "REGRAS OBRIGATÓRIAS" de /tmp/vc/skill/modelos/03-reels-momentos/MODELO.md:
- abrir SEMPRE no momento de mais emoção, em P&B
- rajada de bastidores curtinha, falas em cor, voz sobre o antes em P&B, abraço em P&B, final no sorriso sem logo
- só corte seco: sem flash, sem luz vazando, sem zoom de soco, sem tela dividida, sem antes e depois de rosto lado a lado
- fala perfeita e NUNCA cortada antes da hora: cada frase até o fim da última palavra
- takes com tempo, sem cena repetida
- música sem propaganda
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 4 — Reels na Batida MOSAICO (✅ aprovado com material real)

**O que mandar:** no mínimo 2 fotos: antes e depois de frente, sorrindo. Fica bem melhor com: outra foto do antes, 2 ou 3 fotos do depois (uma de frente, uma de lado), vídeo do depois rindo e 2 a 4 vídeos curtos de bastidor com ação (câmera, sessão de fotos, procedimento).

**Como sai:** tela inicial com antes, depois e um vídeo da paciente na batida, bastidores em P&B, o depois revelado no drop, cortina de luz do antes pro depois, poses, bocas antes/depois, mosaico do depois com cartão por cima e final lento na foto ampliada do maior sorriso.

```
VideoClínica IA — modelo 4 (Reels na Batida). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 4 com as fotos e vídeos que estou mandando. Cumpra TODAS as "REGRAS OBRIGATÓRIAS" de /tmp/vc/skill/modelos/04-reels-na-batida/MODELO.md:
- tela inicial com um antes em foto, um depois em foto e um vídeo da paciente (se emocionando, no espelho ou sorrindo) + boca em close girada em pé
- bastidores em P&B
- drop no depois
- cortina de luz revelando o depois
- bocas antes/depois
- mosaico do depois com cartão por cima
- SEMPRE terminar na foto ampliada do maior sorriso, devagar
- nunca rosto inteiro lado a lado
- montagem sem take parado nem rosto ampliado
- sorriso sempre inteiro
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```


### Modelo 4 FRAMES — Na Batida Frames (✅ aprovado com material real)

**O que mandar:** o mesmo do modelo 4. Fica melhor com 2 vídeos de bastidor com ação, o vídeo do depois rindo e 2 ou 3 fotos do depois.

**Como sai:** tela cheia, um quadro por vez, alternando preto e branco (antes/bastidor) e cor (depois) a cada ~2 s na batida, e terminando devagar no maior sorriso.

```
VideoClínica IA — modelo 4 FRAMES (Reels na Batida — Frames). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 4 na subcategoria FRAMES (frames.py) com as fotos e vídeos que estou mandando, cumprindo os "Padrões da Na Batida FRAMES" de /tmp/vc/skill/modelos/04-reels-na-batida/MODELO.md:
- tela cheia, um quadro por vez
- P&B (antes/bastidor) ↔ COR (depois), ~2 s cada, corte seco na batida
- pares na mesma pose
- zoom lento
- close da boca inteira
- final devagar na foto ampliada do maior sorriso
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 5 — Caras e Bocas (✅ aprovado com material real)

**O que mandar:** um vídeo de emoção (reação ou consulta), vídeos do depois rindo/sorrindo (momentos diferentes), 1 vídeo ou foto do antes, close da boca do antes (vídeo ou foto) e 2 a 3 fotos REAIS do depois.

**Como sai:** abertura P&B na emoção, rajada de caras e bocas, takes longos de sorriso, close da boca em vídeo, antes P&B com brilhos, dupla exposição com câmera lenta, flash laranja nas bocas empilhadas e final devagar no maior sorriso.

```
VideoClínica IA — modelo 5 (Caras e Bocas). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 5 com as fotos e vídeos que estou mandando. Cumpra TODAS as "REGRAS OBRIGATÓRIAS" de /tmp/vc/skill/modelos/05-caras-e-bocas/MODELO.md:
- abertura P&B na emoção e rajada de caras e bocas
- takes longos do depois
- close da boca em vídeo
- antes em P&B com travadinha e brilhos
- dupla exposição com câmera lenta na volta pra cor
- flash laranja nas bocas
- momentos diferentes do depois
- bocas antes/depois empilhadas (nunca rosto inteiro lado a lado)
- final devagar na foto ampliada do maior sorriso
- só fotos REAIS do depois, nunca imagem gerada por IA
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 6 — Reels Planejamento (✅ aprovado com material real)

**O que mandar:** fotos OFICIAIS de antes e depois de frente, sorrindo. Recomendado: 2 ou 3 outras fotos oficiais do depois (risada, 3/4).

**Como sai:** guias faciais e mapeamento dente a dente sobre o antes, o desenho dourado do novo sorriso, o drop no depois, antes/planejamento/depois empilhados, poses e final devagar na foto ampliada do maior sorriso.

```
VideoClínica IA — modelo 6 (Reels Planejamento). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 6 com as fotos e vídeos que estou mandando. Termine SEMPRE devagar na foto ampliada do maior sorriso (regra 10).
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 7 — Reels Protocolo Fotográfico (✅ aprovado com material real)

**O que mandar:** fotos OFICIAIS do protocolo: frontal do antes e do depois (obrigatórias) + lateral direita e esquerda do antes e do depois.

```
VideoClínica IA — modelo 7 (Reels Protocolo Fotográfico). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 7 com as fotos e vídeos que estou mandando. Escolha em cada ângulo a foto do sorriso mais aberto, use o mesmo ângulo no antes e no depois, compare só as bocas e termine devagar na foto ampliada do maior sorriso (regra 10). Conferente no final.
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 8 — Reels Carrossel (✅ aprovado com material real)

**O que mandar:** 4 a 10 fotos e vídeos, na ordem: fotos do resultado e vídeos de bastidor, alternando.

```
VideoClínica IA — modelo 8 (Reels Carrossel). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 8 com as fotos e vídeos que estou mandando. Siga as REGRAS OBRIGATÓRIAS de /tmp/vc/skill/modelos/08-reels-carrossel/MODELO.md:
- SEMPRE alternando 1 foto, 1 vídeo, 1 foto, 1 vídeo... (começa com a foto do antes em P&B)
- analise cada vídeo antes: só trechos COM MOVIMENTO do começo ao fim do painel, nunca parado, nunca acabando no meio
- vídeos de sorriso espontâneo e caras e bocas em cor
- emoções (reação e abraço inteiro em câmera lenta) no MEIO
- fotos do depois no fim
- se faltar algum tipo, analise o material e faça parecido
- cada painel 2,2 a 3 s, sem repetir momento
- termine devagar na foto ampliada do maior sorriso
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 9 — Atendimento 3 Telas (✅ aprovado com material real)

**O que mandar:** 3 vídeos curtos para as telas (dentista trabalhando, boca no procedimento, paciente reagindo), 4 a 10 takes do atendimento na ordem (chegada, preparo, procedimento, closes) e o vídeo do paciente se vendo no espelho pela primeira vez, com o áudio. Se quiser, o @ da clínica.

```
VideoClínica IA — modelo 9 (Atendimento 3 Telas). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 9 com as fotos e vídeos que estou mandando. Analise todos os vídeos e coloque os takes na ordem real do atendimento (recepção, consulta, procedimento), a tela do meio é SEMPRE o close da boca do DEPOIS, o mais bonito (nunca afastador), deixe a voz do paciente audível na reação e termine devagar na foto ampliada do maior sorriso (regra 10). Conferente no final.
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Modelo 10 — Mosaico de Resultados (✅ aprovado com material real)

**O que mandar:** de 9 a 30 fotos de RESULTADO de pacientes diferentes (rosto de frente sorrindo ou close da boca). Se quiser, o @ da clínica.

```
VideoClínica IA — modelo 10 (Mosaico de Resultados). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o modelo 10 com as fotos que estou mandando. Cumpra as regras de /tmp/vc/skill/modelos/10-mosaico-de-resultados/MODELO.md:
- uma foto REAL por paciente, pacientes diferentes
- nunca afastador, nunca imagem de IA
- bocas inteiras em pé
- termine devagar na foto ampliada do maior sorriso (regra 10)
- conferente no final
Se precisar ver como fica, consulte os exemplos aprovados e as referências do Felipe: seção "Exemplos para CONSULTAR" do SKILL.md (git -C /tmp/vc sparse-checkout add exemplos/modelos exemplos/referencias-enviadas).
```

## Efeitos (todos prontos)

**O que mandar — efeitos 1 a 5:** fotos oficiais de frente do antes e do depois (+ outras fotos do depois, opcional).

**O que mandar — efeito 19 (Rosto 3D):** foto oficial de frente do antes e do depois (+ outras fotos do depois, opcional).

**O que mandar — efeitos 6 a 18:** o vídeo vertical do dentista falando. Para o 13 (Saindo da Moldura) mande também um vídeo/foto do paciente sorrindo; 16 (Recorte Adesivo): prints do Instagram ou fotos de sorrisos; 17 (Lupa no Sorriso): uma foto de sorriso; 18 (Órbita): 6 a 12 fotos de pacientes.

### Efeito 1 — Scanner Vertical

```
VideoClínica IA — efeito 1 (Scanner Vertical). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 1 com as fotos e vídeos que estou mandando.
```

### Efeito 2 — Scanner Horizontal

```
VideoClínica IA — efeito 2 (Scanner Horizontal). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 2 com as fotos e vídeos que estou mandando.
```

### Efeito 3 — Polaroid

```
VideoClínica IA — efeito 3 (Polaroid). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 3 com as fotos e vídeos que estou mandando.
```

### Efeito 4 — Zoom na Boca

```
VideoClínica IA — efeito 4 (Zoom na Boca). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 4 com as fotos e vídeos que estou mandando.
```

### Efeito 5 — Contagem Regressiva

```
VideoClínica IA — efeito 5 (Contagem Regressiva). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 5 com as fotos e vídeos que estou mandando.
```

### Efeito 6 — Texto Atrás da Cabeça

```
VideoClínica IA — efeito 6 (Texto Atrás da Cabeça). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 6 com as fotos e vídeos que estou mandando.
```

### Efeito 7 — Carimbo

```
VideoClínica IA — efeito 7 (Carimbo). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 7 com as fotos e vídeos que estou mandando.
```

### Efeito 8 — Checklist

```
VideoClínica IA — efeito 8 (Checklist). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 8 com as fotos e vídeos que estou mandando.
```

### Efeito 9 — Câmera Foco

```
VideoClínica IA — efeito 9 (Câmera Foco). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 9 com as fotos e vídeos que estou mandando.
```

### Efeito 10 — Chuva de Manchetes

```
VideoClínica IA — efeito 10 (Chuva de Manchetes). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 10 com as fotos e vídeos que estou mandando.
```

### Efeito 11 — Mensagens de Chat

```
VideoClínica IA — efeito 11 (Mensagens de Chat). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 11 com as fotos e vídeos que estou mandando.
```

### Efeito 12 — Barras de 100

```
VideoClínica IA — efeito 12 (Barras de 100). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 12 com as fotos e vídeos que estou mandando.
```

### Efeito 13 — Saindo da Moldura

```
VideoClínica IA — efeito 13 (Saindo da Moldura). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 13 com as fotos e vídeos que estou mandando.
```

### Efeito 14 — Preto e Branco Dramático

```
VideoClínica IA — efeito 14 (Preto e Branco Dramático). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 14 com as fotos e vídeos que estou mandando.
```

### Efeito 15 — Zoom Seco

```
VideoClínica IA — efeito 15 (Zoom Seco). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 15 com as fotos e vídeos que estou mandando.
```

### Efeito 16 — Recorte Adesivo

```
VideoClínica IA — efeito 16 (Recorte Adesivo). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 16 com as fotos e vídeos que estou mandando.
```

### Efeito 17 — Lupa no Sorriso

```
VideoClínica IA — efeito 17 (Lupa no Sorriso). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 17 com as fotos e vídeos que estou mandando.
```

### Efeito 18 — Órbita de Pacientes 3D

```
VideoClínica IA — efeito 18 (Órbita de Pacientes 3D). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 18 com as fotos e vídeos que estou mandando.
```

### Efeito 19 — Rosto 3D

```
VideoClínica IA — efeito 19 (Rosto 3D). Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e faça o efeito 19 com as fotos que estou mandando.
```

## Menu

```
VideoClínica IA — menu. Antes de tudo, rode no terminal:
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
Depois siga /tmp/vc/skill/SKILL.md e me mostre o menu.
```
