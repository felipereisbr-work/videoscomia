#!/usr/bin/env python3
"""Modelo 6 — Reels Planejamento ("Do projeto à realidade").
Reels na Batida + animação de planejamento digital do sorriso sobre a foto do ANTES:
guias faciais → mapeamento dente a dente (um por batida) → desenho do novo sorriso em dourado →
DROP: depois → antes / planejamento / depois empilhados → poses do depois.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "antes_frente":  "foto OFICIAL do antes, de frente, sorrindo",     (obrigatório)
  "depois_frente": "foto OFICIAL do depois, de frente, sorrindo",    (obrigatório)
  "depois_extra":  ["outras fotos oficiais do depois"],              (opcional, vão no final)
  "depois_video":  {"arquivo": "...", "inicio": s},                  (opcional, vai no final em câmera lenta)
  "musica": "..." }
O contorno dos dentes é ILUSTRATIVO (detectado automaticamente) — o rodapé diz "animação ilustrativa do planejamento".
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
GOLD = (226, 190, 120); WHITE = (255, 255, 255); avisos = []

def alinhada(key):
    im = foto(Pth(cfg[key])); r = rosto(im)
    if horizontal(im): sys.exit(f'a foto {key} está na horizontal — peça a mesma foto na VERTICAL')
    if r is None or r['nota'] < 3: sys.exit(f'não achei o rosto de frente (com os olhos) na foto {key}')
    return np.asarray(enquadra(im, r, W, H, 800, 380, cobrir=False), np.float32)
A, D = alinhada('antes_frente'), alinhada('depois_frente')

# ---------------- dentes do antes (detecção automática na região da boca; olhos em y=800, distância 380)
def dentes(img):
    x0, x1, y0, y1 = 240, 840, 1048, 1368
    roi = np.clip(img[y0:y1, x0:x1], 0, 255).astype(np.uint8)
    lab = cv2.cvtColor(roi, cv2.COLOR_RGB2LAB).astype(np.float32); hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV).astype(np.float32)
    sc = lab[..., 0] / 255 - np.abs(lab[..., 1] - 128) / 40 - np.maximum(lab[..., 2] - 128, 0) / 60 - hsv[..., 1] / 255 * 0.6
    m = (sc > np.percentile(sc, 85)).astype(np.uint8) * 255
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, np.ones((9, 9), np.uint8))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    best = max(range(1, n), key=lambda i: st[i][4] - 3 * abs(st[i][0] + st[i][2] / 2 - 300), default=None) if n > 1 else None
    if best is None or st[best][4] < 1500: return None
    ys, xs = np.nonzero(lb == best); bx0, bx1 = xs.min(), xs.max()
    cols = np.arange(bx0, bx1 + 1); top = np.array([ys[xs == c].min() if (xs == c).any() else np.nan for c in cols])
    ok = ~np.isnan(top); c2 = np.polyfit(cols[ok], top[ok], 2)
    return dict(x0=bx0 + x0, x1=bx1 + x0, cx=(bx0 + bx1) / 2 + x0, top=lambda x: np.polyval(c2, x - x0) + y0,
                bot=int(np.percentile(ys, 60)) + y0)
T = dentes(A)
if T is None:
    avisos.append('não consegui achar os dentes na foto do antes — usei o desenho padrão')
    T = dict(x0=380, x1=700, cx=540, top=lambda x: 1185 + 0.0004 * (x - 540) ** 2, bot=1250)
span = (T['x1'] - T['x0']) * 0.96; wc = span / (2 * (1 + .62 + .38 + .25))
PROP = [.25, .38, .62, 1.0, 1.0, .62, .38, .25]; FDI = ['14', '13', '12', '11', '21', '22', '23', '24']
CANINE = [False, True, False, False, False, False, True, False]; HREL = [.72, .86, .82, 1.0, 1.0, .82, .86, .72]
xs = [T['cx'] - span / 2]
for p_ in PROP: xs.append(xs[-1] + p_ * wc)

def tooth(x0, x1, yt, yb, canine):
    w = x1 - x0; neck = 0.12 * w; r = 0.22 * w; h = yb - yt; pts = []
    for k in range(13):
        u = k / 12; pts.append((x0 + neck + (w - 2 * neck) * u, yt + h * 0.12 * (1 - np.sin(np.pi * u)) - h * 0.02))
    for k in range(1, 9):
        u = k / 8; pts.append((x1 - neck * (1 - u) ** 1.5, yt + h * (0.08 + 0.80 * u)))
    for k in range(17):
        u = k / 16; x = x1 - w * u
        if canine: y = yb - h * 0.10 * abs(1 - 2 * u) ** 1.2
        else: e = min(u, 1 - u); y = yb - (r * 0.9) * max(0, 1 - e * w / r) ** 2
        pts.append((x, y))
    for k in range(1, 9):
        u = k / 8; pts.append((x0 + neck * u ** 1.5, yb - h * (0.12 + 0.80 * u)))
    return np.array(pts, np.float32)
hc = min(wc * 1.2, max(30, T['bot'] - T['top'](T['cx']) + 8))
SHA, DES = [], []
for i in range(8):
    a, b = xs[i], xs[i + 1]; xm = (a + b) / 2; yt = T['top'](xm)
    SHA.append(tooth(a, b, yt, yt + hc * HREL[i] * (0.93 + 0.1 * ((i * 7) % 3) / 2), CANINE[i]))     # antes: irregular
    ytd = T['top'](T['cx']) + 0.0006 * (xm - T['cx']) ** 2                                                  # desenho: simétrico
    DES.append(tooth(a, b, ytd, ytd + hc * HREL[i] * 1.05, CANINE[i]))
def smile_arc(sh):
    xs_ = [s[:, 0].mean() for s in sh]; ys_ = [s[:, 1].max() for s in sh]
    c = np.polyfit(xs_, ys_, 2); xx = np.linspace(xs_[0] - 25, xs_[-1] + 25, 60); return np.stack([xx, np.polyval(c, xx)], 1).astype(np.float32)
ARC = smile_arc(DES); MC = (T['cx'], T['top'](T['cx']) + hc * 0.5)
COM = (T['x0'] - 0.3 * wc, T['x1'] + 0.3 * wc)            # comissuras (aprox.)

# ---------------- desenho
def cam(t):
    zi = eio(P(t, B(5), B(6))); zo = eio(P(t, B(13), B(14))); k = zi * (1 - zo); z = 1 + 1.25 * k
    return z, 540 + (MC[0] - 540) * k, 960 + (MC[1] - 960) * k
def tf(pts, z, cx, cy):
    p = np.asarray(pts, np.float32).copy(); p[..., 0] = (p[..., 0] - cx) * z + W / 2; p[..., 1] = (p[..., 1] - cy) * z + H / 2; return p
def warp(img, z, cx, cy):
    return cv2.warpAffine(img, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def partial(poly, u):
    if u <= 0: return None
    seg = np.linalg.norm(np.diff(poly, axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)]); L = cum[-1] * u
    k = min(np.searchsorted(cum, L), len(poly) - 1); pts = poly[:k].tolist()
    if 0 < k < len(poly): r = (L - cum[k - 1]) / max(seg[k - 1], 1e-6); pts.append((poly[k - 1] + (poly[k] - poly[k - 1]) * r).tolist())
    return np.array(pts, np.float32)
def line(f, pts, col, th, alpha=1.0, closed=False):
    if pts is None or len(pts) < 2 or alpha <= 0: return f
    ov = f.copy(); cv2.polylines(ov, [np.round(pts * 4).astype(np.int32)], closed, col, th, cv2.LINE_AA, shift=2); return f * (1 - alpha) + ov * alpha
fh, fm, fms, flab = fonte('Montserrat', 30, 600), fonte('JetBrainsMono', 24, 500), fonte('JetBrainsMono', 20, 500), fonte('Montserrat', 26, 600)

# triptych empilhado: antes / planejamento / depois (rosto dos olhos ao queixo, boca inteira)
def faixa(img, plan=False):
    box = (540 - 640, 1090 - 379, 540 + 640, 1090 + 379)
    p = np.asarray(Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).transform((W, 636), Image.EXTENT, box, Image.BICUBIC), np.float32)
    if plan:
        g = p.mean(2, keepdims=True); p = p * 0.55 + (g * 0.9 + np.array([10, 18, 30], np.float32)) * 0.45
        s = W / 1280
        for d_ in DES:
            q = d_.copy(); q[:, 0] = (q[:, 0] - box[0]) * s; q[:, 1] = (q[:, 1] - box[1]) * s
            ov = p.copy(); cv2.fillPoly(ov, [np.round(q * 4).astype(np.int32)], (255, 250, 240), cv2.LINE_AA, shift=2); p = p * 0.7 + ov * 0.3
            cv2.polylines(p, [np.round(q * 4).astype(np.int32)], True, GOLD, 2, cv2.LINE_AA, shift=2)
    return p
FA, FP, FD = faixa(A), faixa(A, True), faixa(D)

# final: poses do depois
fin = []
for p_ in cfg.get('depois_extra', []):
    im = foto(Pth(p_)); r = rosto(im)
    if horizontal(im): fin.append(np.asarray(em_pe(im, W, H), np.float32)); avisos.append(f'{p_}: foto horizontal girada')
    elif r: fin.append(np.asarray(enquadra(im, r, W, H, 760, 300), np.float32))
if not fin: fin = [D]

B, T0, m = grade(cfg['musica'], 14, 8 + 2 * max(2, len(fin)) + 2, max_bpm=130)
dv = cfg.get('depois_video'); NF = max(2, len(fin)); END = B(22 + 2 * NF) + 0.8
DVF = Leitor(Pth(dv['arquivo']), dv.get('inicio', 0.5), speed=0.5) if dv else None

def frame(t):
    it = []
    if t < B(14):
        z, cx, cy = cam(t); f = warp(A, z, cx, cy)
        pl = P(t, B(0), B(1)); g = f.mean(2, keepdims=True); f = f * (1 - 0.38 * pl) + (g * 0.9 + np.array([10, 18, 30], np.float32)) * 0.38 * pl
        ga = 1 - P(t, B(12), B(13))
        f = line(f, partial(tf(np.float32([[150, 800], [930, 800]]), z, cx, cy), eio(P(t, B(1), B(1) + 0.35))), WHITE, 2, 0.85 * ga)
        f = line(f, partial(tf(np.float32([[MC[0], 520], [MC[0], 1500]]), z, cx, cy), eio(P(t, B(2), B(2) + 0.35))), GOLD, 2, 0.9 * ga)
        for xx in COM:
            f = line(f, partial(tf(np.float32([[xx, MC[1] - 90], [xx, MC[1] + 90]]), z, cx, cy), eio(P(t, B(3), B(3) + 0.3))), WHITE, 2, 0.6 * ga)
        f = line(f, partial(tf(ARC, z, cx, cy), eio(P(t, B(4), B(4) + 0.4))), GOLD, 3, 0.9 * ga)
        la = 1 - P(t, B(5), B(5) + 0.25)
        p = tf(np.float32([[930, 790]]), z, cx, cy)[0]; it.append(('LINHA BIPUPILAR', p[0], p[1] - 10, fms, WHITE, P(t, B(1), B(1) + .2) * la, 'rs'))
        p = tf(np.float32([[MC[0] + 8, 540]]), z, cx, cy)[0]; it.append(('LINHA MÉDIA', p[0], p[1], fms, GOLD, P(t, B(2), B(2) + .2) * la, 'ls'))
        p = tf(np.float32([[COM[1], MC[1] + 120]]), z, cx, cy)[0]; it.append(('ARCO DO SORRISO', p[0], p[1], fms, GOLD, P(t, B(4), B(4) + .2) * la, 'rs'))
        mo = eio(P(t, B(12), B(13) + 0.2))
        for k, idx in enumerate([3, 4, 2, 5, 1, 6, 0, 7]):                     # um dente por batida
            st = B(6) + k * (B(7) - B(6)) * 0.75; u = eio(P(t, st, st + 0.32))
            if u <= 0: continue
            shp = SHA[idx] * (1 - mo) + DES[idx] * mo; col = tuple(int(WHITE[c] + (GOLD[c] - WHITE[c]) * mo) for c in range(3)); q = tf(shp, z, cx, cy)
            if mo > 0:
                ov = f.copy(); cv2.fillPoly(ov, [np.round(q * 4).astype(np.int32)], (255, 250, 240), cv2.LINE_AA, shift=2); f = f * (1 - 0.32 * mo) + ov * 0.32 * mo
            f = line(f, partial(q, u), col, 3, 0.95)
            it.append((FDI[idx], q[:, 0].mean(), q[:, 1].min() - 14, fms, col, P(t, st + .15, st + .3) * (1 - mo), 'ms'))
        hud = P(t, B(0), B(0) + 0.3)
        step = 'GUIAS FACIAIS' if t < B(6) else 'MAPEAMENTO DOS DENTES' if t < B(12) else 'DESENHO DO NOVO SORRISO'
        it += [('PLANEJAMENTO DIGITAL DO SORRISO', W / 2, 150, fh, WHITE, hud, 'ms'), (step, W / 2, 196, fm, GOLD, hud, 'ms'),
               ('animação ilustrativa do planejamento', W / 2, 1830, fms, (210, 205, 195), hud * .8, 'ms')]
        pr = clip01((t - B(0)) / (B(14) - B(0))); cv2.line(f, (240, 225), (840, 225), (90, 90, 95), 2, cv2.LINE_AA)
        cv2.line(f, (240, 225), (int(240 + 600 * pr), 225), GOLD, 3, cv2.LINE_AA)
    elif t < B(18):
        k = (t - B(14)) / (B(18) - B(14)); f = warp(D, 1 + 0.05 * k, 540, 1000)
    elif t < B(22):
        f = np.zeros((H, W, 3), np.float32) + 10
        for k, (pnl, lab) in enumerate(((FA, 'ANTES'), (FP, 'PLANEJAMENTO'), (FD, 'DEPOIS'))):
            a = eio(P(t, B(18 + k), B(18 + k) + 0.18)); y0 = k * 642
            if a > 0: f[y0:y0 + 636] = f[y0:y0 + 636] * (1 - a) + pnl * a
            it.append((lab, 30, y0 + 40, flab, GOLD if k == 1 else WHITE, a, 'ls'))
        for yy in (637, 1279): f[yy:yy + 4] = np.array(GOLD, np.float32) * eio(P(t, B(18), B(18) + .3))
    else:
        if DVF: f = np.asarray(DVF.next(), np.float32)
        else:
            k = min(int((t - B(22)) / (B(24) - B(22))), len(fin) * 9) % len(fin); a = B(22 + 2 * k)
            f = warp(fin[k], 1 + 0.04 * clip01((t - a) / (B(24) - B(22))), 540, 960)
        fl = P(t, B(22) - 0.05, B(22)) * (1 - P(t, B(22), B(22) + 0.3)); f = f * (1 - 0.5 * fl) + 255 * 0.5 * fl
    fl = P(t, B(14) - 0.05, B(14)) * (1 - P(t, B(14), B(14) + 0.35)); f = f * (1 - 0.7 * fl) + 255 * 0.7 * fl
    f = textos(f, it)
    return f * clip01((END - t) / 0.5) * clip01((t - T0 + 0.01) / 0.15)

fol = gerar(frame, T0, END, cfg['musica'], OUT, 0.7)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'folha': fol}, ensure_ascii=False))
