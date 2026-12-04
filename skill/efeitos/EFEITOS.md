# Pacote de efeitos

## Efeitos 1 a 5 — antes e depois em fotos (prontos)
| nº | efeito | o que acontece |
|---|---|---|
| 1 | Scanner Vertical | Uma linha dourada atravessa o rosto do antes, da esquerda para a direita, mapeando com %. Volta "imprimindo" o depois. Depois vem a grade de bocas e as fotos do depois. |
| 2 | Scanner Horizontal | Mesma ideia, com a linha descendo e subindo. Depois vem antes \| depois e as fotos do depois. |
| 3 | Polaroid | Uma impressora "imprime" o antes e depois o depois, que revelam na batida. Termina com zoom no depois. |
| 4 | Zoom na Boca | Uma lupa redonda passa pelos dentes do antes. No drop entra a boca do depois. Depois vem antes \| depois. |
| 5 | Contagem Regressiva | "Presta atenção nesse sorriso" e 3…2…1 sobre o antes. No drop entra o DEPOIS. Depois vem antes \| depois. |

| 19 | Rosto 3D | O rosto do antes vira um modelo 3D que gira na batida: malha, lábios separados em dourado e as medidas reais (terços do rosto, linha média, largura do sorriso). Flash e o depois gira em 3D. Fecha nas fotos do depois. Pasta `efeitos/19-rosto-3d`. |

Com `setup.py --3d`, os efeitos 1 e 2 usam a **malha real do rosto** (478 pontos com volume, lábios em dourado, pontos de medida)
e o efeito 4 passa a lupa pelo **contorno real de cada dente** (IA). Sem `--3d` usam a versão simples.

**Material (todos):** use fotos OFICIAIS, de frente, verticais, do mesmo paciente.
```json
{"antes_frente": "...", "depois_frente": "...", "depois_extra": ["outras fotos do depois (opcional, vão no final)"], "musica": "..."}
```
```bash
python3 <skill>/lib/musica.py "efeito N"
python3 <skill>/efeitos/0N-.../render.py material.json /mnt/user-data/outputs/Efeito_N.mp4
```
Leva de 1 a 2 minutos. Confira a folha de quadros: o sorriso tem que aparecer inteiro e o antes e o depois na ordem certa.

## Efeitos 6 a 18 — sobre o vídeo do dentista falando (prontos)
Todos usam o mesmo motor: `efeitos/fala/render.py`. Ele coloca legenda palavra por palavra (a skill transcreve sozinha)
e aplica o efeito no momento certo da fala. O resultado é um vídeo curto (4 a 10 s) de um trecho da fala.

| nº | efeito | `tipo` | o que precisa além do vídeo |
|---|---|---|---|
| 6 | Texto Atrás da Cabeça | `texto_atras` | a palavra forte (sai da fala); opcional `subtexto` ("+ MAIS CHANCE") |
| 7 | Carimbo | `carimbo` | o texto do carimbo ("NÃO É EXAGERO") |
| 8 | Checklist (pílulas) | `checklist` | `titulo` + itens que "ticam" quando a pessoa fala cada um |
| 9 | Câmera Foco | `camera_foco` | `rotulo` ("1º PONTO DE ATENÇÃO") |
| 10 | Chuva de Manchetes | `manchetes` | palavras/frases que caem quando são faladas |
| 11 | Mensagens de Chat | `chat` | mensagens (a última pode ser `"eu"`, balão azul) |
| 12 | Barras de 100 | `barras` | `titulo` + itens que enchem até 100% quando falados |
| 13 | Saindo da Moldura | `moldura` | `fundo`: vídeo ou foto do paciente (fica desfocado atrás); opcional `texto_baixo` |
| 14 | Preto e Branco Dramático | `pb` | — |
| 15 | Zoom Seco | `zoom_seco` | `tempos`: momentos do soco de zoom (palavras fortes) |
| 16 | Recorte Adesivo | `adesivo` | `fundo`: prints/fotos (ex.: feed do Instagram, sorrisos) que trocam atrás; opcional `texto` |
| 17 | Lupa no Sorriso | `lupa` | `foto`: foto do sorriso de um paciente; opcional `texto` gigante atrás |
| 18 | Órbita de Pacientes 3D | `orbita` | `fotos`: 6 a 12 fotos de pacientes; opcional `texto` gigante atrás. Os cards giram em 3D (perspectiva, os de trás desfocados), acompanham a cabeça, saem da mão dela (`"da_mao": false` desliga) e passam por trás do corpo. As fotos viram cards padronizados: sorriso no centro, mesma escala, foto ruim é melhorada. Opcionais: `velocidade` (0.8), `inclinacao` (13). **Fotos da vida do paciente** (corpo inteiro, rua, Instagram): `"vida": true` — o card mostra o rosto e o colo, sem zoom na boca |

