# Modelo 9 — Atendimento 3 Telas

**Como fica:** abre com **3 telas empilhadas ao mesmo tempo**: em cima a dentista trabalhando, no meio a boca no procedimento e embaixo o paciente reagindo.
Na batida corta para o **atendimento em sequência**: chegada, preparo, procedimento e closes, um take por batida, com fusão rápida e luz dourada vazando a cada 3 cortes.
Fecha com um **take longo da reação do paciente se vendo no espelho**: flash, a música abaixa e entra a voz dele. No fim a assinatura aparece digitada no fundo preto.
Cor quente em tudo. A assinatura fica pequena no topo o vídeo todo.
**Final (regra 10):** depois da reação, termina DEVAGAR na foto AMPLIADA do maior sorriso (`depois_fotos`). Sem fotos, fecha com a assinatura digitada.
Exemplo aprovado: Rayssa.

## Material
| campo | o que é | |
|---|---|---|
| `telas` | 3 vídeos, de cima para baixo: dentista trabalhando · **close da boca do DEPOIS (o mais bonito)** · reação do paciente. `{"arquivo", "inicio"}` | **obrigatório** |
| `takes` | 4 a 10 takes do atendimento **na ordem da história**: chegada/aperto de mão, paciente sentando, dentista preparando, procedimento, closes da boca | **obrigatório** |
| `reacao` | o paciente se vendo no espelho/celular. `{"arquivo", "inicio", "dur": 10, "som": 1.0}`; `"inicio": "auto"` acha o sorriso sozinho (precisa de `setup.py --3d`) | **obrigatório** |
| `depois_fotos` | 2 ou 3 fotos de estúdio do depois. A do maior sorriso fecha o vídeo | **recomendado** (regra 10) |
| `assinatura` | @ da clínica ou do dentista | opcional |
| `musica` | `python3 <skill>/lib/musica.py "modelo 9"` | **obrigatório** |

Opcionais em cada tela/take: `"foco"` (0 a 1: altura do que importa no quadro — 0.3 = rosto no alto, 0.6 = boca mais embaixo; padrão = acha o rosto sozinho) e `"lenta": true` (câmera lenta).

## Regras
- Vídeos **em pé**. Vídeo **horizontal** nas telas fica ótimo (a faixa já é horizontal). Nos takes, aparece inteiro sobre o fundo desfocado, e o render avisa.
- Na tela da boca o sorriso tem que caber **inteiro** na faixa. Se cortar, ajuste o `"foco"` daquela tela.
- Na reação use o momento em que o paciente **vê o sorriso pela primeira vez**. Sem nome de paciente na tela.
- **Ordem da história nos takes:** chegada/recepção (café) → detalhe do café → consulta (sorriso no monitor) → procedimento → closes. Analise todos os vídeos com folhas de quadros e coloque na ordem real do atendimento.
- **Tela do meio (boca): SEMPRE o DEPOIS, o close da boca MAIS BONITO** (regra do Felipe): o sorriso mais largo, simétrico, com os dentes todos aparecendo e lábios naturais. Sem antes, sem flash e **nunca foto de afastador**. Monte uma folha com todos os closes do depois e escolha. Se for foto, vira um vídeo de ~7 s com zoom lento, horizontal, e a boca inteira, com os dois cantos, na faixa.
- **A voz do paciente na reação tem que ser ouvida:** o script mede o volume da voz e aumenta até ~-17 dB, e a música abaixa para 18%. Confira a fala do vídeo pronto no conferente.
- Cada take dura 1 ou 2 batidas (sempre ~1 s ou mais). São as 3 telas + takes; a reação entra no drop da música.

## Rodar
```bash
python3 <skill>/lib/setup.py --3d          # só precisa do --3d para "inicio": "auto" na reação
python3 <skill>/lib/musica.py "modelo 9"
python3 <skill>/modelos/09-atendimento-3-telas/render.py material.json /mnt/user-data/outputs/Atendimento_3_Telas.mp4
```
Leva de 2 a 4 minutos. Confira a folha de quadros: as 3 telas com rosto/boca dentro da faixa, takes na ordem, reação com o sorriso inteiro.
