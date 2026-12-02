#!/usr/bin/env python3
"""Efeito 4 — Zoom na Boca: uma lupa redonda passa pelos dentes do ANTES na batida, aumentando cada detalhe;
no drop a boca do DEPOIS aparece inteira; antes | depois lado a lado; fotos do depois.
Uso:  python3 render.py material.json saida.mp4   (material: antes_frente, depois_frente, depois_extra opcional, musica)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from efeito import *
import dentes as DT
B, T0 = batidas_do_efeito(14, 16); END = fim(29.1)

_R = {'olhos': (540, 800), 'dist': 380, 'nota': 3, 'box': (350, 610, 380, 380)}
LR = 0.8
BA = np.asarray(boca(A_IMG, _R, W, H, LR), np.float32)           # boca do antes, inteira e com margem, tela cheia
BD = np.asarray(boca(D_IMG, _R, W, H, LR), np.float32)
# pontos por onde a lupa passa: os dentes de verdade (mapeamento da foto), senão a linha do sorriso
MP = DT.reais(A)                                # contorno real de cada dente (IA)
if not MP.get('ok'): MP = DT.mapear(A)
cw = 2.4 * 380 * LR; s = W / cw; ox, oy = 540 - cw / 2, (800 + 1.1 * 380) - cw * H / W / 2
def tela(x, y): return ((x - ox) * s, (y - oy) * s)
if MP.get('ok'):
    alvos = [tela((t[1] + t[2]) / 2, (t[3] + t[4]) / 2) for t in sorted(MP['dentes'], key=lambda t: t[1])]
else:
    alvos = [tela(540 + dx, 1190) for dx in (-170, -90, 0, 90, 170)]
R_LUPA, ZOOM = 190, 1.9
ring = Image.new('RGBA', (2 * R_LUPA + 40, 2 * R_LUPA + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(ring)
d.ellipse((20, 20, 20 + 2 * R_LUPA, 20 + 2 * R_LUPA), outline=(20, 18, 16, 255), width=12)
d.ellipse((26, 26, 14 + 2 * R_LUPA, 14 + 2 * R_LUPA), outline=(226, 190, 120, 255), width=3)
RING = np.asarray(ring, np.float32)
yy, xx = np.mgrid[-R_LUPA - 20:R_LUPA + 20, -R_LUPA - 20:R_LUPA + 20]
DISK = (np.hypot(xx, yy) <= R_LUPA).astype(np.float32)[..., None]

def lupa(f, src, cx, cy):
    M = np.float32([[ZOOM, 0, (R_LUPA + 20) - cx * ZOOM], [0, ZOOM, (R_LUPA + 20) - cy * ZOOM]])
    mag = cv2.warpAffine(src, M, (2 * R_LUPA + 40, 2 * R_LUPA + 40), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    x0, y0 = int(cx - R_LUPA - 20), int(cy - R_LUPA - 20); h, w = mag.shape[:2]
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya: return f
    sub = (slice(ya - y0, yb - y0), slice(xa - x0, xb - x0))
    reg = f[ya:yb, xa:xb]; dk = DISK[sub]
    reg = reg * (1 - dk) + mag[sub] * dk
    sh = cv2.GaussianBlur(DISK[..., 0], (0, 0), 14)[sub][..., None] * 0.0
    al = RING[sub][..., 3:4] / 255; reg = reg * (1 - al) + RING[sub][..., :3] * al
    f[ya:yb, xa:xb] = reg; return f

SA = cv2.warpAffine(BA, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H)); SD = cv2.warpAffine(BD, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H))
def frame(t):
    it = []
    if t < B(14):
        z = 1 + 0.05 * P(t, B(0), B(14)); f = cv2.warpAffine(BA, np.float32([[z, 0, 540 - 540 * z], [0, z, 960 - 960 * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if t >= B(2):
            n = len(alvos); u = P(t, B(2), B(12)); k = min(int(u * n), n - 1); fr = u * n - k
            a, b = alvos[k], alvos[min(k + 1, n - 1)]; m = eio(clip01(fr * 1.4))
            cx, cy = a[0] + (b[0] - a[0]) * m, a[1] + (b[1] - a[1]) * m
            cx, cy = 540 + (cx - 540) * z, 960 + (cy - 960) * z
            ap = eio(P(t, B(2), B(2) + 0.3)) * (1 - P(t, B(12), B(13)))
            if ap > 0: f = f * (1 - ap) + lupa(f.copy(), f, cx, cy) * ap
        hud = P(t, B(0), B(0) + 0.3) * (1 - P(t, B(13), B(14)))
        it += [('OLHA ESSE SORRISO DE PERTO', W / 2, 160, fh, WHITE, hud, 'ms')]
    elif t < B(18):
        f = cv2.warpAffine(BD, np.float32([[1.04, 0, 540 - 540 * 1.04], [0, 1.04, 960 - 960 * 1.04]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        it.append(('DEPOIS', W / 2, 1700, fbig, WHITE, P(t, B(15), B(15) + .3) * (1 - P(t, B(17), B(18))), 'ms'))
    elif t < B(22):
        a = eio(P(t, B(18), B(18) + 0.3)); f = np.zeros((H, W, 3), np.float32) + 10
        f[:, :540] = SA * a + f[:, :540] * (1 - a); f[:, 540:] = SD * a + f[:, 540:] * (1 - a); f[:, 538:542] = GOLD * a
        it += [('ANTES', 270, 1760, flab, WHITE, a, 'ms'), ('DEPOIS', 810, 1760, flab, WHITE, a, 'ms')]
    else:
        k = 0 if t < B(26) else 1; a0, a1 = (B(22), B(26))[k], (B(26), END)[k]
        z = 1 + 0.05 * (t - a0) / (a1 - a0); f = cv2.warpAffine(FIN[k], np.float32([[z, 0, 540 - 540 * z], [0, z, 900 - 900 * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        fl = P(t, B(22) - 0.05, B(22)) * (1 - P(t, B(22), B(22) + 0.3)); f = f * (1 - 0.4 * fl) + 255 * 0.4 * fl
    fl = P(t, B(14) - 0.05, B(14)) * (1 - P(t, B(14), B(14) + 0.4)); f = f * (1 - 0.7 * fl) + 255 * 0.7 * fl
    return texts_on(f, it)

finalizar(frame, END)
