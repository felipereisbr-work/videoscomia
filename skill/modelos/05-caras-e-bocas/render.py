#!/usr/bin/env python3
"""Modelo 5 — Caras e Bocas.
Vídeos curtos de expressões e sorriso do paciente, ritmo elegante, clima de beleza e luxo, cortes na batida.
Abre com o DEPOIS bem impactante, entra um pouco do ANTES em P&B (com 'travadinha'), volta pro depois em cor
com um flash quente e termina com antes | depois lado a lado.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "depois_videos": [{"arquivo": "d1.mov", "inicio": 1.0}, ...],    (obrigatório: 2 a 7 vídeos curtos do depois — sorriso, risada, close da boca)
  "antes":  [{"arquivo": "a1.mov", "inicio": 0.5}, "antes_foto.jpg"],   (obrigatório: 1 ou 2 vídeos ou fotos do antes)
  "final_antes": "foto do antes de frente", "final_depois": "foto do depois de frente",   (opcional: lado a lado final)
  "musica": "..." }
Foco sempre no sorriso (nada de close só de olho).
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
norm = lambda x: x if isinstance(x, dict) else {'arquivo': x}
DV = [norm(x) for x in cfg.get('depois_videos', [])]; AV = [norm(x) for x in cfg.get('antes', [])]
if len(DV) < 1 or len(AV) < 1: sys.exit('precisa de pelo menos 1 vídeo do depois e 1 vídeo/foto do antes')
avisos = []
# medidor de sorriso: vídeo sem "inicio" (ou "inicio": "auto") começa sozinho no sorriso mais aberto
for it in DV:
    if it.get('inicio') in (None, 'auto'):
        try:
            import rosto as RO; it['_picos'] = RO.inicio_auto(Pth(it['arquivo']))
        except Exception: it['_picos'] = []
        if it['_picos']: avisos.append(f"{it['arquivo']}: começo automático no sorriso mais aberto ({it['_picos'][0]:.1f}s)")
        else: it['inicio'] = 0.3

# ---------------- linha do tempo em batidas (4 = um compasso)
PLANO = [('d', 4, .04), ('d', 4, 0), ('d', 4, .05), ('a', 2, 0), ('a', 2, 0), ('d', 4, .05), ('d', 2, 0), ('d', 2, 0), ('d', 4, .04), ('split', 5, 0)]
_bpm = batidas(cfg['musica'])['bpm']; _bpm = _bpm / 2 if _bpm > 120 else _bpm
if 60 / _bpm > 0.75:                                    # batida lenta: takes de 2 e 1 batida (cada take ~1 s ou mais)
    PLANO = [(k, max(1, (n + 1) // 2), a) for k, n, a in PLANO]
B, T0, m = grade(cfg['musica'], 0, sum(p[1] for p in PLANO) + 2, max_bpm=120)
segs = []; i = 0; di = 0; ai = 0
for kind, nb, push_amt in PLANO:
    a, b = B(i), B(i + nb); n = int((b - a) * FPS) + 2
    if kind == 'd':
        it = DV[di % len(DV)]; rep = di // len(DV)                # vídeos repetidos começam mais à frente
        ss = it['_picos'][rep % len(it['_picos'])] if it.get('_picos') else it.get('inicio', 0.3) + rep * 1.6
        segs.append((a, b, 'd', dict(path=Pth(it['arquivo']), ss=ss), push_amt)); di += 1
    elif kind == 'a':
        it = AV[ai % len(AV)]; ai += 1; p = Pth(it['arquivo'])
        if eh_video(p): fr = dict(path=p, ss=it.get('inicio', 0.3))
        else:
            im = foto(p); r = rosto(im)
            if horizontal(im): fr = [pb(em_pe(im, W, H))]; avisos.append(f'{it["arquivo"]}: foto horizontal girada')
            elif r: fr = [pb(enquadra(im, r, W, H, 800, 300))]
            else: fr = [pb(ImageOps.fit(im, (W, H)))]
        segs.append((a, b, 'a', fr, 0))
    else:
        segs.append((a, b, 'split', None, 0))
    i += nb
END = B(i) + 0.6

# ---------------- lado a lado final
def lado(path, fallback_frames):
    if path:
        im = foto(Pth(path)); r = rosto(im)
        if r and not horizontal(im): return enquadra(im, r, 540, H, 900, 300)
    if isinstance(fallback_frames, dict): f = clipe(fallback_frames['path'], fallback_frames['ss'] + 0.5, 1)[0]
    else: f = fallback_frames[0]
    return f.crop((270, 0, 810, H))
fa = lado(cfg.get('final_antes'), next(s[3] for s in segs if s[2] == 'a'))
fd = lado(cfg.get('final_depois'), next(s[3] for s in segs if s[2] == 'd'))
fa = pb(fa)

def warm(im):
    a = np.asarray(im, np.float32) / 255; a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1); a[..., 0] *= 1.03; a[..., 2] *= 0.97
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
GOLD = (226, 190, 120)
flab = fonte('Montserrat', 26, 600)

_rd = {}; _hold = {}
def quadro(k, spec):                     # lê o vídeo do segmento k quadro a quadro (pouca memória)
    if k not in _rd: _rd[k] = Leitor(spec['path'], spec['ss'])
    return Image.fromarray(_rd[k].next())
def frame(t):
    for k, (a, b, kind, fr, amt) in enumerate(segs):
        if a <= t < b or k == len(segs) - 1: break
    f = int((t - a) * FPS); p = clip01((t - a) / (b - a))
    if kind == 'd':
        im = quadro(k, fr); im = push(im, p, amt) if amt else im; im = warm(im)
    elif kind == 'a':
        if isinstance(fr, dict):
            q = pb(quadro(k, fr))
            if f % 6 == 0 or k not in _hold: _hold[k] = q        # 'travadinha': segura cada quadro ~0,2 s
            im = _hold[k]
        else: im = fr[0]
    else:
        al = eio(P(t, a, a + 0.35)); im = Image.new('RGB', (W, H), (11, 11, 11))
        im.paste(push(fa, p, 0.03), (0, 0)); im.paste(warm(push(fd, p, 0.03)), (540, 0))
        im.paste(Image.new('RGB', (4, H), GOLD), (538, 0))
        im = textos(im, [('ANTES', 270, 1780, flab, (255, 255, 255), al, 'ms'), ('DEPOIS', 810, 1780, flab, (255, 255, 255), al, 'ms')])
    # flash quente na volta para a cor e na entrada do lado a lado
    a_back = next(s[0] for s in segs if s[2] == 'd' and s[0] > segs[3][0]); a_split = segs[-1][0]
    for tf, k in ((a_back, 1.0), (a_split, 0.6)):
        d = t - tf
        if -0.07 <= d < 0.35: im = Image.blend(im, Image.new('RGB', (W, H), (255, 236, 205)), max(0, min(1, k * (1 - abs(d + 0.07) / 0.42))))
    if t > END - 0.45: im = Image.blend(im, Image.new('RGB', (W, H)), min(1, (t - (END - 0.45)) / 0.45))
    if t < T0 + 0.15: im = Image.blend(Image.new('RGB', (W, H)), im, clip01((t - T0) / 0.15))
    return im

fol = gerar(frame, T0, END, cfg['musica'], OUT, 0.8)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'folha': fol}, ensure_ascii=False))
