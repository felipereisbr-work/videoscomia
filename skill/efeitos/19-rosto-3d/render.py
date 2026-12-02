#!/usr/bin/env python3
"""Efeito 19 — Rosto 3D: o rosto do ANTES vira um modelo 3D que gira na batida, com a malha, os LÁBIOS separados em dourado
e as medidas reais do rosto (terços, linha média, largura do sorriso); flash e o DEPOIS gira em 3D; fecha nas fotos do depois.
Tudo a partir de UMA foto de frente (malha de 478 pontos da IA — não precisa de scanner).

Uso:  python3 render.py material.json saida.mp4
{"antes_frente": "...", "depois_frente": "...", "depois_extra": ["..."], "musica": "..."}     (precisa de: setup.py --3d)
"""
import sys, os, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from efeito import *
import rosto as RO

B, T0 = batidas_do_efeito(12, 14); END = fim(18.2)
RA, RD = RO.Rosto3D(A), RO.Rosto3D(D)
def fundo(img): return cv2.GaussianBlur(img, (0, 0), 30) * 0.28
FA, FD = fundo(A), fundo(D)
fh, fm, fms, fbig = mfont(30, 600), fonte('JetBrainsMono', 24, 500), fonte('JetBrainsMono', 20, 500), mfont(84, 300)
GOLDt = tuple(int(c) for c in GOLD)
def push(img, z, cy=960):
    return cv2.warpAffine(img, np.float32([[z, 0, W / 2 - 540 * z], [0, z, H / 2 - cy * z]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def labios(f, Q, a):
    """lábios separados do resto do rosto: brilho dourado por cima só dos lábios."""
    if a <= 0: return f
    m = np.zeros(f.shape[:2], np.float32)
    cv2.fillPoly(m, [np.round(Q[RO.LAB_FORA, :2] * 4).astype(np.int32)], 1.0, cv2.LINE_AA, 2)
    cv2.fillPoly(m, [np.round(Q[RO.LAB_DENTRO, :2] * 4).astype(np.int32)], 0.0, cv2.LINE_AA, 2)
    m = cv2.GaussianBlur(m, (0, 0), 1.2)[..., None] * a
    f = f * (1 - 0.45 * m) + (f * 0.5 + GOLD * 0.75) * 0.45 * m
    cv2.polylines(f, [np.round(Q[RO.LAB_FORA, :2] * 4).astype(np.int32)], True, GOLDt, 2, cv2.LINE_AA, 2)
    return f

def medidas(f, Q, a, it):
    """terços do rosto + linha média + largura do sorriso, nas medidas reais desta foto."""
    if a <= 0: return f
    G = RO.guias(Q); ov = f.copy(); x0, x1 = Q[:468, 0].min() - 70, Q[:468, 0].max() + 70
    ys = [G['topo'][1], G['glabela'][1], G['subnasal'][1], G['mento'][1]]
    for y in ys: cv2.line(ov, (int(x0), int(y)), (int(x1), int(y)), (240, 235, 225), 2, cv2.LINE_AA)
    lm = G['linha_media']; cv2.polylines(ov, [np.round(lm * 4).astype(np.int32)], False, GOLDt, 2, cv2.LINE_AA, 2)
    ce, cd = G['comissura_e'], G['comissura_d']; cv2.line(ov, tuple(np.int32(ce + [0, 46])), tuple(np.int32(cd + [0, 46])), GOLDt, 3, cv2.LINE_AA)
    f = f * (1 - a) + ov * a
    tot = sum(G['tercos'])
    for k, (nm, v) in enumerate(zip(('SUPERIOR', 'MÉDIO', 'INFERIOR'), G['tercos'])):
        it.append((f'{nm} {100 * v / tot:.0f}%', x1 + 8, (ys[k] + ys[k + 1]) / 2 + 8, fms, WHITE, a, 'ls'))
    it.append(('LARGURA DO SORRISO', (ce[0] + cd[0]) / 2, ce[1] + 84, fms, GOLDt, a, 'ms'))
    return f

def frame(t):
    it = []
    if t < B(12):
        antes = t < B(6); R_, fb = (RA, FA) if antes else (RD, FD)
        if antes: yaw = -22 * math.cos(math.pi * P(t, B(0), B(6)))                     # gira de um lado para o outro
        else: yaw = 22 * math.cos(math.pi * P(t, B(6), B(12)))
        pitch = 5 * math.sin(2 * math.pi * P(t, B(0), B(12)))
        ent = eio(P(t, B(0), B(1)))
        mal = 0.45 * ent * (1 - P(t, B(4), B(5))) if antes else 0.3 * (1 - P(t, B(7), B(8)))
        f = R_.render(yaw * ent if antes else yaw, pitch, True, mal, fundo=fb); Q = R_.pontos(yaw * ent if antes else yaw, pitch)
        if antes:
            f = labios(f, Q, eio(P(t, B(2), B(2) + 0.3)) * (1 - P(t, B(5), B(6))))
            f = medidas(f, Q, eio(P(t, B(3), B(3) + 0.3)) * (1 - P(t, B(5) + 0.3, B(6))), it)
        hud = P(t, B(0), B(0) + 0.3)
        step = 'ROSTO EM 3D' if t < B(2) else 'LÁBIOS' if t < B(3) else 'MEDIDAS DO ROSTO' if t < B(6) else 'NOVO SORRISO'
        it += [('ESCANEAMENTO 3D', W / 2, 150, fh, WHITE, hud, 'ms'), (step, W / 2, 196, fm, GOLDt, hud, 'ms'),
               ('ANTES' if antes else 'DEPOIS', W / 2, 1640, fbig, WHITE, hud, 'ms'), ('animação ilustrativa', W / 2, 1830, fms, (210, 205, 195), hud * .8, 'ms')]
        fl = P(t, B(6) - 0.05, B(6)) * (1 - P(t, B(6), B(6) + 0.35)); f = f * (1 - 0.75 * fl) + 255 * 0.75 * fl
    else:
        k = 0 if t < B(15) else 1; a0, a1 = (B(12), B(15))[k], (B(15), END)[k]
        f = push(FIN[k], 1 + 0.05 * (t - a0) / max(0.1, a1 - a0), 900)
        fl = P(t, B(12) - 0.05, B(12)) * (1 - P(t, B(12), B(12) + 0.3)); f = f * (1 - 0.5 * fl) + 255 * 0.5 * fl
    return np.clip(texts_on(f, it), 0, 255).astype(np.uint8)

finalizar(frame, END)
