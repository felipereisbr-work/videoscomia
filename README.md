# VideoClínica IA — biblioteca

Arquivos que a skill **VideoClínica IA** baixa na hora de montar os vídeos.

```
musicas/<tipo-de-video>/   músicas de cada tipo de vídeo (qualquer .mp3/.wav/.m4a)
scripts/musica.py          escolhe a música pela pasta do tipo de vídeo
exemplos/modelos/          1 vídeo aprovado por modelo
exemplos/efeitos/          1 vídeo aprovado por efeito
```

## Pastas de música
| pasta | usada em |
|---|---|
| musicas/01-reels-historia | Reels História |
| musicas/02-reels-historia-2 | Reels História 2 |
| musicas/03-reels-momentos | Reels Momentos |
| musicas/04-reels-na-batida | Reels na Batida |
| musicas/05-caras-e-bocas | Caras e Bocas |
| musicas/06-reels-planejamento | Reels Planejamento |
| musicas/07-reels-protocolo-fotografico | Reels Protocolo Fotográfico |
| musicas/08-reels-carrossel | Reels Carrossel |
| musicas/efeitos | Pacote de efeitos |

**Para adicionar música:** é só jogar o MP3 na pasta do tipo de vídeo. Não existe lista de faixas para atualizar —
o script lê a pasta toda vez. Para tirar uma música, apague da pasta.

Regras de música: ver REGRAS-MUSICA.md (variar sempre, sem repetir faixa).
