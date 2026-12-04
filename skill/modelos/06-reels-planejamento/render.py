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

# ---------------- dentes do antes: mapeamento automático (lib/dentes.py) ou correção manual do Claude ("dentes" no material)
import dentes as DT
from dentes import contorno as tooth
MP = DT.reais(A) if not cfg.get('dentes') else {'ok': False}     # contorno REAL de cada dente (IA); senão o mapeamento clássico
if not MP.get('ok'): MP = DT.mapear(A, cfg.get('dentes'))
if len(sys.argv) > 3 and sys.argv[3] == '--conferir':      # só gera a imagem de conferência e sai
    out = os.path.splitext(OUT)[0] + '_dentes.jpg'
    (DT.conferencia_real if MP.get('real') else DT.conferencia)(A, MP, out)
    print(json.dumps({'conferencia': out, 'ok': MP.get('ok', False)}, ensure_ascii=False)); sys.exit()
if not MP.get('ok'):
    sys.exit('não consegui mapear os dentes do antes: rode com --conferir, olhe a imagem e passe "dentes" no material.json')
ORD = ['11', '21', '12', '22', '13', '23', '14', '24']
byd = {t[0]: t for t in MP['dentes']}; byp = {t[0]: t for t in MP['desenho']}
FDI = [f for f in ORD if f in byd and f in byp]
SHA = [MP['formas'][f] if MP.get('real') else tooth(*byd[f][1:5], f[1] == '3') for f in FDI]
DES = [tooth(*byp[f][1:5], f[1] == '3') for f in FDI]
def smile_arc(sh):
    xs_ = [s_[:, 0].mean() for s_ in sh]; ys_ = [s_[:, 1].max() for s_ in sh]
    c = np.polyfit(xs_, ys_, 2); xx = np.linspace(min(xs_) - 25, max(xs_) + 25, 60); return np.stack([xx, np.polyval(c, xx)], 1).astype(np.float32)
ARC = smile_arc(DES); MC = MP['boca']
# medidas reais do rosto (malha 3D) — se a IA não estiver instalada, usa as guias retas de antes
try:
    import ia, rosto as RO
    _M = ia.malha(np.clip(A, 0, 255).astype(np.uint8)); MAL = (_M[0], [e for e in _M[1] if e[0] < 468 and e[1] < 468]) if _M else None
except Exception: MAL = None
if MAL:
    G = RO.guias(MAL[0]); pe, pd = G['pupila_e'], G['pupila_d']; v_ = (pd - pe) / np.linalg.norm(pd - pe)
    BIP = np.float32([pe - v_ * 390, pd + v_ * 390])
    lm = G['linha_media']; c_ = np.polyfit(lm[:, 1], lm[:, 0], 1); MED = np.float32([[np.polyval(c_, 520), 520], [np.polyval(c_, 1500), 1500]])
    COMP = [G['comissura_e'], G['comissura_d']]; LAB = RO.labios(MAL[0])[0]; LAB = np.vstack([LAB, LAB[:1]])
else:
    BIP = np.float32([[150, 800], [930, 800]]); MED = np.float32([[MC[0], 520], [MC[0], 1500]]); COMP = None; LAB = None
COM = (MP['extremos'][0] - 0.3 * MP['largura_central'], MP['extremos'][1] + 0.3 * MP['largura_central'])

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
# REGRA 10: o vídeo termina DEVAGAR na foto ampliada do MAIOR sorriso (sai das poses pra não repetir)
cand_f = [cfg['depois_frente']] + list(cfg.get('depois_extra', []))
if cfg.get('final_foto'): cand_f = [cfg['final_foto']]
notas_f = [tamanho_sorriso(foto(Pth(p_))) for p_ in cand_f]; ESC_F = cand_f[int(np.argmax(notas_f))]
avisos.append(f'final: {ESC_F} (maior sorriso)')
_imf = foto(Pth(ESC_F)); FIM_FN = final_sorriso(_imf, rosto(_imf), cfg.get('final_s', 3.4))
if ESC_F in cfg.get('depois_extra', []):
    k_ = cfg['depois_extra'].index(ESC_F)
    if len(fin) > 1 and k_ < len(fin): fin.pop(k_)
