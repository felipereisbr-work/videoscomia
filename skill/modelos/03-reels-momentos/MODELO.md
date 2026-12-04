# Modelo 3 — Reels Momentos

A fala e as reações do paciente conduzem o vídeo (revelação, risadas, falas emocionadas, abraço), com bastidores em
rajadas curtinhas e uma música emocional baixinha por baixo, que abaixa sozinha quando alguém fala. Duração: 30 a 45 s.
Exemplo aprovado: Rayssa (v3), montada no estilo das 3 referências do Felipe (Rayssa, João Gabriel, Ana Paula).

## REGRAS OBRIGATÓRIAS (pedidas e aprovadas pelo Felipe; seguir SEMPRE, sem exceção)

### 1. Abertura = o momento de MAIS EMOÇÃO
- O vídeo SEMPRE começa pelo pico de emoção do material: a revelação (tirar a mão da boca, primeira vez no espelho), grito, risada, fala emocionada, felicidade, surpresa, choro, abraço.
- Assista TODO o material antes, com folhas de quadros, e ache esse momento. A abertura usa o som original, em **P&B**, com 2 a 5 s.
- Se houver contagem ("três, dois, um") logo antes da revelação, ela pode entrar, porque cria expectativa.

### 2. Estrutura (igual às referências)
1. **Gancho em P&B:** o momento de mais emoção (regra 1).
2. **Rajada de bastidores:** 4 a 6 takes curtinhos em cor, ~0,4 s cada, no ritmo da música (câmera mostrando a foto, sessão de fotos, procedimento, close do sorriso). Use `"tipo": "rajada"`.
3. **Falas em cor:** a reação e as falas do paciente, na câmera aberta como foi gravada, sem zoom no rosto.
4. **Voz sobre o antes:** quando o paciente fala do antes ("antes eu tinha um dentinho mais infantil"), a voz continua e a imagem vira a **foto do antes sozinha, em tela cheia, em P&B**. Use `"sobre"` + `"sobre_a_partir"` + `"pb": true`.
5. Volta pras falas em cor ("10 de 10", "tá perfeito").
6. **Abraço ou carinho em P&B**, curto, sem a fala por cima.
7. **Final:** a fala mais forte que sobrou ("dentinho de famosa"), uma rajada de fotos de estúdio em cor e o vídeo rindo. **Termina no sorriso, sem cartela de logo.**

### 3. Fala perfeita e NUNCA cortada antes da hora
- Transcreva tudo e tire vícios ("né", "tipo"), pausas, recomeços e frases erradas, como em todos os modelos.
- **Cada pedaço vai até o fim da última palavra (e da risada) e só corta no silêncio.** O fim do pedaço é o `t1` da última palavra mais ~0,2 s, nunca o `t0`. A frase tem que dar pra escutar e entender inteira.
  - O script estica sozinho o pedaço que termina com som, até +0,7 s (`"ajustar_fim": true`), sem entrar na palavra seguinte.
  - Mesmo assim, confira o volume (`ia._energia`) em cada corte.
- Palavra que o transcritor errou ou gaguejo que ficou no som: corrija a legenda com `correcoes` ou apague com `tirar_legenda` (o som não muda). Nada de nome do paciente na legenda.
- **Vídeo sem som** (outro ângulo do mesmo momento) entra só como cena muda. A fala sai sempre do vídeo que tem áudio.

### 4. Cortes e transições
- **Só corte seco**, como as referências. O corte cai na fala ou na batida.
- **Proibido:** flash, luz vazando, zoom de soco, fusão entre cenas e tela dividida.
- Os pulos dentro de uma mesma fala ganham sozinhos uma fusão de 0,25 s, para não dar solavanco.
- **Takes com tempo:** a rajada é rápida de propósito. Fora dela, cada take fica pelo menos 3 batidas (2 a 3 s). Nada de take passando correndo.
- Nunca repetir cena ou momento. Takes não podem travar no fim.

### 5. Antes e depois
- **NUNCA o rosto inteiro do antes e do depois lado a lado.** Não fica bonito.
- O antes aparece sozinho, em tela cheia, em P&B, com a voz do paciente falando do antes (regra 2.4). O depois aparece nas fotos de estúdio e nos vídeos rindo, em cor.
- Sorriso sempre inteiro, nunca cortado.

### 6. P&B
- Neutro, sem puxar pro quente, em 3 ou 4 momentos: gancho, voz sobre o antes e abraço. Fica em torno de 30% do vídeo, como nas referências. A maioria do vídeo é colorida.

### 7. Legenda
- Pequena e branca, Inter Bold 50, com contorno fino escuro, a ~80% da altura (y 1545).
- Frase normal, com pontuação, 2 ou 3 palavras por vez, e cada bloco termina na pontuação.

### 8. Música
- Sempre da pasta do modelo (`musica.py "momentos"`), variando a faixa.
- **Música com propaganda ou locução é proibida.** A `12-momentos.mp3` tem marca d'água falada ("Artlist I/O") e nunca pode ser usada. O conferente acusa música com voz: se acusar, troque a faixa e avise o Felipe.

### 9. Conferente
- Rode `lib/conferir.py` no vídeo pronto e olhe TODAS as folhas.
- Leia a fala do vídeo pronto. Se tiver frase cortada, corte no meio da palavra, take curto ou cena repetida, corrija e gere de novo antes de entregar.

## Tipos de cena (formato completo no topo do `render.py`)
```json
{"tipo": "fala", "arquivo": "reacao.mov", "pedacos": [[15.7, 20.3]], "pb": true}
{"tipo": "rajada", "arquivos": [{"arquivo": "camera.mov", "inicio": 0.3}, "foto1.jpg", "foto2.jpg"]}
{"tipo": "fala", "arquivo": "reacao.mov", "pedacos": [[50.8, 55.5]], "sobre": "antes.jpg", "sobre_a_partir": 2.1, "pb": true}
{"tipo": "cena", "arquivo": "reacao.mov", "inicio": 37.75, "batidas": 6, "pb": true}
"tirar_legenda": [["reacao.mov", 52.37]],  "correcoes": {"errado": "certo"}
```
- `rajada`: cada item fica ~0,4 s. Para mudar, use `"passo"` em batidas.
- `sobre_a_partir`: em segundos dentro da fala. Antes desse tempo aparece quem está falando, em cor; depois aparece a imagem do `sobre`, em P&B.
- Opcionais que as referências **não** usam (só se o Felipe pedir): `lenta`, `boca`, `foto`, `virada`, `flash`, `luz`, `fim`, `"fusao"`.

## Passo a passo
1. `python3 <skill>/lib/setup.py --fala` e `python3 <skill>/lib/musica.py "momentos"` (nunca a `12-momentos`).
2. Assista todo o material: folhas de quadros de cada vídeo, sem pular nenhum. Ache o pico de emoção, os momentos de abraço, os bastidores e as fotos. Veja quais vídeos têm som.
3. Rode o `render.py` com `--palavras` (um plano com as cenas de `fala`) para ver todas as frases com o tempo de cada uma. Escolha as falas fortes e os cortes no silêncio.
4. Monte as `cenas` seguindo a estrutura da regra 2 e gere o vídeo (2 a 5 minutos).
5. Rode o conferente (regra 9), corrija e entregue.
