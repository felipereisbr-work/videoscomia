# Pacote de efeitos

## Efeitos 1 a 5 — antes e depois em fotos (prontos)
| nº | efeito | o que acontece |
|---|---|---|
| 1 | Scanner Vertical | Uma linha dourada atravessa o rosto do antes, da esquerda para a direita, mapeando com %. Volta "imprimindo" o depois. Depois vem a grade de bocas e as fotos do depois. |
| 2 | Scanner Horizontal | Mesma ideia, com a linha descendo e subindo. Depois vem antes \| depois e as fotos do depois. |
| 3 | Polaroid | Uma impressora "imprime" o antes e depois o depois, que revelam na batida. Termina com zoom no depois. |
| 4 | Zoom na Boca | Uma lupa redonda passa pelos dentes do antes. No drop entra a boca do depois. Depois vem antes \| depois. |
| 5 | Contagem Regressiva | "Presta atenção nesse sorriso" e 3…2…1 sobre o antes. No drop entra o DEPOIS. Depois vem antes \| depois. |

**Material (todos):** use fotos OFICIAIS, de frente, verticais, do mesmo paciente.
```json
{"antes_frente": "...", "depois_frente": "...", "depois_extra": ["outras fotos do depois (opcional, vão no final)"], "musica": "..."}
```
```bash
python3 <skill>/lib/musica.py "efeito N"
python3 <skill>/efeitos/0N-.../render.py material.json /mnt/user-data/outputs/Efeito_N.mp4
```
Leva de 1 a 2 minutos. Confira a folha de quadros: o sorriso tem que aparecer inteiro e o antes e o depois na ordem certa.

## Efeitos 6 a 18 — sobre o vídeo do dentista falando (em breve)
Usam legenda palavra por palavra e recorte da pessoa: texto atrás da cabeça, carimbo, checklist, câmera foco,
chuva de manchetes, mensagens de chat, barras de 100, saindo da moldura, P&B dramático, zoom seco, recorte adesivo,
lupa no sorriso e órbita de pacientes.
