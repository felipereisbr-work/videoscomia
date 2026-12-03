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
  Entra só o **cabeçalho** do perfil (foto, @, nome, posts/seguidores), num card pequeno, quando ele diz "clique no link do perfil",
  com a legenda continuando embaixo. Confira o card antes: rode com `--card` e abra a imagem `_card.png`.
  Se cortou errado (pegou a bio ou cortou os números), ajuste `"recorte": [y0, y1]` em frações da altura do print (padrão `[0.065, 0.230]`).
- **Fim:** o vídeo respira ~0,8 s depois da última palavra e escurece (nunca termina seco). Ajuste com `"respiro_final"`.
- **Takes:** cada um com pelo menos ~1 s. Nada de nome de paciente na tela. O sorriso sempre inteiro.

## Material que o dentista manda
- **Obrigatório:** o **VÍDEO PRINCIPAL DA HISTÓRIA**, as fotos de antes e depois do rosto e o print do Instagram dele.
- **Vídeo principal da história (sem ele NÃO monte):** o dentista, sozinho, olhando pra câmera, **contando a história do paciente**
  do começo ao fim: como o paciente chegou, o que ele queria, o que foi feito, a reação no final e o convite pro seguidor.
  De 40 s a 1min30, em pé, **sem edição e sem legenda**. É ele que conduz o vídeo todo.
  - Se não veio, **peça antes de qualquer coisa**: "Me manda o vídeo principal: você contando a história do paciente olhando pra câmera."
  - **Nunca use outro take no lugar**: conversa entre dentista e paciente na cadeira, depoimento do paciente, bastidor com fala.
    Esses entram como `visuais` ou `fala_paciente`, nunca como `narracao`.
  - Se o vídeo que veio já está editado (com legenda, cortes ou fotos por cima), peça o vídeo original, sem edição.
- **Opcional:** vídeo do paciente falando, vídeos de bastidores, clínica, sessão de fotos, Instagram do paciente e momentos de vida.


## Roteiro inteligente (OBRIGATÓRIO — é isso que separa um vídeo bom de um vídeo amador)
Referência a seguir 100%: `exemplos/videos-finais-exemplo/video-final-reels-historia-1.mp4` no GitHub.

### 1. Limpar a fala (leia a transcrição INTEIRA, palavra por palavra, com os tempos)
- Tire com `tirar`: erros, frase errada, gaguejo, palavra repetida ("mais mais"), falso começo, frase que não termina,
  vícios de linguagem ("né", "tipo", "assim", "então" repetido, "é...", "hã"), e trecho confuso que não dá pra entender.
- Corte sempre **entre palavras** (fim de uma palavra → começo da próxima), nunca no meio. As pausas > 0,3 s já saem sozinhas.
- Frase bagunçada (ex.: "clique no perfil aqui no meu link aqui do meu perfil") vira uma frase limpa tirando os pedaços
  certos ("clique no link aqui do meu perfil"). Se não der pra limpar sem ficar estranho, tire a frase inteira.
- Legenda: corrija as palavras que a transcrição errou com `correcoes` (todas as vezes) ou `correcoes_tempo`
  (`[[95.0, "no"]]` = só a palavra que começa nesse segundo). Ex.: "exagiros" → "exageros", "armônica" → "harmônica".
- Nome do paciente não aparece escrito na tela: troque por `""` em `correcoes`.

### 2. Assistir os b-rolls antes de escolher
Para CADA vídeo e foto que o dentista mandou, gere uma folha de quadros e olhe:
`ffmpeg -i take.mov -vf "fps=1,scale=-2:300,tile=8x2" -frames:v 1 folha_take.jpg`
Anote em uma linha o que acontece e o melhor segundo (ex.: "IMG_3757: paciente na cadeira vendo o sorriso no celular, reação forte em 2 s").

### 3. Casar cada frase com a cena que mais combina pelo SENTIDO
| a fala diz... | entra |
|---|---|
| o paciente chegou / o que ele queria (1ª frase) | abertura: antes \| depois em cima, dentista embaixo |
| a fala do próprio paciente citada ("ela falou: eu gosto do meu sorriso...") | foto do DEPOIS em tela cheia com aproximação lenta |
| quem ele é: profissão, vida, estilo | fotos/vídeos da vida dele (P&B fica bonito aqui), em tela dividida |
| objetivo, planejamento, "refinar", "não criar exageros" | o planejamento na tela / consulta |
| "trabalhamos com detalhes e precisão" | close do procedimento |
| "proporção", "naturalidade", o resultado | foto do depois (com escrita à mão) |
| "quando ele se viu pela primeira vez" / a reação | o vídeo da reação (espelho, celular, abraço), tela dividida |
| a vida mudou, autoestima | vídeos/fotos dele depois, vivendo (redes sociais) |
| agradecimento e chamada final | dentista falando + print do Instagram no "clique no link" |

- O dentista falando aparece entre os b-rolls (mais ou menos metade do tempo).
- **Nunca repetir cena no mesmo vídeo.** CENA = o MOMENTO/AÇÃO, não o arquivo. O mesmo momento filmado em vários vídeos
  (ex.: a paciente na mesa da consulta levantando e indo abraçar, gravada em 3 arquivos) é UMA cena: use uma vez só, num
  bloco contínuo e na ordem em que aconteceu (levanta → abraça). Nunca mostre a pessoa levantando, depois sentada de novo,
  depois levantando outra vez. Cada vídeo e cada foto entra uma vez só (a foto do depois da abertura também conta).
  Antes de montar, agrupe os takes por momento (olhe as folhas: mesma roupa, mesmo lugar, mesma ação = mesmo momento).
  Faltou b-roll pra uma frase? Deixe o dentista falando — é melhor que repetir.
