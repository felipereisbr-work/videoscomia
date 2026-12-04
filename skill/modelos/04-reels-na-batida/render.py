#!/usr/bin/env python3
"""Modelo 4 — Reels na Batida.
Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.

Uso:  python3 render.py material.json saida.mp4
material.json:
{
  "antes_frente":  "foto do antes, de frente, sorrindo",          (obrigatório)
  "depois_frente": "foto do depois, de frente, sorrindo",         (obrigatório)
  "antes_lado":    "antes 3/4 ou de lado",                          (opcional)
  "depois_lado":   "depois 3/4 ou de lado",                         (opcional)
  "antes_boca":    "close só da boca, antes",                       (opcional)
  "depois_boca":   "close só da boca, depois",                      (opcional)
  "depois_extra":  ["outras fotos do depois (risada, pose)"],       (opcional)
  "depois_video":  {"arquivo": "vídeo do depois sorrindo", "inicio": 2.0},   (opcional; inicio em segundos)
  "bastidores":    [{"arquivo": "vídeo da clínica/bastidor", "inicio": 1.0}], (opcional, até 4; viram P&B)
  "musica":        "caminho da música (de scripts/musica.py)"       (obrigatório)
}
Estrutura (em batidas): montagem do antes 2x2 → bastidores P&B → antes em tela cheia → DROP: depois →
antes|depois lado a lado → poses do depois → boca antes/depois → pisca-pisca → mosaico final.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image, ImageOps

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1]))
P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)

# REGRA: foto horizontal nunca em quadro vertical. Foto deitada é girada (vc.foto). Horizontal de verdade só entra
# em tela dividida (aqui: boca antes em cima / depois embaixo); nos outros lugares é ignorada.
avisos = []
def st(key, path=None):
    path = path or cfg.get(key)
    if not path: return None
    im = foto(P(path)); return (im, rosto(im), horizontal(im))
def vert(s, nome):
    if s and s[2]: avisos.append(f'{nome}: foto horizontal — usada só em tela dividida ou ignorada'); return None
    return s

aF, dF = st('antes_frente'), st('depois_frente')
if not aF or not dF: sys.exit('faltou antes_frente ou depois_frente')
for nome, s in (('antes_frente', aF), ('depois_frente', dF)):
    if s[2]: sys.exit(f'a foto {nome} está na horizontal — peça a mesma foto na VERTICAL (em pé)')
    if s[1] is None: sys.exit(f'não achei o rosto na foto {nome} — precisa ser foto do rosto de frente')
a34, d34 = vert(st('antes_lado'), 'antes_lado'), vert(st('depois_lado'), 'depois_lado')
a34 = a34 if a34 and a34[1] else None; d34 = d34 if d34 and d34[1] else None
aB, dB = st('antes_boca'), st('depois_boca')                # podem ser horizontais: só vão na tela dividida
extras = [s for s in (vert(st(None, p), 'depois_extra') for p in cfg.get('depois_extra', [])) if s and s[1]]

def cell(s): return enquadra(s[0], s[1], 540, 960, 400, 150)
def full(s): return enquadra(s[0], s[1], W, H, 800, 300)
def mboca(s_boca, s_frente, w, h, lr):          # close de boca: usa a foto de boca se tiver, senão recorta da frontal
    if s_boca: return boca(s_boca[0], s_boca[1], w, h, lr)
    return boca(s_frente[0], s_frente[1], w, h, lr)

# ---------------- música e batidas: o DROP da música cai na revelação do depois (batida 14)
m = batidas(cfg['musica']); bt = m['batidas']
N_ANTES, N_DEPOIS = 14, 19
if len(bt) < N_ANTES + N_DEPOIS: sys.exit('música curta demais para o modelo (precisa de ~33 batidas)')
j = melhor_drop(m, N_ANTES, N_DEPOIS)
B = lambda i: bt[j - N_ANTES + i]
T0 = max(0.0, B(0) - 0.08); END = B(30) + 2 * (B(31) - B(30)) if j - N_ANTES + 31 < len(bt) else B(30) + 1.2
beat = B(1) - B(0)

# ---------------- peças (padrões das referências do Felipe — ver MODELO.md)
cA_FR = cell(aF); cD_FR = cell(dF)
cA_2 = cell(a34) if a34 else pb(cA_FR).transpose(Image.FLIP_LEFT_RIGHT)          # segunda foto do antes
fotos_dep = [x for x in [d34] + extras if x]
cD_2 = cell(fotos_dep[0]) if fotos_dep else cD_FR.transpose(Image.FLIP_LEFT_RIGHT)
def boca_cel(sb, sf, w, h):                       # boca horizontal girada em pé ocupando o quadro (boca inteira, com margem)
    if sb and sb[2]: return em_pe(sb[0], w, h)
    return mboca(sb, sf, w, h, 0.75)
cA_M = boca_cel(aB, aF, 540, 960); fA_M = boca_cel(aB, aF, W, H); fD_M = boca_cel(dB, dF, W, H)

bastF = [clipe(P(b['arquivo']), b.get('inicio', 0.5), int(1.2 * beat * FPS) + 10, size=(W, H), gray=True)
         for b in cfg.get('bastidores', [])[:4]]
dv = cfg.get('depois_video')
n_drop = int((B(18) - B(14)) * FPS) + 2
drop = clipe(P(dv['arquivo']), dv.get('inicio', 0.5), n_drop, speed=0.5) if dv else None

POS = [(0, 0), (540, 0), (0, 960), (540, 960)]
def mosaic(cells):
    c = Image.new('RGB', (W, H), (0, 0, 0))
    for k, im in enumerate(cells):
        if im is not None: c.paste(im, POS[k])
    return c
def pop(im, idade):                                # entra com um pulinho (escala 1.08 -> 1)
    if idade >= 0.12: return im
    z = 1.08 - 0.08 * (idade / 0.12); w_, h_ = im.size; im2 = im.resize((int(w_ * z), int(h_ * z)))
    l, t = (im2.width - w_) // 2, (im2.height - h_) // 2; return im2.crop((l, t, l + w_, t + h_))

segs = []
def seg(a, b, fn): segs.append((a, b, fn))
# 1) grade 2x2 montando na batida: antes (cima esq.) -> depois (cima dir.) -> depois 2 (baixo esq.) -> boca do antes em pé (baixo dir.)
GRADE = [cA_FR, cD_FR, cD_2, cA_M]; ENT = [0, 2, 4, 6]
for k in range(4):
    a_, b_ = B(ENT[k]), B(ENT[k + 1]) if k < 3 else B(8)
    seg(a_, b_, lambda f, p, k=k, a_=a_: mosaic([pop(GRADE[i], (a_ - B(ENT[i])) + f / FPS) if i < k + 1 else None for i in range(4)]))
# 2) cartão: foto do depois pequena por cima da grade (picture-in-picture)
card_src = full(fotos_dep[-1] if fotos_dep else dF); CW_, CH_ = 500, 889
card = card_src.resize((CW_, CH_))
def cartao(f, p):
    c = mosaic(GRADE); t_ = f / FPS; z = min(1.0, 0.85 + 0.15 * min(1, t_ / 0.15))
    cw, ch = int(CW_ * z), int(CH_ * z); c.paste(card.resize((cw, ch)), ((W - cw) // 2, (H - ch) // 2)); return c
seg(B(8), B(10), cartao)
# 3) bastidores em P&B, tela cheia, corte rápido (meia batida cada)
if bastF:
    for k in range(4):
        a_ = B(10) + k * (B(12) - B(10)) / 4; b_ = B(10) + (k + 1) * (B(12) - B(10)) / 4
        seg(a_, b_, lambda f, p, k=k: bastF[k % len(bastF)][min(f, len(bastF[k % len(bastF)]) - 1)])
else:
    seg(B(10), B(12), lambda f, p: push(pb(full(aF)).transpose(Image.FLIP_LEFT_RIGHT), p, 0.04))
# 4) antes em tela cheia, P&B, zoom lento até o drop
fA = full(aF); fA_pb = pb(fA); seg(B(12), B(14), lambda f, p: push(fA_pb, p, 0.05))
# 5) DROP: depois em cor (vídeo em câmera lenta ou foto com zoom)
fD = full(dF)
seg(B(14), B(18), (lambda f, p: push(drop[min(f, len(drop) - 1)], p, 0.03)) if drop else (lambda f, p: push(fD, p, 0.06)))
# 6) alternância na mesma pose: antes P&B -> depois cor (corte seco na batida)
fA2 = full(a34) if a34 else fA.transpose(Image.FLIP_LEFT_RIGHT); fD2 = full(extras[0]) if extras else (full(fotos_dep[0]) if fotos_dep else fD)   # mesma pose do antes 2 (de frente)
ALT = [pb(fA), fD, pb(fA2), fD2]
for k in range(4): seg(B(18 + 2 * k), B(20 + 2 * k), lambda f, p, k=k: push(ALT[k], p, 0.04))
# 7) boca: antes P&B -> depois cor, em pé na tela cheia (boca inteira)
seg(B(26), B(27), lambda f, p: push(pb(fA_M), p, 0.03)); seg(B(27), B(28), lambda f, p: push(fD_M, p, 0.03))
# 8) pisca-pisca na grade e 9) grade final apagando
order = [0, 1, 3, 2, 1, 0, 2, 3]
def flick(f, p):
    k = min(int(p * len(order)), len(order) - 1); cs = [None] * 4; cs[order[k]] = GRADE[order[k]]; return mosaic(cs)
seg(B(28), B(30), flick)
seg(B(30), END, lambda f, p: Image.blend(mosaic(GRADE), Image.new('RGB', (W, H)), max(0, (p - 0.55) / 0.45)))

dur = END - T0
enc = encoder(OUT, cfg['musica'], T0, dur)
for i in range(int(round(dur * FPS))):
    t = T0 + i / FPS
    if t < segs[0][0]: im = Image.new('RGB', (W, H))
    else:
        a, b, fn = next((s for s in segs if s[0] <= t < s[1]), segs[-1])
        im = fn(int((t - a) * FPS), min(1, (t - a) / (b - a)))
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(dur, 2), 'bpm': round(m['bpm'], 1),
                  'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg')}, ensure_ascii=False))