if not fin: fin = [D]

B, T0, m = grade(cfg['musica'], 14, 8 + 2 * max(2, len(fin)) + 2, max_bpm=130)
dv = cfg.get('depois_video'); NF = max(2, len(fin)); T_FIM = B(22 + 2 * NF); END = T_FIM + cfg.get('final_s', 3.4)
DVF = Leitor(Pth(dv['arquivo']), dv.get('inicio', 0.5), speed=0.5) if dv else None

def frame(t):
    it = []
    if t >= T_FIM: return FIM_FN(t - T_FIM)
    if t < B(14):
        z, cx, cy = cam(t); f = warp(A, z, cx, cy)
        pl = P(t, B(0), B(1)); g = f.mean(2, keepdims=True); f = f * (1 - 0.38 * pl) + (g * 0.9 + np.array([10, 18, 30], np.float32)) * 0.38 * pl
        ga = 1 - P(t, B(12), B(13))
        if MAL:                                                              # escaneamento do rosto: malha 3D com volume
            ma = 0.55 * P(t, B(0), B(0) + 0.4) * (1 - P(t, B(2), B(3)))
            if ma > 0:
                Pz = MAL[0].copy(); Pz[:, :2] = tf(Pz[:, :2], z, cx, cy); f = RO.malha_volume(f, Pz, MAL[1], ma, corte_y=None)
        f = line(f, partial(tf(BIP, z, cx, cy), eio(P(t, B(1), B(1) + 0.35))), WHITE, 2, 0.85 * ga)
        f = line(f, partial(tf(MED, z, cx, cy), eio(P(t, B(2), B(2) + 0.35))), GOLD, 2, 0.9 * ga)
        if COMP is not None:
            for q_ in COMP:
                f = line(f, partial(tf(np.float32([[q_[0], q_[1] - 90], [q_[0], q_[1] + 90]]), z, cx, cy), eio(P(t, B(3), B(3) + 0.3))), WHITE, 2, 0.6 * ga)
            f = line(f, partial(tf(LAB, z, cx, cy), eio(P(t, B(3), B(3) + 0.5))), (240, 215, 170), 2, 0.7 * (1 - P(t, B(6), B(7))))
        else:
            for xx in COM:
                f = line(f, partial(tf(np.float32([[xx, MC[1] - 90], [xx, MC[1] + 90]]), z, cx, cy), eio(P(t, B(3), B(3) + 0.3))), WHITE, 2, 0.6 * ga)
        f = line(f, partial(tf(ARC, z, cx, cy), eio(P(t, B(4), B(4) + 0.4))), GOLD, 3, 0.9 * ga)
        la = 1 - P(t, B(5), B(5) + 0.25)
        p = tf(BIP[1:2] - [0, 10], z, cx, cy)[0]; p[0] = min(p[0], W - 40); it.append(('LINHA BIPUPILAR', p[0], p[1] - 10, fms, WHITE, P(t, B(1), B(1) + .2) * la, 'rs'))
        p = tf(MED[0:1] + [8, 20], z, cx, cy)[0]; it.append(('LINHA MÉDIA', p[0], p[1], fms, GOLD, P(t, B(2), B(2) + .2) * la, 'ls'))
        p = tf(np.float32([[COM[1], MC[1] + 120]]), z, cx, cy)[0]; it.append(('ARCO DO SORRISO', p[0], p[1], fms, GOLD, P(t, B(4), B(4) + .2) * la, 'rs'))
        mo = eio(P(t, B(12), B(13) + 0.2))
        for k, idx in enumerate(range(len(FDI))):                              # um dente por batida (centrais primeiro)
            st = B(6) + k * (B(12) - B(6) - 0.5) / max(1, len(FDI)); u = eio(P(t, st, st + 0.32))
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
    return f * clip01((t - T0 + 0.01) / 0.15)

fol = gerar(frame, T0, END, cfg['musica'], OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'folha': fol}, ensure_ascii=False))
