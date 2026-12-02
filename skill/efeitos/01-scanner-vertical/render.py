#!/usr/bin/env python3
"""Efeito 1 — Scanner Vertical: uma linha dourada atravessa o rosto do ANTES da esquerda para a direita mapeando, volta 'imprimindo' o DEPOIS; antes|depois; fotos do depois.
Uso:  python3 render.py material.json saida.mp4   (material: antes_frente, depois_frente, depois_extra opcional, musica — ver lib/efeito.py)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from efeito import *
B, T0 = batidas_do_efeito(14, 16); END = fim(29.1)
YT, YB = 90, 990                       # varredura da esquerda para a direita (x)
# landmarks (eye-aligned frame: eyes at y 800, distance 380)
LM = np.float32([[350, 800], [730, 800], [540, 760], [540, 1010], [470, 1040], [610, 1040], [378, 1172], [742, 1170],
                 [558, 1150], [558, 1238], [460, 1210], [656, 1208], [548, 1420], [300, 1100], [780, 1100], [540, 560]])
TRI = [(0, 2), (1, 2), (0, 3), (1, 3), (3, 4), (3, 5), (4, 6), (5, 7), (6, 8), (7, 8), (6, 10), (7, 11), (10, 9), (11, 9),
       (9, 12), (6, 13), (7, 14), (13, 12), (14, 12), (0, 13), (1, 14), (0, 15), (1, 15), (2, 15), (4, 8), (5, 8)]

def scanline_y(t):
    if t < B(2): return None, 0
    if t < B(8): return YT + (YB - YT) * eio(P(t, B(2), B(8))), +1        # down: mapping
    if t < B(14): return YB - (YB - YT) * eio(P(t, B(8), B(13) + 0.25)), -1  # up: printing the result
    return None, 0

def glow_line(f, y, strength=1.0):
    yy = np.arange(W, dtype=np.float32)[None, :, None]
    core = np.exp(-((yy - y) / 2.2) ** 2); halo = np.exp(-((yy - y) / 26) ** 2) * 0.35; band = np.exp(-((yy - y) / 90) ** 2) * 0.08
    g = (core + halo + band) * strength
    return f * (1 - np.clip(g, 0, 0.9)) + (GOLD * 0.6 + 255 * 0.4) * np.clip(g, 0, 0.9) + core * 40 * strength

GRID = np.zeros((H, W), np.float32)
for x in range(0, W, 45): GRID[:, x] = 1
for y in range(0, H, 45): GRID[y, :] = 1
GRID = cv2.GaussianBlur(GRID, (3, 3), 0) * 1.6

def texts_on(f, items):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (s, x, y, ft, col, a, anc) in items:
        if a > 0: d.text((x, y), s, font=ft, fill=tuple(int(c) for c in col) + (int(255 * a),), anchor=anc)
    arr = np.array(L).astype(np.float32); a = arr[..., 3:4] / 255; return f * (1 - a) + arr[..., :3] * a
def push(img, z, cy=980):
    M = np.float32([[z, 0, W / 2 - 540 * z], [0, z, H / 2 - cy * z]]); return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
def tint(f, k):
    g = f.mean(2, keepdims=True); return f * (1 - k) + (g * 0.9 + np.array([8, 16, 28], np.float32)) * k

_R = {'olhos': (540, 800), 'dist': 380, 'nota': 3, 'box': (350, 610, 380, 380)}
MA = np.asarray(boca(A_IMG, _R, 538, 958, 0.55), np.float32); MD = np.asarray(boca(D_IMG, _R, 538, 958, 0.55), np.float32)
MD2 = np.asarray(boca(D_IMG, _R, 538, 958, 0.75), np.float32)
_g = MA.mean(2, keepdims=True); MM = np.clip(_g * 0.55 + np.array([20, 38, 60], np.float32) + cv2.Canny(MA.astype(np.uint8), 40, 100)[..., None] * 0.6, 0, 255)
SA = cv2.warpAffine(A, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H), borderMode=cv2.BORDER_REFLECT)
SD = cv2.warpAffine(D, np.float32([[1, 0, -270], [0, 1, 0]]), (540, H), borderMode=cv2.BORDER_REFLECT)

def frame(t):
    texts = []
    if t < B(18):
        z = 1 + 0.04 * P(t, B(0), B(14))
        y, dirn = scanline_y(t)
        yy = np.arange(W, dtype=np.float32)[None, :, None]
        if t < B(8):
            f = A.copy()
            scanned = (yy < (y if y is not None else YT)).astype(np.float32) if t >= B(2) else np.zeros((1, W, 1), np.float32)
        elif t < B(14):
            rev = cv2.GaussianBlur((yy[0, :, 0] > y).astype(np.float32)[None, :], (9, 1), 0)[:, :, None]   # depois da linha -> depois
            f = A * (1 - rev) + D * rev
            scanned = np.ones((1, W, 1), np.float32)
        else:
            f = D.copy(); scanned = np.zeros((1, W, 1), np.float32)
        # clinical tint + grid on scanned area
        tk = 0.30 * P(t, B(0), B(1)) * (1 - P(t, B(13), B(14)))
        if t < B(14):
            if t >= B(8):
                rev2 = (yy > y).astype(np.float32); f = tint(f, tk) * (1 - rev2) + tint(f, tk * 0.35) * rev2
            else: f = tint(f, tk)
            ga = 0.16 * (1 - P(t, B(12), B(14)))
            gm = GRID[..., None] * scanned * ga
            f = f * (1 - gm) + GOLD * gm
            # malha 3D REAL do rosto: aparece onde a linha já passou (descida) e some na subida
            if MALHA is not None:
                lim = y if (t < B(8) and y is not None) else (-1 if t < B(8) else 1e9)
                f = malha_scan(f, lambda x, y_: x <= lim, 0.75 * (1 - P(t, B(10), B(13))))
            else:
                ov = f.copy(); ma = 0
                for (i, j) in TRI:
                    yi, yj = LM[i, 1], LM[j, 1]
                    if t < B(8) and (y is None or max(LM[i, 0], LM[j, 0]) > y): continue
                    cv2.line(ov, tuple(map(int, LM[i])), tuple(map(int, LM[j])), (235, 215, 170), 1, cv2.LINE_AA); ma = 1
                for k_, p in enumerate(LM):
                    if t < B(8) and (y is None or p[0] > y): continue
                    cv2.circle(ov, tuple(map(int, p)), 5, (255, 236, 190), -1, cv2.LINE_AA); ma = 1
                if ma:
                    mesh_a = 0.75 * (1 - P(t, B(10), B(13)))
                    f = f * (1 - mesh_a) + ov * mesh_a
            if y is not None: f = glow_line(f, y)
            # HUD
            hud = P(t, B(0), B(0) + 0.3)
            step = 'ANALISANDO O ROSTO' if t < B(2) else 'MAPEANDO' if t < B(8) else 'GERANDO O NOVO SORRISO'
            pr = P(t, B(2), B(8)) * 0.5 + P(t, B(8), B(13) + .25) * 0.5
            texts.append(('ESCANEAMENTO DO SORRISO', W / 2, 150, fh, WHITE, hud, 'ms'))
            texts.append((step, W / 2, 196, fm, GOLD, hud, 'ms'))
            texts.append((f'{int(pr * 100):3d}%', W / 2, 1600, fbig, WHITE, hud * P(t, B(2), B(2) + .2), 'ms'))
            texts.append(('animação ilustrativa', W / 2, 1830, fms, (210, 205, 195), hud * .8, 'ms'))
            if hud > 0:
                cv2.line(f, (240, 225), (840, 225), (90, 90, 95), 2, cv2.LINE_AA); cv2.line(f, (240, 225), (int(240 + 600 * pr), 225), tuple(int(c) for c in GOLD), 3, cv2.LINE_AA)
            # corner brackets (viewfinder)
            ba = hud * (1 - P(t, B(13), B(14)))
            if ba > 0:
                ov = f.copy()
                for (cx, cy, sx, sy) in ((120, 300, 1, 1), (960, 300, -1, 1), (120, 1680, 1, -1), (960, 1680, -1, -1)):
                    cv2.line(ov, (cx, cy), (cx + 60 * sx, cy), (240, 230, 210), 3, cv2.LINE_AA); cv2.line(ov, (cx, cy), (cx, cy + 60 * sy), (240, 230, 210), 3, cv2.LINE_AA)
                f = f * (1 - ba) + ov * ba
        else:
            texts.append(('DEPOIS', W / 2, 1700, fbig, WHITE, P(t, B(15), B(15) + .3) * (1 - P(t, B(17), B(18))), 'ms'))
        f = push(f, z if t < B(14) else 1 + 0.04 + 0.04 * P(t, B(14), B(18)))
        fl = P(t, B(14) - 0.05, B(14)) * (1 - P(t, B(14), B(14) + 0.4)); f = f * (1 - 0.7 * fl) + 255 * 0.7 * fl
    elif t < B(22):
        f = np.zeros((H, W, 3), np.float32) + 10
        for k, (cell, lab) in enumerate(((MA, 'ANTES'), (MD, 'DEPOIS'), (MM, 'MAPEAMENTO'), (MD2, 'RESULTADO'))):
            a = eio(P(t, B(18) + k * 0.5 * (B(19) - B(18)), B(18) + k * 0.5 * (B(19) - B(18)) + 0.25)); x0, y0 = (k % 2) * 542, (k // 2) * 962
            f[y0:y0 + 958, x0:x0 + 538] = f[y0:y0 + 958, x0:x0 + 538] * (1 - a) + cell * a
            texts.append((lab, x0 + 24, y0 + 44, fms, WHITE if k != 2 else tuple(int(c) for c in GOLD), a, 'ls'))
    else:
        k = 0 if t < B(26) else 1; a0, a1 = (B(22), B(26))[k], (B(26), END)[k]
        f = push(FIN[k], 1 + 0.05 * (t - a0) / (a1 - a0), 900)
        fl = P(t, B(22) - 0.05, B(22)) * (1 - P(t, B(22), B(22) + 0.3)); f = f * (1 - 0.4 * fl) + 255 * 0.4 * fl
    f = texts_on(f, texts)
    return np.clip(f, 0, 255).astype(np.uint8)


finalizar(frame, END)