- **Emoção casa com emoção:** abraço, sorriso, risada, reação no espelho/celular, choro, pulo de alegria entram SÓ nas frases
  de resultado e emoção da história ("quando ela se viu", "ela amou", "ficou lindo", "estou diferente", "dentinho de famosa",
  "autoestima", "obrigada por confiar"). Nunca use uma cena de emoção numa frase técnica (planejamento, procedimento) ou de
  apresentação. E a cena mais forte (abraço, primeira reação) vai na frase mais forte.
- **Vida pessoal do paciente tem prioridade:** quando a fala apresenta o paciente (o que ele é, o que faz, o dia a dia —
  "ela é modelo, estilista..."), use os takes/fotos da VIDA dele que combinam com aquilo (trabalhando, desfilando, viajando,
  com a família). Só sem esse material use bastidores da clínica no lugar.
- **Cor:** a maioria colorida. **Uns 20% dos takes em P&B** (`"pb": true`) — ex.: 2 de 10 —, de preferência fotos da vida do
  paciente ou um bastidor de clima. Nunca P&B numa cena de emoção do resultado.
- **Take do tamanho da fala:** o trecho do vídeo precisa durar o tempo da frase. Veja a duração de cada take; se for curto,
  encurte a cena (`ate`) ou escolha outro take. O render nunca congela o fim do take: ele recua o `inicio` e, no último caso,
  deixa o take um pouco mais lento — e avisa em `avisos` (leia os avisos e corrija).
- Fala do próprio paciente (`fala_paciente`): use o trecho mais forte dele, logo depois da frase do dentista que fala daquilo.

### 4. Conferir o vídeo final (OBRIGATÓRIO antes de entregar)
- Rode o conferente: `python3 <skill>/lib/conferir.py <saida.mp4> plano.json` — corrija tudo que ele acusar e olhe TODAS as folhas.
- Transcreva o vídeo gerado: `python3 -c "import sys; sys.path.insert(0,'<skill>/lib'); import ia, json; print(' '.join(w['w'] for w in ia.transcrever('<saida.mp4>')))"`
  e LEIA: tem que soar como uma fala contínua e natural, sem palavra cortada, repetida ou frase quebrada.
  Achou erro? ajuste `tirar` e gere de novo. Ainda sobrou um pedaço (ex.: o "né" ou o nome)? Veja o volume em volta
  pra achar o silêncio certo entre as palavras:
  `python3 -c "import sys; sys.path.insert(0,'<skill>/lib'); import ia; _,r=ia._energia('<narracao>'); a=66.0; print([(round(a+i/50,2), int(v*1000)) for i,v in enumerate(r[int(a*50):int((a+2)*50)])])"`
  (números baixos = silêncio; cada palavra é um "morro" de números altos). Corte de um silêncio a outro.
- Olhe a folha de quadros: cada cena combina com o que está sendo dito? maioria colorida? sorriso inteiro?

## Passo a passo
1. `python3 <skill>/lib/setup.py --fala`
2. Escreva `plano.json` só com `{"narracao": "video.mov", "fala_paciente": [{"arquivo": "paciente.mov", "depois_de": 0, "de": 0, "ate": 1}]}`
   (se tiver vídeo do paciente) e rode:
   `python3 <skill>/modelos/01-reels-historia/render.py plano.json /mnt/user-data/outputs/Reels_Historia.mp4 --palavras`
   O comando devolve todas as palavras com o tempo, da narração e do paciente.
3. Leia a história e monte o plano completo (formato no topo do `render.py`):
   - `trechos` e `tirar`: siga o **Roteiro inteligente, passo 1** (limpar a fala).
   - `abertura.ate`: no fim da primeira frase, entre 4 e 6 s.
   - `visuais`: siga o **Roteiro inteligente, passos 2 e 3** (assistir os b-rolls e casar com a fala). `cheio` = tela cheia,
     `dividido` = vídeo em cima com o dentista embaixo. A maioria colorida; P&B (`"pb": true`) só em 1 a 3 momentos.
   - `fala_paciente`: `depois_de` = o tempo em que o dentista termina a frase que cita o paciente.
   - `escrita`: 1 a 3 frases curtas escritas à mão, quando ele enumera ou diz algo marcante.
   - `luz`: 1 ou 2 momentos de virada (a revelação do resultado).
   - Legenda: pequena e discreta (padrão do modelo, como a referência). `destaques` / `impacto` só se usar `"legenda_estilo": "forte"`.
   - `print`: o print do Instagram, quando ele diz "me segue / visita meu perfil" ou nos últimos 3 a 4 s.
4. Rode sem `--palavras`. O vídeo leva de 2 a 6 minutos.
5. **Roteiro inteligente, passo 4:** transcreva o vídeo final e leia (cortes naturais), e confira a folha de quadros
   (cada cena com a frase certa, maioria colorida, fala do paciente no lugar, print no final). Corrija e gere de novo se precisar.
