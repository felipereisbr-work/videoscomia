# Modelo 3 — Reels Momentos

Bastidores e momentos marcantes do paciente, sem narração conduzindo. Pequenas falas de impacto se misturam às cenas,
na batida de uma música emocional, que abaixa sozinha quando alguém fala. Duração: 30 a 60 s.

## Regras do modelo (aprovadas)
- **REGRA DA ABERTURA (obrigatória):** o vídeo SEMPRE começa pelo momento de MAIS EMOÇÃO do material: a revelação (tirar a mão da boca, primeira vez no espelho), risos, falas emocionadas, felicidade, surpresa, choro, abraço.
  - Assista todo o material e ache o pico de emoção. É ali que o vídeo abre, com o som original, antes de qualquer bastidor.
  - Se houver contagem ("três, dois, um") antes da revelação, ela pode entrar: cria expectativa.
- **Vídeo sem som:** câmera que gravou o mesmo momento por outro ângulo, sem áudio, entra só como cena muda. A fala sai sempre do vídeo que tem som.
- **Bastidores:** em P&B no começo. O resultado aparece em cor depois de um **flash**.
- **Efeitos das referências:** P&B pontual, flashes, câmera lenta (`"lenta": true`), tela dividida (`dividido`),
  luz vazando (`luz`), zoom lento no sorriso (`boca`) e fade para o logo ou nome da clínica (`fim`).
- **Música:** sempre da pasta do modelo (`musica.py "momentos"`). Variar sempre.
- **Takes:** cada cena com pelo menos 2 batidas. Sorriso sempre inteiro. Nada de nome na tela.

## Passo a passo
1. `python3 <skill>/lib/setup.py --fala` e `python3 <skill>/lib/musica.py "momentos"`
2. Escreva um `plano.json` com as cenas de `fala` (qualquer `pedacos`) e rode com `--palavras` pra ver as frases faladas.
3. Escolha 2 a 4 frases curtas de impacto e monte as `cenas` (formato no topo do `render.py`). Uma estrutura que funciona:
   1. fala de impacto
   2. 3 a 5 bastidores em P&B, 2 batidas cada
   3. fala
   4. momento em câmera lenta
   5. `flash`
   6. sorriso em cor (`boca`, fotos, vídeo rindo)
   7. `dividido` antes | depois
   8. `fim` com o nome ou o logo da clínica
4. Rode sem `--palavras`. O vídeo leva de 2 a 4 minutos. Confira a folha de quadros.


**Começo automático no sorriso:** numa cena `cena` ou `boca` em vídeo, use `"inicio": "auto"` e o medidor de sorriso começa o take no sorriso mais aberto (precisa de `setup.py --3d`).
