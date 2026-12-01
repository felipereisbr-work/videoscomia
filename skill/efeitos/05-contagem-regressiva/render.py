#!/usr/bin/env python3
"""Efeito 5 — Contagem Regressiva: 'presta atenção nesse sorriso', 3…2…1 na batida sobre o ANTES; no drop, o DEPOIS; antes|depois.
Uso:  python3 render.py material.json saida.mp4   (material: antes_frente, depois_frente, depois_extra opcional, musica — ver lib/efeito.py)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from efeito import *
B, T0 = batidas_do_efeito(14, 16); END = fim(29.1)
# pedaços do antes para o 3, 2, 1: boca de perto (inteira), rosto mais de perto, rosto
def _boca(img, mult):
    cw = 380 * 1.05 * mult; ch = cw * H / W; cx, cy = 540, 1180
    return np.asarray(img.transform((W, H), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC), np.float32)
PIECES = [_boca(A_IMG, 1.45), _boca(A_IMG, 2.2), A]
eout = lambda u: 1 - (1 - u) ** 3
FNUM = mfont(760, 700); fh = mfont(40, 600); fbig = mfont(96, 300); flab = mfont(26, 600)
def num_layer(s):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.text((W / 2, H / 2 + 20), s, font=FNUM, anchor='mm', fill=(255, 255, 255, 235), stroke_width=6, stroke_fill=(255, 255, 255, 255))
    glow = L.filter(ImageFilter.GaussianBlur(28))
    out = Image.alpha_composite(Image.new('RGBA', (W, H), (0, 0, 0, 0)), glow); out = Image.alpha_composite(out, L)
    return np.array(out).astype(np.float32)
NUMS = {s: num_layer(s) for s in ('3', '2', '1')}
def scale_layer(L, z):
    M = np.float32([[z, 0, W / 2 - W / 2 * z], [0, z, H / 2 - H / 2 * z]]); return cv2.warpAffine(L, M, (W, H))
def push(img, z, cy=960):
    M = np.float32([[z, 0, W / 2 - 540 * z], [0, z, H / 2 - cy * z]]); return cv2.warpAffine(img, M, (W, H), borderMode=cv2.BORDER_REFLECT)
def dim(img, k=0.55, desat=0.6):
    g = img.mean(2, keepdims=True); return (img * (1 - desat) + g * desat) * k
def texts_on(f, items):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (s, x, y, ft, col, a, anc) in items:
        if a > 0: d.text((x, y), s, font=ft, fill=tuple(int(c) for c in col) + (int(255 * a),), anchor=anc)
    arr = np.array(L).astype(np.float32); al = arr[..., 3:4] / 255; return f * (1 - al) + arr[..., :3] * al
SA = cv2.warpAffine(A, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H), borderMode=cv2.BORDER_REFLECT)
SD = cv2.warpAffine(D, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H), borderMode=cv2.BORDER_REFLECT)
STEPS = [('3', 2, 5), ('2', 5, 8), ('1', 8, 11)]

def frame(t):
    items = []
    if t < B(2):
        f = np.zeros((H, W, 3), np.float32) + 8
        items.append(('PRESTA ATENÇÃO', W / 2, 900, fh, (255, 255, 255), P(t, B(0), B(0) + .3), 'ms'))
        items.append(('NESSE SORRISO', W / 2, 960, fh, (226, 190, 120), P(t, B(1) - .2, B(1)), 'ms'))
    elif t < B(11):
        for k, (s, a, b) in enumerate(STEPS):
            if B(a) <= t < B(b):
                u = P(t, B(a), B(b))
                f = dim(push(PIECES[k], 1.0 + 0.06 * u, 960 if k != 2 else 1050), 0.5 + 0.08 * np.sin(u * np.pi))
                n = NUMS[s]; ap = eout(P(t, B(a), B(a) + 0.18)); z = 1.35 - 0.35 * ap - 0.05 * u
                lay = scale_layer(n, z); al = lay[..., 3:4] / 255 * ap * (1 - P(t, B(b) - 0.15, B(b)))
                f = f * (1 - al) + lay[..., :3] * al
                # beat thump between counts
                for bb in (a + 1, a + 2):
                    th = P(t, B(bb), B(bb) + .02) * (1 - P(t, B(bb) + .02, B(bb) + .2)); f = f * (1 + 0.18 * th)
                fl = P(t, B(a) - .03, B(a)) * (1 - P(t, B(a), B(a) + .18)); f = f * (1 - .6 * fl) + 255 * .6 * fl
    elif t < B(14):
        # tension: before mouth, quick zooms on each beat, getting brighter
        u = P(t, B(11), B(14)); k = int((t - B(11)) / (B(12) - B(11)))
        z = 1.0 + 0.12 * k + 0.08 * eout(P(t, B(11) + k * (B(12) - B(11)), B(11) + (k + 1) * (B(12) - B(11))))
        f = dim(push(PIECES[0], z, 960), 0.55 + 0.35 * u, 0.6 * (1 - u))
        items.append(('…', W / 2, 1500, fbig, (255, 255, 255), 1, 'ms'))
    elif t < B(18):
        f = push(D, 1.0 + 0.05 * P(t, B(14), B(18)), 1000)
        items.append(('DEPOIS', W / 2, 1700, fbig, (255, 255, 255), P(t, B(15), B(15) + .3) * (1 - P(t, B(17), B(18))), 'ms'))
    elif t < B(22):
        a = eio(P(t, B(18), B(18) + .3)); f = np.zeros((H, W, 3), np.float32) + 10
        f[:, :540] = SA * a + f[:, :540] * (1 - a); f[:, 540:] = SD * a + f[:, 540:] * (1 - a); f[:, 538:542] = np.array([226, 190, 120], np.float32) * a
        items += [('ANTES', 270, 1760, flab, (255, 255, 255), a, 'ms'), ('DEPOIS', 810, 1760, flab, (255, 255, 255), a, 'ms')]
    else:
        f = push(FIN[0], 1 + 0.05 * P(t, B(22), END), 900)
    fl = P(t, B(14) - 0.05, B(14)) * (1 - P(t, B(14), B(14) + 0.45)); f = f * (1 - 0.85 * fl) + 255 * 0.85 * fl
    f = texts_on(f, items)
    return np.clip(f, 0, 255).astype(np.uint8)


finalizar(frame, END)