### Passo a passo
1. `python3 <skill>/lib/setup.py --fala` (uma vez por conversa; baixa transcrição e recorte, ~1 min).
2. Escreva `material.json` com `{"video": "dentista.mov"}`.
3. Rode `python3 <skill>/efeitos/fala/render.py material.json /mnt/user-data/outputs/Efeito.mp4 --palavras`.
   O comando devolve cada palavra com o tempo em que é falada.
   A grafia pode vir errada; corrija em `correcoes` (ex.: `{"exagiros": "exageros"}`). O tempo das palavras está certo.
4. Escolha um trecho bom de 4 a 10 s (`inicio`, `fim`), que comece e termine em frase completa, e o momento do efeito,
   pelo tempo das palavras. Coloque em `destaques` 1 ou 2 palavras-chave do trecho (aparecem sozinhas, douradas, em itálico) e em `impacto` 1 ou 2 palavras fortes (sozinhas, douradas, maiúsculas condensadas).
5. Coloque o efeito em `efeitos` e gere (sem `--palavras`). Leva de 1 a 3 minutos (efeitos com recorte demoram mais).
6. Confira a folha de quadros. A legenda não pode cobrir o sorriso, e o efeito tem que entrar na palavra certa.

### Exemplos de `efeitos` (tempos em segundos do vídeo original)
```json
{"tipo": "texto_atras", "texto": "SORRISO", "subtexto": "+ MAIS CHANCE", "t0": 1.9, "t1": 4.0}
{"tipo": "carimbo", "texto": "NÃO É EXAGERO", "t0": 2.1, "t1": 3.4}
{"tipo": "checklist", "titulo": "É UM CONJUNTO", "itens": [["SORRISO", 1.2], ["ROSTO", 2.0], ["POSTURA", 2.9]], "t0": 0.6, "t1": 4.5}
{"tipo": "camera_foco", "rotulo": "1º PONTO DE ATENÇÃO", "t0": 1.0, "t1": 4.0, "t_rotulo": 2.2}
{"tipo": "manchetes", "itens": [["PESQUISAS", 0.8], ["PERCEPÇÃO FACIAL", 1.9], ["COMPORTAMENTO SOCIAL", 3.0]], "t0": 0.5, "t1": 5.0}
{"tipo": "chat", "mensagens": [["Vamos conversar?", 0.6], ["Confio em você.", 1.8], ["Você está contratado!", 3.2, "eu"]], "t0": 0.4, "t1": 4.0}
{"tipo": "barras", "titulo": "SORRISO EM DIA", "itens": [["SEGURANÇA", 1.0], ["PREPARO", 2.2], ["PROFISSIONALISMO", 3.4]], "t0": 0.5, "t1": 5.0}
{"tipo": "moldura", "fundo": "paciente_sorrindo.mov", "texto_baixo": "tudo isso aqui na clínica", "t0": 0, "t1": 5.0}
{"tipo": "pb", "t0": 0, "t1": 5.0}
{"tipo": "zoom_seco", "tempos": [1.4, 3.1], "dur": 0.8, "zoom": 1.25}
{"tipo": "adesivo", "fundo": ["print_feed1.png", "sorriso1.jpg", "sorriso2.jpg"], "texto": "CONFIANÇA", "t0": 0, "t1": 4.5}
{"tipo": "lupa", "foto": "sorriso_paciente.jpg", "texto": "SORRISO", "t0": 0.8, "t1": 4.4, "t_texto": 2.5}
{"tipo": "orbita", "fotos": ["p1.jpg", "p2.jpg", "p3.jpg", "p4.jpg", "p5.jpg", "p6.jpg"], "texto": "SORRISO", "t0": 0.6, "t1": 4.6}
```
Dá pra combinar efeitos no mesmo vídeo, desde que em momentos diferentes. Exemplos: pb + carimbo, ou checklist + zoom_seco.
Fotos e vídeos de pacientes: nunca colocar nome de paciente na tela.


**Antes de qualquer efeito 6 a 18:** limpe a fala do vídeo com `lib/limpar_fala.py` (vícios, pausas, recomeços — regra 9 do SKILL.md) e use o vídeo LIMPO no efeito.


**Checklist — estilos:** padrão `"estilo": "pilulas"` (etiquetas brancas com check preto, entrando item por item no tempo da fala, do lado esquerdo do peito; `titulo` opcional pequeno em cima). Outros: `"3d"` (cartão de vidro) e `"simples"` (cartão branco antigo). Posição: `"x"`, `"y"`.


## Estilos de legenda (`legenda_estilo`)
- `forte` (padrão dos efeitos 6–18): caixa alta, palavra por palavra.
- `discreta` (padrão do modelo 1): pequena, frase normal.
- `editorial` (padrão do modelo 2): palavra-chave grande serifada + linhas finas, cada palavra saindo do desfoque. Opcional: `manchete`. As regras completas estão em `modelos/02-reels-historia-2/MODELO.md`.
