# Modelo 3 — Reels Momentos

Bastidores e momentos marcantes do paciente, sem narração conduzindo. Pequenas falas de impacto se misturam às cenas,
na batida de uma música emocional, que abaixa sozinha quando alguém fala. Duração: 30 a 60 s.

## Regras do modelo (aprovadas)
- **REGRA DA ABERTURA (obrigatória):** o vídeo SEMPRE começa pelo momento de MAIS EMOÇÃO do material: a revelação (tirar a mão da boca, primeira vez no espelho), risos, falas emocionadas, felicidade, surpresa, choro, abraço.
  - Assista todo o material e ache o pico de emoção. É ali que o vídeo abre, com o som original, antes de qualquer bastidor.
  - Se houver contagem ("três, dois, um") antes da revelação, ela pode entrar: cria expectativa.
- **Vídeo sem som:** câmera que gravou o mesmo momento por outro ângulo, sem áudio, entra só como cena muda. A fala sai sempre do vídeo que tem som.
- **Efeitos das referências:** P&B pontual e neutro, rajada de takes curtinhos, voz por cima do antes em P&B e corte seco (detalhes abaixo). Câmera lenta (`"lenta": true`), `flash`, `luz`, `boca` e `fim` são opcionais e não estão nas referências.
- **Música:** sempre da pasta do modelo (`musica.py "momentos"`). Variar sempre.
- **NUNCA cortar a fala antes da hora.** Cada pedaço vai até o fim da última palavra, e da risada se houver, e só corta no silêncio. A frase tem que dar pra entender inteira.
  - O script estica sozinho o pedaço que termina com som, até +0,7 s (`"ajustar_fim": true`).
  - Mesmo assim, confira com o volume (`ia._energia`) e com as palavras: o fim do pedaço é o `t1` da última palavra mais uns 0,2 s, não o `t0`.
- **Takes com tempo:** cada cena com **pelo menos 3 batidas (~2 a 3 s)**. Câmera lenta e sorriso em cor: 4 a 6 batidas. Nada de take passando correndo.
- **Transições:** corte seco, como as referências. Os pulos dentro de uma mesma fala ganham uma fusão curtinha de 0,25 s para não dar solavanco. `"fusao": 0.4` liga uma fusão entre cenas, mas só use se o Felipe pedir.
- Sorriso sempre inteiro. Nada de nome na tela.
- **Música sem voz:** use só faixas da pasta do modelo, sem propaganda nem locução. Se ouvir voz na faixa, troque e avise o Felipe.

## Como as referências são montadas (3 vídeos analisados quadro a quadro: Rayssa, João Gabriel, Ana Paula)
Siga esta estrutura. É a fala do paciente que conduz o vídeo, com a música baixinha por baixo.
1. **Gancho em P&B (2 a 5 s):** o momento de mais emoção, com o som original (revelação, grito, risada, "dentinho de famosa", "perfeito, amei"). `"tipo": "fala", "pb": true`.
2. **Rajada de bastidores (~2 s):** 4 a 6 takes bem curtinhos em cor, um a cada meia batida (câmera mostrando a foto, sessão de fotos, procedimento, close do sorriso). `"tipo": "rajada"`.
3. **Fala longa em cor:** a reação e as falas do paciente, na mesma câmera, cortando só os vícios e as pausas.
4. **Voz por cima de outra imagem, em P&B:** quando o paciente fala do antes ("antes eu tinha um dentinho mais infantil"), a voz continua e a imagem vira a foto do antes ou o procedimento em P&B. Use `"sobre": "antes.jpg", "sobre_a_partir": 2.1, "pb": true` na cena de fala.
5. Volta pra fala em cor.
6. **Abraço ou momento de carinho em P&B**, curto.
7. **Final:** uma última fala forte, depois uma rajada de fotos de estúdio em cor e o vídeo rindo, terminando no sorriso. **Sem cartela de logo no fim** (`fim` é opcional).

Detalhes que as referências têm:
- **Só corte seco.** Nada de fusão, flash, luz vazando, zoom de soco ou tela dividida. O corte cai na fala ou na batida.
- **P&B:** neutro, sem puxar pro quente, em 3 ou 4 momentos (gancho, voz sobre o antes, abraço).
- **Legenda:** pequena e branca (Inter Bold 50, contorno fino escuro), a ~80% da altura (y 1545). Frase normal com pontuação, 2 ou 3 palavras por vez.
- **Enquadramento da fala:** a câmera aberta como foi gravada, sem zoom no rosto (`"zoom_fala": 1.0`).
- **Takes:** a rajada é rápida de propósito (meia batida). Fora dela, cada take fica pelo menos 3 batidas.

### Novos tipos de cena
```json
{"tipo": "rajada", "arquivos": [{"arquivo": "camera.mov", "inicio": 0.3}, "foto1.jpg", "foto2.jpg"], "passo": 0.5}
{"tipo": "fala", "arquivo": "reacao.mov", "pedacos": [[50.8, 55.5]], "sobre": "antes.jpg", "sobre_a_partir": 2.1, "pb": true}
"tirar_legenda": [["reacao.mov", 52.37]]
```
`tirar_legenda` apaga da legenda uma palavra que ficou errada ou gaguejada, sem mexer no som.

## Passo a passo
1. `python3 <skill>/lib/setup.py --fala` e `python3 <skill>/lib/musica.py "momentos"`
2. Escreva um `plano.json` com as cenas de `fala` (qualquer `pedacos`) e rode com `--palavras` pra ver as frases faladas.
3. Escolha 2 a 4 frases curtas de impacto e monte as `cenas` (formato no topo do `render.py`). Uma estrutura que funciona:
   1. fala de impacto
   2. 2 ou 3 bastidores em P&B, 3 batidas cada
   3. fala
   4. momento em câmera lenta
   5. `flash`
   6. sorriso em cor (`boca`, fotos, vídeo rindo)
   7. `virada`: o antes em tela cheia (P&B) e uma cortina de luz revela o depois em cor. **Não use antes e depois de rosto inteiro lado a lado** (não fica bonito).
   8. `fim` com o nome ou o logo da clínica
4. Rode sem `--palavras`. O vídeo leva de 2 a 4 minutos. Confira a folha de quadros.


**Começo automático no sorriso:** numa cena `cena` ou `boca` em vídeo, use `"inicio": "auto"` e o medidor de sorriso começa o take no sorriso mais aberto (precisa de `setup.py --3d`).
