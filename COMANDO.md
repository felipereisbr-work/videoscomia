# Comando do aluno

Colar no início da conversa (ou uma vez em Configurações → Perfil → Preferências pessoais):

```
VideoClínica IA: quando eu pedir "menu", "modelo N" ou "efeito N", rode no terminal
rm -rf /tmp/vc; git clone -q --depth 1 --filter=blob:none --sparse https://github.com/felipereisbr-work/videoscomia /tmp/vc && git -C /tmp/vc sparse-checkout set skill
(se /tmp/vc já existir, rode git -C /tmp/vc pull -q) e siga as instruções de /tmp/vc/skill/SKILL.md.
```
