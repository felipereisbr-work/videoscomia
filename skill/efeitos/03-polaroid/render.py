#!/usr/bin/env python3
"""Efeito 3 — Polaroid: uma impressora 'imprime' a foto do ANTES e depois a do DEPOIS, que revelam na batida; zoom no depois.
Uso:  python3 render.py material.json saida.mp4   (material: antes_frente, depois_frente, depois_extra opcional, musica — ver lib/efeito.py)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from efeito import *
B, T0 = batidas_do_efeito(14, 10); END = fim(25.05)
def square(im): return im.crop((540 - 400, 1000 - 430, 540 + 400, 1000 + 370)).resize((560, 560), Image.LANCZOS)
SQ = {'a': np.array(square(A_IMG)).astype(np.float32), 'd': np.array(square(D_IMG)).astype(np.float32)}
eob = lambda u: 1 + 2.70158 * (u - 1) ** 3 + 1.70158 * (u - 1) ** 2
FH = fonte('LaBelleAurore', 70); FT = mfont(30, 600)

# ---------- background (warm studio) & printer (generic, no brand)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
BG = np.stack([28 + 22 * np.exp(-((xx - 540) ** 2 + (yy - 900) ** 2) / 900 ** 2)] * 3, -1) * np.array([1.0, 0.93, 0.85], np.float32)
PW_, PX0, PY0, PY1 = 760, 160, 230, 560      # printer body
SLOT_Y = PY1 - 30
def printer_layer(blink):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((PX0 + 8, PY0 + 18, PX0 + PW_ + 8, PY1 + 18), 46, fill=(0, 0, 0, 90))                    # shadow
    d.rounded_rectangle((PX0, PY0, PX0 + PW_, PY1), 46, fill=(236, 230, 220, 255))
    d.rounded_rectangle((PX0 + 6, PY0 + 6, PX0 + PW_ - 6, PY0 + 120), 40, fill=(246, 242, 234, 255))               # top highlight
    d.rounded_rectangle((PX0 + 70, SLOT_Y - 8, PX0 + PW_ - 70, SLOT_Y + 8), 6, fill=(40, 36, 34, 255))             # paper slot
    d.ellipse((PX0 + PW_ - 120, PY0 + 60, PX0 + PW_ - 90, PY0 + 90), fill=(90, 200, 120, 255) if blink else (90, 110, 95, 255))
    d.rounded_rectangle((PX0 + 60, PY0 + 60, PX0 + 260, PY0 + 90), 14, fill=(214, 206, 194, 255))
    return np.array(L.filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)
PL_ON, PL_OFF = printer_layer(True), printer_layer(False)

FW, FHh = 620, 740                         # polaroid frame
def polaroid(img, dev):
    """frame + photo; dev 0..1 = developing (dark/greenish -> full colour)"""
    fr = np.zeros((FHh, FW, 3), np.float32) + np.array([248, 246, 240], np.float32)
    g = img.mean(2, keepdims=True)
    dark = np.array([52, 56, 50], np.float32)
    e = clip(dev); e1 = e ** 1.6
    ph = dark * (1 - e1) + (img * (0.55 + 0.45 * e) + g * (0.45 - 0.45 * e)) * e1
    ph = ph * (1 - 0.15 * (1 - e)) + np.array([0, 6, 14], np.float32) * (1 - e) * 0.5
    fr[30:590, 30:590] = ph
    return fr

def put(canvas, tile, cx, cy, ang, clip_top=None, shadow=True):
    h, w = tile.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), ang, 1.0); M[:, 2] += [cx - w / 2, cy - h / 2]
    warped = cv2.warpAffine(tile, M, (W, H), flags=cv2.INTER_LINEAR)
    mask = cv2.warpAffine(np.ones((h, w), np.float32), M, (W, H), flags=cv2.INTER_LINEAR)[..., None]
    if clip_top is not None: mask[:int(clip_top)] = 0
    if shadow:
        sh = cv2.GaussianBlur(cv2.warpAffine(np.ones((h, w), np.float32), M + np.float32([[0, 0, 10], [0, 0, 22]]), (W, H)), (41, 41), 0)[..., None] * 0.45
        if clip_top is not None: sh[:int(clip_top)] = 0
        canvas = canvas * (1 - sh)
    return canvas * (1 - mask) + warped * mask

def texts_on(f, items):
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (s, x, y, ft, col, a, anc) in items:
        if a > 0: d.text((x, y), s, font=ft, fill=tuple(int(c) for c in col) + (int(255 * a),), anchor=anc)
    arr = np.array(L).astype(np.float32); al = arr[..., 3:4] / 255; return f * (1 - al) + arr[..., :3] * al

def eject(t, s0, s1):
    """stepped mechanical feed: 3 pushes on the beats between s0 and s1 -> 0..1"""
    u = P(t, s0, s1); k = min(int(u * 3), 2); f = u * 3 - k
    return clip((k + eio(clip(f * 1.6))) / 3)

def frame(t):
    f = BG.copy(); items = []
    pin = eio(P(t, B(0), B(1)))                  # printer slides in
    pout = eio(P(t, B(13), B(14)))               # printer leaves at the drop
    py = -420 * (1 - pin) - 700 * pout
    blink = (int(t * 4) % 2 == 0) and (B(2) <= t < B(13))
    pl = PL_ON if blink else PL_OFF
    plM = np.float32([[1, 0, 0], [0, 1, py]])
    layer = cv2.warpAffine(pl, plM, (W, H))
    slot = SLOT_Y + py
    def photo(key, e_s0, e_s1, dev_s0, dev_s1, rest, tilt):
        u = eject(t, e_s0, e_s1)
        if u <= 0: return None
        dev = P(t, dev_s0, dev_s1)
        tile = polaroid(SQ[key], dev)
        if t < e_s1 + 0.05:                     # coming out of the slot
            cy = slot - FHh / 2 + FHh * u + 5; return (tile, 540, cy, 0, slot)
        m = eio(P(t, e_s1 + 0.05, e_s1 + 0.55))  # drops to its resting spot
        cx = 540 + (rest[0] - 540) * m; cy = (slot + FHh / 2 + 5) + (rest[1] - (slot + FHh / 2 + 5)) * m
        sh = 3 * np.sin(t * 28) * P(t, dev_s0, dev_s0 + .2) * (1 - P(t, dev_s0 + .6, dev_s0 + .8))   # shake to develop
        return (tile, cx, cy, tilt * m + sh, None)
    A_ = photo('a', B(2), B(5), B(5), B(8) + 0.4, (540, 1150), -4)
    # 'antes' moves aside when 'depois' starts printing
    if A_ is not None and t >= B(8):
        tile, cx, cy, ang, ct = A_; m = eio(P(t, B(8), B(9)))
        A_ = (tile, cx + (300 - cx) * m, cy + (1180 - cy) * m, ang + (-8 - ang) * m, ct)
        if t >= B(14):
            k = eio(P(t, B(14), B(15))); A_ = (tile, 300 + (290 - 300) * k, 1180 + (980 - 1180) * k, -7, None)
    D_ = photo('d', B(9), B(12), B(12), B(14), (540, 1150), 3)
    if D_ is not None and t >= B(14):
        tile, cx, cy, ang, ct = D_; k = eio(P(t, B(14), B(15)))
        D_ = (tile, cx + (790 - cx) * k, cy + (980 - cy) * k, ang + (6 - ang) * k, None)
    # final: zoom into 'depois'
    zf = eio(P(t, B(18), B(20)))
    for ph in (A_, D_):
        if ph is None: continue
        tile, cx, cy, ang, ct = ph
        if ct is not None: f = put(f, tile, cx, cy, ang, clip_top=ct, shadow=False)
        else:
            sc = 1 - 0.18 * (P(t, B(14), B(15)))
            tl = cv2.resize(tile, (int(FW * sc), int(FHh * sc)), interpolation=cv2.INTER_AREA)
            f = put(f, tl, cx, cy, ang)
    f = f * (1 - layer[..., 3:4] / 255) + layer[..., :3] * (layer[..., 3:4] / 255)
    if t >= B(14) + 0.3:
        a = P(t, B(15), B(15) + .3) * (1 - zf)
        items += [('antes', 290, 1360, FH, (245, 240, 230), a, 'ms'), ('depois', 800, 1360, FH, (245, 240, 230), a, 'ms')]
    if t < B(13):
        items.append(('REVELANDO O SORRISO', W / 2, 1780, FT, (230, 200, 140), P(t, B(1), B(1) + .3), 'ms'))
    f = texts_on(f, items)
    if zf > 0:                                     # push into the 'depois' photo -> full portrait
        z = 1 + 2.4 * zf; cx, cy = 790, 940
        M = np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]); f = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT)
        full = D
        f = f * (1 - P(t, B(19), B(20))) + full * P(t, B(19), B(20))
    fl = P(t, B(14) - 0.05, B(14)) * (1 - P(t, B(14), B(14) + 0.35)); f = f * (1 - 0.6 * fl) + 255 * 0.6 * fl
    return np.clip(f, 0, 255).astype(np.uint8)


finalizar(frame, END)
