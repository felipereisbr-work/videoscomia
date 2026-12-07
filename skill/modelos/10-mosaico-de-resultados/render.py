#!/usr/bin/env python3
"""Modelo 10 — Mosaico de Resultados.
Close dos sorrisos dos pacientes, cada boca girada em pé (sorriso inteiro, os dois cantos), montando um mosaico 3x3
quadro a quadro na batida, em preto e branco. O mosaico ganha cor e as bocas vão trocando; no drop vira tela cheia,
um sorriso por vez alternando P&B e cor, e fecha num sorriso colorido.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "fotos": ["sorriso1.jpg", "sorriso2.jpg", ...],      (obrigatório: 6 a 30 fotos de RESULTADO — rosto de frente sorrindo ou close da boca)
  "assinatura": "@dra.renata",                         (opcional: pequena embaixo no final)
  "giro": "anti-horario",                              (opcional: "anti-horario" = lábio de cima para a esquerda, como a referência; ou "horario")
  "musica": "..." }
"""
import sys, os, json, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
FOTOS = cfg.get('fotos', []); avisos = []
if len(FOTOS) < 4: sys.exit('precisa de pelo menos 4 fotos de sorriso em "fotos" (o ideal é de 9 a 20)')
GIRO = cv2.ROTATE_90_CLOCKWISE if cfg.get('giro') == 'horario' else cv2.ROTATE_90_COUNTERCLOCKWISE

# ---------------- cada foto vira uma boca em pé (1080 x 1920), boca inteira com margem
try:
    import ia; TEM_IA = True
