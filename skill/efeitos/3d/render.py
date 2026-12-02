#!/usr/bin/env python3
"""Efeitos 3D — teste/vitrine dos três recursos novos, na batida da música:
  1) FOTO 3D: a câmera entra na foto do ANTES com paralaxe e vira o DEPOIS (profundidade por IA)
  2) MALHA 3D: scanner com a malha de 478 pontos do rosto, contorno dourado dos lábios, revela o sorriso
  3) RECORTE EM VÍDEO: o dentista falando com palavra gigante atrás da cabeça e o fundo trocado, recorte estável

Uso: python3 render.py material.json saida.mp4
{"antes_frente": "...", "depois_frente": "...", "video": "dentista.mov", "video_inicio": 5.0,
 "fundo": "foto do depois para trás do dentista", "palavra": "SORRISO", "musica": "..."}
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
import ia
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
GOLD = np.array([226, 190, 120], np.float32); WHITE = (255, 255, 255)
def alinhada(k):
    im = foto(Pth(cfg[k])); r = rosto(im)
    if r is None or r['nota'] < 3: sys.exit(f'não achei o rosto de frente na foto {k}')
    return np.asarray(enquadra(im, r, W, H, 800, 380), np.float32)
A, D = alinhada('antes_frente'), alinhada('depois_frente')
DA, DD = ia.profundidade(A), ia.profundidade(D)
MA = ia.malha(A.astype(np.uint8)); MD = ia.malha(D.astype(np.uint8))
B, T0, MUS = grade(cfg['musica'], 8, 20)
fh, fm, fms = fonte('Montserrat', 30, 600), fonte('JetBrainsMono', 24, 500), fonte('JetBrainsMono', 20, 500)

# ---------- parte 3: vídeo do dentista com recorte estável
VID = Pth(cfg['video']); V0 = cfg.get('video_inicio', 0.0)
LE = Leitor(VID, V0); RV = ia.RecorteVideo()
FUNDO = np.asarray(ImageOps.fit(foto(Pth(cfg.get('fundo', cfg['depois_frente']))), (W, H), centering=(0.5, 0.35)), np.float32)
FUNDO = cv2.GaussianBlur(FUNDO, (0, 0), 6) * 0.55
r0 = rosto(clipe(VID, V0 + 0.5, 1)[0]); YP = int(max(300, min(900, r0['box'][1] + r0['box'][3] * 0.2))) if r0 else 420
mask_prev = None

def mesh_layer(f, M, u_scan, u_lips, alpha=1.0):
    if M is None: return f
    P, tess, reg = M; ov = f.copy(); ys = P[:, 1]; y_line = ys.min() + (ys.max() - ys.min()) * u_scan
    for i, j in tess:
        if P[i, 1] <= y_line and P[j, 1] <= y_line:
            cv2.line(ov, tuple(map(int, P[i, :2])), tuple(map(int, P[j, :2])), (235, 240, 245), 1, cv2.LINE_AA)
    f = f * (1 - 0.55 * alpha) + ov * 0.55 * alpha
    if 0 < u_scan < 1:
        g = np.exp(-((np.arange(H, dtype=np.float32) - y_line) / 10) ** 2)[:, None, None]; f = f + g * GOLD * 0.9 * alpha
    if u_lips > 0:
        ov = f.copy(); n = int(len(reg['labios']) * u_lips)
        for i, j in reg['labios'][:n]: cv2.line(ov, tuple(map(int, P[i, :2])), tuple(map(int, P[j, :2])), tuple(map(int, GOLD)), 3, cv2.LINE_AA)
        f = f * (1 - alpha) + ov * alpha
    return f

END = B(26) + 0.4
def frame(t):
    global mask_prev
    it = []
    if t < B(8):                                            # 1) FOTO 3D: antes, câmera entrando com paralaxe
        u = clip01((t - B(0)) / (B(8) - B(0)))
        f = ia.foto3d(A, DA, ox=-60 + 120 * eio(u), oy=-25 + 30 * u, zoom=1.0 + 0.22 * eio(u))
        it += [('FOTO 3D', W / 2, 160, fh, WHITE, P(t, B(0), B(0) + .3), 'ms'), ('ANTES', W / 2, 1760, fm, WHITE, 1, 'ms')]
    elif t < B(16):                                         # 2) MALHA 3D: scanner no antes, troca para o depois
        f = A.copy(); u = P(t, B(8), B(11)); ul = P(t, B(11), B(13))
        if t < B(13):
            f = mesh_layer(f, MA, eio(u), eio(ul))
            it += [('MALHA 3D · 478 PONTOS', W / 2, 160, fh, WHITE, 1, 'ms'), (f'mapeando {int(100 * u)}%', W / 2, 205, fm, tuple(int(c) for c in GOLD), 1, 'ms')]
        else:
            k = eio(P(t, B(13), B(14)))
            f = ia.foto3d(D, DD, ox=40 * k, zoom=1.0 + 0.10 * P(t, B(13), B(16))) * k + mesh_layer(A.copy(), MA, 1, 1) * (1 - k)
            f = mesh_layer(f, MD, 1, 1, alpha=(1 - P(t, B(14), (B(15) + B(16)) / 2)) * k * 0.9)
            it += [('DEPOIS', W / 2, 1760, fm, WHITE, k, 'ms')]
        fl = P(t, B(13) - 0.05, B(13)) * (1 - P(t, B(13), B(13) + 0.35)); f = f * (1 - 0.6 * fl) + 255 * 0.6 * fl
    else:                                                   # 3) RECORTE EM VÍDEO
        fr = np.asarray(LE.next(), np.float32); m = RV.mascara(fr)
        mask_prev = m; k = eio(P(t, B(16), B(17)))
        bg = fr * (1 - k) + FUNDO * k
        a = eio(P(t, B(17), B(18)))
        if a > 0:
            ft = fonte('Anton', 330); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); from PIL import ImageDraw
            ImageDraw.Draw(L).text((W / 2, YP), cfg.get('palavra', 'SORRISO'), font=ft, fill=(244, 236, 220, int(240 * a)), anchor='mm')
            Lr = np.asarray(L, np.float32); al = Lr[..., 3:4] / 255; bg = bg * (1 - al) + Lr[..., :3] * al
        f = bg * (1 - m[..., None]) + fr * m[..., None]
        it += [('RECORTE EM VÍDEO', W / 2, 160, fh, WHITE, P(t, B(16), B(16) + .3) * (1 - P(t, B(18), B(19))), 'ms')]
    f = textos(f, it)
    return f * clip01((END - t) / 0.5) * clip01((t - T0 + 0.01) / 0.15)

fol = gerar(frame, T0, END, cfg['musica'], OUT, 0.7)
print(json.dumps({'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(MUS['bpm'], 1), 'folha': fol}, ensure_ascii=False))
