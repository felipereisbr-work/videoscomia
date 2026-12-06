#!/usr/bin/env python3
"""Modelo 7 — Reels Protocolo Fotográfico.
Um visor de câmera focado na boca "tira" as fotos do protocolo (frontal, lateral D, lateral E) do ANTES e do DEPOIS
na batida; no drop o depois entra em foco; termina com a grade antes|depois ângulo por ângulo e o retrato do depois.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "antes":  {"frontal": "f.jpg", "lateral_d": "d.jpg", "lateral_e": "e.jpg"},     (frontal obrigatória; laterais opcionais)
  "depois": {"frontal": "f.jpg", "lateral_d": "d.jpg", "lateral_e": "e.jpg"},
  "retrato_final": "foto do depois de rosto inteiro (opcional; senão usa a frontal do depois)",
  "boca": {"antes_lateral_d": [0.55, 0.62]},   (opcional: centro da boca em frações da foto, se a detecção errar)
  "musica": "..." }
Só fotos OFICIAIS (estúdio). Antes e depois do mesmo paciente.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
GOLD = (226, 190, 120); WHITE = (255, 255, 255)
LABEL = {'frontal': 'FRONTAL', 'lateral_d': 'LATERAL D', 'lateral_e': 'LATERAL E'}
avisos = []

# ---------------- fotos
SH = {}
for fase in ('antes', 'depois'):
    for ang in ('frontal', 'lateral_d', 'lateral_e'):
        p = (cfg.get(fase) or {}).get(ang)
        if not p: continue
        im = foto(Pth(p)); r = rosto(im); hz = horizontal(im)
        cx, cy, mw = centro_boca(im, r, (cfg.get('boca') or {}).get(f'{fase}_{ang}'))
        if not (cfg.get('boca') or {}).get(f'{fase}_{ang}'):          # malha do rosto acerta a boca até de perfil
            try:
                import ia
                M = ia.malha(np.asarray(im))
                if M is not None:
                    Pm = M[0][:, :2]; c_ = (Pm[61] + Pm[291] + Pm[0] + Pm[17]) / 4; cx, cy = float(c_[0]), float(c_[1])
                    mw = max(float(np.linalg.norm(Pm[291] - Pm[61])), float(np.linalg.norm(Pm[454] - Pm[234])) * 0.42)
            except Exception: pass
        SH[(fase, ang)] = dict(im=im, c=(cx, cy), mw=mw, hz=hz)
if ('antes', 'frontal') not in SH or ('depois', 'frontal') not in SH:
    sys.exit('faltou a foto frontal do antes ou do depois')
ANG = [a for a in ('frontal', 'lateral_d', 'lateral_e') if ('antes', a) in SH and ('depois', a) in SH]
for fase in ('antes', 'depois'):
    for a in ('lateral_d', 'lateral_e'):
        if (fase, a) in SH and a not in ANG: avisos.append(f'{fase} {a}: falta o mesmo ângulo do outro lado — ângulo deixado de fora')

def crop(k, mult, ow, oh, zoom=1.0, dx=0.0, dy=0.0):
    s = SH[k]; (cx, cy), mw = s['c'], s['mw']; cw = mw * mult / zoom; ch = cw * oh / ow
    box = (cx - cw / 2 + dx * mw, cy - ch / 2 + dy * mw, cx + cw / 2 + dx * mw, cy + ch / 2 + dy * mw)
    return np.asarray(s['im'].transform((ow, oh), Image.EXTENT, box, Image.BICUBIC, fillcolor=(10, 10, 10)), np.float32)

CW, CH = 480, 360                    # cartão 4:3 da grade final (tela dividida: horizontal pode)
CARD = {k: crop(k, 1.9, CW, CH) for k in SH}
TW, TH = 300, 225
THUMB = {k: cv2.resize(CARD[k], (TW, TH), interpolation=cv2.INTER_AREA) for k in SH}
VIS = {}                             # visor vertical: foto horizontal é girada para ocupar a tela (regra da skill)
for k, s in SH.items():
    if s['hz']:
        VIS[k] = np.asarray(em_pe(s['im'], W, H), np.float32); avisos.append(f'{k[0]} {k[1]}: foto horizontal girada no visor')

# REGRA 10: termina DEVAGAR na foto AMPLIADA do MAIOR sorriso (entre "retrato_final"/"depois_fotos" e as fotos do depois)
cand_f = ([cfg['retrato_final']] if cfg.get('retrato_final') else []) + list(cfg.get('depois_fotos', []))
cand_f = cand_f or [(cfg.get('depois') or {}).get(a) for a in ('frontal', 'lateral_d', 'lateral_e') if (cfg.get('depois') or {}).get(a)]
notas_f = [tamanho_sorriso(foto(Pth(p_))) for p_ in cand_f]; FIN_P = cand_f[int(np.argmax(notas_f))]
FINIM = foto(Pth(FIN_P)); FINAL_S = cfg.get('final_s', 3.4); FIM_FN = final_sorriso(FINIM, rosto(FINIM), FINAL_S)

# ---------------- batidas: 3 fotos do antes, ponte, depois entra em foco no drop (batida 14)
n = len(ANG)
SHOTS = [(('antes', a), 3 * i, 3 * i + 2) for i, a in enumerate(ANG)]
SHOTS += [(('depois', ANG[0]), 10, 14)] + [(('depois', a), 14 + 1 + 2 * (i - 1), 14 + 2 + 2 * (i - 1)) for i, a in enumerate(ANG) if i > 0]
G0 = SHOTS[-1][2]                     # grade final começa na última foto
B, T0, m = grade(cfg['musica'], 14, G0 - 14 + 12)
END = B(G0 + 4) + FINAL_S
fh, fm, fms = fonte('Montserrat', 34, 600), fonte('JetBrainsMono', 26, 500), fonte('JetBrainsMono', 20, 500)
flab, fcol = fonte('Montserrat', 24, 600), fonte('Montserrat', 40, 500)
def strip_pos(i): return (60 + (i % 3) * 330, 1540)
GX = {'antes': 40, 'depois': 560}
GY = {a: 330 + 430 * i + (430 * (3 - n)) // 2 for i, a in enumerate(ANG)}

def viewfinder(k, t, a0, sh):
    if k in VIS: f = VIS[k].copy()
    else:
        z = 1 + 0.06 * P(t, a0, sh)
        f = crop(k, 2.4, W, H, zoom=z, dx=0.02 * np.sin(t * 2.1), dy=0.015 * np.cos(t * 1.7))
    if k == ('depois', ANG[0]):       # foco automático sobe até o drop
        bl = 1 - eio(P(t, B(12), B(14) - 0.05))
        if bl > 0.01: r = int(1 + 40 * bl) * 2 + 1; f = cv2.GaussianBlur(f, (r, r), 0)
    return f

def ui(f, k, t, sh, it):
    num = ANG.index(k[1]) + 1
    it.append((k[0].upper(), W / 2, 140, fh, WHITE, 1, 'ms'))
    it.append((f'FOTO {num}/{n} · {LABEL[k[1]]}', W / 2, 190, fm, GOLD, 1, 'ms'))
    ov = f.copy()
    for (cx, cy, sx, sy) in ((70, 260, 1, 1), (1010, 260, -1, 1), (70, 1480, 1, -1), (1010, 1480, -1, -1)):
        cv2.line(ov, (cx, cy), (cx + 70 * sx, cy), (245, 240, 230), 3, cv2.LINE_AA); cv2.line(ov, (cx, cy), (cx, cy + 70 * sy), (245, 240, 230), 3, cv2.LINE_AA)
    pul = 1 + 0.06 * np.sin(t * 14) * P(t, sh - 0.6, sh); bw, bh = int(330 * pul), int(200 * pul)
    cv2.rectangle(ov, (540 - bw, 960 - bh), (540 + bw, 960 + bh), GOLD, 2, cv2.LINE_AA)
    cv2.circle(ov, (90, 220), 9, (230, 60, 60), -1, cv2.LINE_AA)
    it.append(('REC', 108, 228, fms, WHITE, 1, 'ls')); it.append(('ISO 100  1/200  f/8', W - 70, 228, fms, WHITE, .8, 'rs'))
    return f * 0.15 + ov * 0.85

def paste(f, img, x, y, a=1.0, border=GOLD):
    h, w = img.shape[:2]; x, y = int(x), int(y)
    x0, y0, x1, y1 = max(x, 0), max(y, 0), min(x + w, W), min(y + h, H)
    if x1 <= x0 or y1 <= y0: return f
    f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - a) + img[y0 - y:y1 - y, x0 - x:x1 - x] * a
    if border is not None and a > 0:
        ov = f.copy(); cv2.rectangle(ov, (x0, y0), (x1 - 1, y1 - 1), border, 2, cv2.LINE_AA); f = f * (1 - a) + ov * a
    return f

def frame(t):
    it = []
    if t < B(G0) + 0.45:
        cur = max(i for i, s in enumerate(SHOTS) if t >= B(s[1]) - 0.001) if t >= B(0) else 0
        k, a0, sh = SHOTS[cur]; ta0, tsh = B(a0), B(sh); frozen = t >= tsh
        f = viewfinder(k, min(t, tsh), ta0, tsh)
        if not frozen: f = ui(f, k, t, tsh, it)
        fl = P(t, tsh, tsh + 0.03) * (1 - P(t, tsh + 0.03, tsh + 0.25)); f = f * (1 - 0.85 * fl) + 255 * 0.85 * fl
        if frozen:
            u = eio(P(t, tsh + 0.12, tsh + 0.42)); idx = ANG.index(k[1]); tx, ty = strip_pos(idx)
            if u > 0:
                bg = np.zeros((H, W, 3), np.float32) + 12
                small = cv2.resize(f, (max(int(W + (TW - W) * u), 2), max(int(H + (TH - H) * u), 2)), interpolation=cv2.INTER_AREA) if u < 1 else THUMB[k]
                f = paste(bg, small, tx * u, ty * u, 1.0)
        fase0 = 0 if k[0] == 'antes' else n
        for j in range(fase0, cur):
            kk = SHOTS[j][0]; tx, ty = strip_pos(ANG.index(kk[1]))
            f = paste(f, THUMB[kk], tx, ty, 0.95); it.append((LABEL[kk[1]], tx + TW / 2, ty + TH + 32, flab, WHITE, 0.95, 'ms'))
        if frozen and P(t, tsh + 0.12, tsh + 0.42) >= 1:
            tx, ty = strip_pos(ANG.index(k[1])); it.append((LABEL[k[1]], tx + TW / 2, ty + TH + 32, flab, WHITE, 1, 'ms'))
        last_a = SHOTS[n - 1][2]
        if B(last_a) + 0.45 <= t < B(10):            # ponte: "E AGORA, O DEPOIS"
            f = np.zeros((H, W, 3), np.float32) + 10
            for j in range(n):
                kk = SHOTS[j][0]; tx, ty = strip_pos(j)
                f = paste(f, THUMB[kk], tx, ty - 500 * eio(P(t, B(9), B(10))), 1 - P(t, B(9), B(10)))
            it.append(('E AGORA, O DEPOIS', W / 2, 960, fh, WHITE, P(t, B(9) - .2, B(9)) * (1 - P(t, B(10) - .1, B(10))), 'ms'))
    elif t < B(G0 + 4):
        f = np.zeros((H, W, 3), np.float32) + 12; g = B(G0); top = GY[ANG[0]]
        f[top - 30:GY[ANG[-1]] + CH + 50, 538:542] = np.array(GOLD, np.float32) * P(t, g + .4, g + .7)
        for row, a in enumerate(ANG):
            gy = GY[a]
            for side in ('antes', 'depois'):
                st = g + 0.45 + row * 0.18 + (0.09 if side == 'depois' else 0); al = eio(P(t, st, st + 0.25))
                f = paste(f, CARD[(side, a)], GX[side], gy + (1 - al) * 60, al)
            la = P(t, g + .45 + row * .18, g + .7 + row * .18)
            if la > 0:                                   # fundo escuro atrás do rótulo: a linha dourada não passa por cima da letra
                tw = int(flab.getlength(LABEL[a])) + 28; y_ = gy + CH + 10
                f[y_:y_ + 34, 540 - tw // 2:540 + tw // 2] = f[y_:y_ + 34, 540 - tw // 2:540 + tw // 2] * (1 - la) + 12 * la
            it.append((LABEL[a], W / 2, gy + CH + 34, flab, GOLD, la, 'ms'))
        it.append(('ANTES', GX['antes'] + CW / 2, top - 50, fcol, WHITE, P(t, g + .4, g + .7), 'ms'))
        it.append(('DEPOIS', GX['depois'] + CW / 2, top - 50, fcol, WHITE, P(t, g + .4, g + .7), 'ms'))
    else:
        return FIM_FN(t - B(G0 + 4))
    f = textos(f, it)
    return f * clip01((t - T0 + 0.01) / 0.15)

fol = gerar(frame, T0, END, cfg['musica'], OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'final': FIN_P, 'folha': fol}, ensure_ascii=False))