except Exception: TEM_IA = False
def boca_em_pe(path):
    im = np.asarray(foto(Pth(path)))
    M = ia.malha(im) if TEM_IA else None
    if M is not None:
        P_ = M[0][:, :2]; ce, cd = P_[61], P_[291]; cima, baixo = P_[0], P_[17]
        larg = float(np.linalg.norm(cd - ce)); alt = float(np.linalg.norm(baixo - cima))
        ang = math.atan2(cd[1] - ce[1], cd[0] - ce[0]); c = (ce + cd) / 2 * 0.5 + (cima + baixo) / 2 * 0.5
        lw = max(larg * 1.5, alt * 1.45 * 16 / 9)                     # boca ocupa ~2/3 do comprimento: os dois cantos com folga
        if larg < 260 and TEM_IA:                                     # boca muito pequena: melhora só o recorte da boca (rápido)
            try:
                r_ = int(lw * 0.62); x0, y0 = int(max(0, c[0] - r_)), int(max(0, c[1] - r_))
                sub = im[y0:int(c[1] + r_), x0:int(c[0] + r_)]; sub2 = ia.melhorar_foto(sub, max_lado=max(sub.shape[:2]) * 2)
                k = sub2.shape[1] / sub.shape[1]; im = sub2; c = (c - [x0, y0]) * k; lw = lw * k
            except Exception: pass
        OW, OH = 1920, 1080; s = OW / lw; ca, sa = math.cos(-ang) * s, math.sin(-ang) * s
        A = np.float32([[ca, -sa, OW / 2 - (ca * c[0] - sa * c[1])], [sa, ca, OH / 2 - (sa * c[0] + ca * c[1])]])
        hz = cv2.warpAffine(im, A, (OW, OH), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    else:                                                             # close da boca (sem rosto): usa a foto inteira
        avisos.append(f'{os.path.basename(path)}: não achei o rosto — usei a foto inteira como close da boca')
        hz = im if im.shape[1] >= im.shape[0] else cv2.rotate(im, cv2.ROTATE_90_CLOCKWISE)
        hz = np.asarray(ImageOps.fit(Image.fromarray(hz), (1920, 1080), centering=(0.5, 0.5)))
    return cv2.rotate(hz, GIRO).astype(np.float32)
IMG = [boca_em_pe(p) for p in FOTOS]; N = len(IMG)
CW, CH = W // 3, H // 3
CEL = [cv2.resize(x, (CW, CH), interpolation=cv2.INTER_AREA) for x in IMG]
def pb(x): g = x.mean(2, keepdims=True); return np.repeat(np.clip((g - 128) * 1.12 + 132, 0, 255), 3, 2)
CEL_PB = [pb(x) for x in CEL]

# ---------------- batidas: montagem (9 meias batidas) + mosaico vivo (8 batidas) -> drop: tela cheia
NC = min(6, N); MONT = 5; VIVO = 8; ANTES = MONT + VIVO
bpm = batidas(cfg['musica'])['bpm']; NB = 1 if 60 / bpm >= 1.0 else 2          # tela cheia: cada sorriso ~1 s ou mais
B, T0, m = grade(cfg['musica'], ANTES, NC * NB + 3, max_bpm=120)
h = (B(1) - B(0)) / 2
EV_POP = [B(0) + k * h for k in range(9)]                                      # cada quadradinho entra numa meia batida
EV_VIVO = [B(MONT) + k * h for k in range(2 * VIVO)]                            # trocas no mosaico vivo
T_FIM = B(ANTES + NC * NB)
# REGRA 10: termina DEVAGAR na foto AMPLIADA do MAIOR sorriso (rosto inteiro; entre as fotos ou "final_foto")
_cf = [cfg['final_foto']] if cfg.get('final_foto') else FOTOS
_nt = [tamanho_sorriso(foto(Pth(p_))) for p_ in _cf]; FIN_P = _cf[int(np.argmax(_nt))]; _imf = foto(Pth(FIN_P))
FINAL_S = cfg.get('final_s', 3.4); FIM_FN = final_sorriso(_imf, rosto(_imf), FINAL_S); END = T_FIM + FINAL_S

rng = random.Random(7); ordem = list(range(N)); rng.shuffle(ordem)
celula = [ordem[k % N] for k in range(9)]; prox = 9
estado = []                                                                    # linha do tempo de cada célula: (tempo, foto, cor)
for k in range(9): estado.append([(EV_POP[k], celula[k], False)])
trocar = [4, 0, 8, 2, 6, 1, 7, 3, 5]
for j, t in enumerate(EV_VIVO):
    c = trocar[j % 9]
    if j < 3: foto_, cor = estado[j][-1][1], True; c = j                       # primeiro a linha de cima ganha cor
    else:
        foto_ = ordem[prox % N]; prox += 1; cor = (j % 3 != 0)
        viz = {estado[v][-1][1] for v in range(9) if v != c}
        while foto_ in viz and N > 9: foto_ = ordem[prox % N]; prox += 1     # não repete foto já na tela
    estado[c].append((t, foto_, cor))
TELA = [ordem[k % N] for k in range(NC)]

F_ASS = fonte('Montserrat', 34, 700)
def celula_em(c, t):
    ev = [e for e in estado[c] if e[0] <= t]
    if not ev: return None, 0
    t0, f_, cor = ev[-1]; img = CEL[f_] if cor else CEL_PB[f_]
    if len(ev) > 1 and t < t0 + 0.1:                                             # troca com fusão curtinha
        _, f0, c0 = ev[-2]; a = (t - t0) / 0.1; img = (CEL[f0] if c0 else CEL_PB[f0]) * (1 - a) + img * a
    return img, t - ev[0][0]

def frame(t):
    if t >= T_FIM: return FIM_FN(t - T_FIM)
    if t < B(ANTES):
        f = np.zeros((H, W, 3), np.float32)
        for c in range(9):
            img, idade = celula_em(c, t)
            if img is None: continue
            x0, y0 = (c % 3) * CW, (c // 3) * CH
            if idade < 0.12:                                                    # entra com um pulo
                z = 1.12 - 0.12 * eio(idade / 0.12); img = cv2.warpAffine(img, np.float32([[z, 0, CW / 2 * (1 - z)], [0, z, CH / 2 * (1 - z)]]), (CW, CH))
                img = img + (255 - img) * 0.25 * (1 - idade / 0.12)
            f[y0:y0 + CH, x0:x0 + CW] = img
        for k in (1, 2): f[:, k * CW - 2:k * CW + 2] = 0; f[k * CH - 2:k * CH + 2] = 0
        return f
    k = min(NC - 1, int((t - B(ANTES)) // (B(ANTES + NB) - B(ANTES)))); a0 = B(ANTES + k * NB)
    img = IMG[TELA[k]]; cor = (k % 2 == 1) or k == NC - 1
    if not cor: img = pb(img)
    a1 = B(ANTES + (k + 1) * NB) if k < NC - 1 else T_FIM; z = 1 + 0.06 * P(t, a0, a1)
    f = cv2.warpAffine(img, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    fl = 1 - P(t, B(ANTES), B(ANTES) + 0.3) if k == 0 else 0; f = f + (255 - f) * 0.6 * fl
    if cfg.get('assinatura') and k == NC - 1:
        g = np.clip((np.arange(H, dtype=np.float32) - (H - 320)) / 320, 0, 1)[:, None, None]
        f = f * (1 - 0.55 * g * P(t, a0, a0 + 0.4))
        f = textos(f, [(cfg['assinatura'], W / 2, H - 110, F_ASS, (255, 255, 255), P(t, a0 + 0.1, a0 + 0.5), 'mm')])
    return f

fol = gerar(frame, T0, END, cfg['musica'], OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'fotos': N, 'final': FIN_P, 'folha': fol}, ensure_ascii=False))
