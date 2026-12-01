# Modelo 1 — Reels História

A história do paciente, narrada pelo dentista. Você (Claude) escreve o **plano** a partir da transcrição, e o script monta o vídeo.
Duração: 40 a 90 s, o tamanho da narração depois de cortadas as pausas.

## Regras do modelo (aprovadas)
- **Abertura de 4 a 6 s:** antes | depois do rosto lado a lado na faixa de cima, e o dentista narrando embaixo (`abertura`).
- **Narração:** sempre do dentista. Quando a narração cita o que o paciente disse ("ela até falou..."), entra o trecho com a
  **voz do paciente** (`fala_paciente`), encaixado logo depois da frase, sem falha.
- **Depois da abertura:** alterne os takes conforme a fala (`visuais`): clínica, paciente sorrindo, bastidores da sessão de
  fotos, conteúdo do Instagram do paciente, momentos de vida e profissionais. Nos vídeos pessoais, use os momentos de destaque
  (no palco, mostrando placa), não os de transição.
- **Planejamento:** em um momento do caso, entra a animação do planejamento do sorriso. Gere antes o **modelo 6**
  e coloque como `{"tipo": "pronto", "arquivo": "planejamento.mp4", "inicio": 3}`.
- **Final:** sempre o **print real do Instagram do dentista** que ele mandou (`print`). Nunca invente um print.
- **Takes:** cada um com pelo menos ~1 s. Nada de nome de paciente na tela. O sorriso sempre inteiro.

## Material que o dentista manda
- **Obrigatório:** o vídeo dele contando a história, as fotos de antes e depois do rosto e o print do Instagram dele.
- **Opcional:** vídeo do paciente falando, vídeos de bastidores, clínica, sessão de fotos, Instagram do paciente e momentos de vida.

## Passo a passo
1. `python3 <skill>/lib/setup.py --fala`
2. Escreva `plano.json` só com `{"narracao": "video.mov", "fala_paciente": [{"arquivo": "paciente.mov", "depois_de": 0, "de": 0, "ate": 1}]}`
   (se tiver vídeo do paciente) e rode:
   `python3 <skill>/modelos/01-reels-historia/render.py plano.json /mnt/user-data/outputs/Reels_Historia.mp4 --palavras`
   O comando devolve todas as palavras com o tempo, da narração e do paciente.
3. Leia a história e monte o plano completo (formato no topo do `render.py`):
   - `trechos` e `tirar`: tire erros, repetições e frases que não somam. As pausas são cortadas sozinhas.
   - `abertura.ate`: no fim da primeira frase, entre 4 e 6 s.
   - `visuais`: a cada frase que fala de algo que dá pra mostrar, coloque o vídeo ou a foto daquilo. Use `cheio` para tela cheia
     e `dividido` para o vídeo em cima com o dentista embaixo. Bastidores em P&B (`"pb": true`) ficam bonitos.
     Intercale com o dentista falando.
   - `fala_paciente`: `depois_de` = o tempo em que o dentista termina a frase que cita o paciente.
   - `escrita`: 1 a 3 frases curtas escritas à mão, quando ele enumera ou diz algo marcante.
   - `luz`: 1 ou 2 momentos de virada (a revelação do resultado).
   - `destaques` / `impacto`: 2 a 4 palavras-chave da história.
   - `print`: o print do Instagram, quando ele diz "me segue / visita meu perfil" ou nos últimos 3 a 4 s.
4. Rode sem `--palavras`. O vídeo leva de 2 a 6 minutos.
5. Confira a folha de quadros: abertura, a ordem dos takes, a fala do paciente no lugar e o print no final.
