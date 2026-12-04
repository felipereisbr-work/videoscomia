#!/usr/bin/env python3
"""Modelo 5 — Caras e Bocas (refeito com as referências do Felipe: Rayssa, Rosana, Ana Paula).
Vídeos de sorriso, risada e caras e bocas do DEPOIS, em takes LONGOS e elegantes (~2 a 3 s), close da boca em vídeo,
um respiro do ANTES em P&B com "travadinha", flash quente na volta pra cor, as BOCAS antes/depois uma em cima da outra
e o final devagar na foto ampliada do maior sorriso (regra 10). Corte na batida, sem texto.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "depois_videos": [{"arquivo": "d.mov", "inicio": 17.3}, ...],   (obrigatório: 2 a 5 momentos DIFERENTES do depois — rindo, sorrindo, olhando pro lado)
  "depois_boca_video": {"arquivo": "d.mov", "inicio": 10.0},       (recomendado: momento com a boca bem aberta — vira close da boca em vídeo)
  "antes": [{"arquivo": "a.mov", "inicio": 5.0}, "antes.jpg"],      (obrigatório: vídeo ou foto do antes — vira P&B com travadinha e brilhos)
  "abertura_pb": {"arquivo": "reacao.mov", "inicio": 1.5},          (recomendado: momento de emoção — abre o vídeo em P&B)
  "rajada": [{"arquivo": "d.mov", "inicio": 3.3}, ...],              (recomendado: 4 momentos rápidos de caras e bocas, meia batida cada)
  "antes_boca": "antes_boca.mov",                                    (recomendado: close da boca do antes — vídeo de preferência, vira P&B)
  "bocas_antes": "antes_boca.jpg",                                   (opcional: foto da boca do antes para a comparação; sem ela usa antes_boca)
  "depois_fotos": ["d1.jpg", "d2.jpg"],                              (recomendado: fotos REAIS do depois — a do maior sorriso fecha o vídeo)
  "musica": "..." }
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image, ImageFilter, ImageDraw

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
norm = lambda x: x if isinstance(x, dict) else {'arquivo': x}
DV = [norm(x) for x in cfg.get('depois_videos', [])]; AV = [norm(x) for x in cfg.get('antes', [])]
if len(DV) < 1 or len(AV) < 1: sys.exit('precisa de pelo menos 1 vídeo do depois e 1 vídeo/foto do antes')
avisos = []
for it in DV:                                            # sem "inicio": o medidor de sorriso escolhe o sorriso mais aberto
    if it.get('inicio') in (None, 'auto'):
        try:
            import rosto as RO; pk = RO.inicio_auto(Pth(it['arquivo'])); it['inicio'] = pk[0] if pk else 0.3
        except Exception: it['inicio'] = 0.3

try:
    import ia; TEM_IA = True
except Exception: TEM_IA = False
def caixa_boca(im, fator=1.35, alto=16 / 9):
    """recorte vertical (9:16) com a boca inteira no meio: largura = fator x boca (os dois cantos com margem)"""
    if not TEM_IA: return None
    M = ia.malha(np.asarray(im))
    if M is None: return None
    Pm = M[0][:, :2]; c = (Pm[61] + Pm[291] + Pm[0] + Pm[17]) / 4; lw = np.linalg.norm(Pm[291] - Pm[61]) * fator
    bw, bh = lw, lw * alto; x0 = min(max(0, c[0] - bw / 2), im.width - bw); y0 = min(max(0, c[1] - bh * 0.45), im.height - bh)
    return (x0, y0, x0 + bw, y0 + bh)
def boca_horiz(im, fator=1.7):
    """faixa horizontal 1080x958 com a boca inteira (para as bocas uma em cima da outra)"""
    if horizontal(im) and not (TEM_IA and ia.malha(np.asarray(im)) is not None): return ImageOps.fit(im, (1080, 958))
    bx = caixa_boca(im, fator, 958 / 1080)
    return im.transform((1080, 958), Image.EXTENT, bx, Image.BICUBIC) if bx else ImageOps.fit(im, (1080, 958))
def foto_tela(p):
    im = foto(Pth(p)); r = rosto(im)
    if horizontal(im):
        bx = caixa_boca(im)
        if bx: return im.transform((W, H), Image.EXTENT, bx, Image.BICUBIC)
        fundo = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(40))           # close horizontal da boca: boca inteira
        fundo = Image.fromarray((np.asarray(fundo, np.float32) * 0.45).astype(np.uint8))  # na largura toda, fundo desfocado
        fr = im.resize((W, int(im.height * W / im.width)), Image.LANCZOS); fundo.paste(fr, (0, (H - fr.height) // 2)); return fundo
    return enquadra(im, r, W, H, 800, 300) if r else ImageOps.fit(im, (W, H))

# ---------------- plano (em batidas) — padrões das referências do Felipe (Rayssa, Rosana, Ana Paula C&B)
mus = cfg['musica']; bpm = batidas(mus)['bpm']; bpm = bpm / 2 if bpm > 130 else bpm; beat = 60 / bpm
nb = max(2, int(round(2.3 / beat))); nb2 = max(1, int(round(1.6 / beat)))
RAJ = [norm(x) for x in cfg.get('rajada', [])]
PL = []
if cfg.get('abertura_pb'): PL.append(('abre', None, nb))                 # 1) abre em P&B no momento de emoção (Rayssa)
if RAJ: PL.append(('rajada', None, max(1, int(round(len(RAJ) * 0.5)))))   # 2) rajada de caras e bocas, meia batida cada (Rayssa)
PL.append(('d', 0, nb))                                                   # 3) depois impactante
if cfg.get('depois_boca_video'): PL.append(('dboca', None, nb))           # 4) close da boca em vídeo (Rosana, Ana Paula)
PL.append(('a', 0, nb2))                                                  # 5) antes P&B, travadinha + brilhos (Rosana)
if len(DV) > 1: PL.append(('d', 1, nb))                                   # 6) dupla exposição -> depois em câmera lenta
if cfg.get('antes_boca'): PL.append(('aboca', 1, nb2))                    # 7) boca do antes P&B (Ana Paula)
for k in range(2, len(DV)): PL.append(('d', k, nb))                       # 8) mais momentos do depois
dfotos = cfg.get('depois_fotos', [])
if cfg.get('antes_boca') and (dfotos or cfg.get('depois_boca_video')): PL.append(('bocas', None, nb + nb2))   # 9) flash laranja -> bocas
B, T0, m = grade(mus, 0, sum(p[2] for p in PL) + 1, max_bpm=130)

# ---------------- peças (vídeos lidos quadro a quadro, sem carregar tudo na memória)
segs = []; i = 0
for kind, idx, n in PL:
    a, b = B(i), B(i + n)
    if kind == 'd':
        it = DV[idx]; vel = it.get('vel', 0.6 if idx == 1 else 1.0)            # o 2º momento vai em câmera lenta
        segs.append((a, b, 'd', dict(path=Pth(it['arquivo']), ss=it['inicio'], vel=vel)))
    elif kind == 'abre':
        it = norm(cfg['abertura_pb']); segs.append((a, b, 'abre', dict(path=Pth(it['arquivo']), ss=it.get('inicio', 0.3))))
    elif kind == 'rajada':
        segs.append((a, b, 'rajada', [dict(path=Pth(r_['arquivo']), ss=r_.get('inicio', 0.3)) for r_ in RAJ]))
    elif kind == 'dboca':                                               # close da boca no vídeo: lê em 4K e recorta a boca
        it = cfg['depois_boca_video']; GR = (2160, 3840)
        q = Leitor(Pth(it['arquivo']), it.get('inicio', 0.5), size=GR).next(); bx = caixa_boca(Image.fromarray(q))
        if not bx: avisos.append('não achei a boca no vídeo do close — usei o vídeo inteiro')
        segs.append((a, b, 'd', dict(path=Pth(it['arquivo']), ss=it.get('inicio', 0.5), size=GR if bx else (W, H), crop=bx)))
    elif kind in ('a', 'aboca'):
        src = norm(cfg['antes_boca']) if kind == 'aboca' else AV[idx % len(AV)]; p = Pth(src['arquivo'])
        if eh_video(p): segs.append((a, b, 'a', dict(path=p, ss=src.get('inicio', 0.3))))
        else: segs.append((a, b, 'a', pb(foto_tela(src['arquivo']))))
    else:
        ab = norm(cfg.get('bocas_antes') or cfg['antes_boca']); pa = Pth(ab['arquivo'])   # foto do antes para a comparação das bocas
        ia_ = foto(pa) if not eh_video(pa) else Image.fromarray(Leitor(pa, ab.get('inicio', 0.3)).next())
        if dfotos:
            cand = sorted(dfotos, key=lambda p: -tamanho_sorriso(foto(Pth(p))))
            dd = foto(Pth(cand[1] if len(cand) > 1 else cand[0]))           # o maior sorriso fica pro final
        else:
            it = cfg['depois_boca_video']; dd = Image.fromarray(Leitor(Pth(it['arquivo']), it.get('inicio', 0.5) + 0.5).next())
        segs.append((a, b, 'bocas', (boca_horiz(dd), boca_horiz(ia_))))
    i += n
_RD = {}
def quadro(k, sp):
    if k not in _RD:
        for k0 in list(_RD): _RD.pop(k0).p.kill()                       # um leitor aberto por vez
        _RD[k] = Leitor(sp['path'], sp['ss'], size=sp.get('size', (W, H)), speed=sp.get('vel', 1.0))
    im = Image.fromarray(_RD[k].next())
    if sp.get('crop'): im = im.transform((W, H), Image.EXTENT, sp['crop'], Image.BICUBIC)
    return im
T_FIM = B(i)

# final (regra 10): foto ampliada do maior sorriso, devagar
if dfotos:
    notas = [tamanho_sorriso(foto(Pth(p))) for p in dfotos]; FIN = dfotos[int(np.argmax(notas))]; imf = foto(Pth(FIN))
    FIM = final_sorriso(imf, rosto(imf), cfg.get('final_s', 3.4)); END = T_FIM + cfg.get('final_s', 3.4)
else:
    FIM = None; END = T_FIM + 0.6; avisos.append('sem "depois_fotos": o vídeo não termina na foto ampliada (regra 10) — mande fotos reais do depois')

# ---------------- efeitos das referências
def brilhos(im, t, forca=1.0):
    """riscos de luz diagonais + estrelinhas brilhando por cima do P&B (Rosana): luz que passa e pisca"""
    L = Image.new('L', (W // 2, H // 2), 0); d = ImageDraw.Draw(L); rng = np.random.default_rng(int(t * 6))
    for k in range(3):                                                    # riscos atravessando na diagonal
        x0 = ((t * 900 + k * 420) % 1500) - 300; y0 = -100 + k * 260
        d.line([(x0, y0), (x0 - 520, y0 + 1100)], fill=int(150 * forca), width=3 + k)
    for k in range(5):                                                    # estrelinhas
        cx, cy = rng.integers(40, W // 2 - 40), rng.integers(60, H // 2 - 60); r_ = int(rng.integers(10, 34) * forca)
        d.line([(cx - r_, cy), (cx + r_, cy)], fill=230, width=2); d.line([(cx, cy - r_), (cx, cy + r_)], fill=230, width=2)
    L = L.filter(ImageFilter.GaussianBlur(3)).resize((W, H)); g = np.asarray(L, np.float32)[..., None] / 255
    a_ = np.asarray(im, np.float32); return Image.fromarray(np.clip(a_ + (255 - a_) * g * 0.9, 0, 255).astype(np.uint8))
def tela(a_, b_, k):                                                       # dupla exposição (screen) com peso k do quadro de baixo
    A = np.asarray(a_, np.float32) / 255; Bq = np.asarray(b_, np.float32) / 255; S = 1 - (1 - A * k) * (1 - Bq)
    return Image.fromarray((np.clip(S, 0, 1) * 255).astype(np.uint8))
_RJ = {}
def quadro_raj(k, j, sp):
    if (k, j) not in _RJ:
        for k0 in list(_RJ): _RJ.pop(k0).p.kill()
        _RJ[(k, j)] = Leitor(sp['path'], sp['ss'])
    return Image.fromarray(_RJ[(k, j)].next())

def warm(im):
    a = np.asarray(im, np.float32) / 255; a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1); a[..., 0] *= 1.03; a[..., 2] *= 0.97
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
VOLTAS = [s[0] for k, s in enumerate(segs) if s[2] == 'd' and k > 0 and segs[k - 1][2] == 'a']   # P&B -> cor: dupla exposição
T_BOCAS = next((s[0] for s in segs if s[2] == 'bocas'), None)
_hold = {}; _ult_pb = [None]
def frame(t):
    if t >= T_FIM and FIM: return FIM(t - T_FIM)
    for k, (a, b, kind, x) in enumerate(segs):
        if t < b or k == len(segs) - 1: break
    f = int((t - a) * FPS); p = clip01((t - a) / (b - a))
    if kind == 'd': im = warm(push(quadro(k, x), p, 0.035))
    elif kind == 'abre': im = push(pb(quadro(k, x)), p, 0.04)
    elif kind == 'rajada':
        ps = (b - a) / len(x); j = min(len(x) - 1, int((t - a) / ps)); im = warm(quadro_raj(k, j, x[j]))
    elif kind == 'a':
        if isinstance(x, dict):                                          # 'travadinha': segura cada quadro ~0,17 s
            q = quadro(k, x)
            if f % 5 == 0 or k not in _hold: _hold[k] = pb(q)
            im = _hold[k]
        else: im = push(x, p, 0.04)
        im = brilhos(im, t); _ult_pb[0] = im
    else:                                                                # bocas: depois em cima, antes embaixo
        im = Image.new('RGB', (W, H), (10, 10, 10)); im.paste(warm(push(x[0], p, 0.03)), (0, 0)); im.paste(push(x[1], p, 0.03), (0, 962))
    for tv in VOLTAS:                                                    # dupla exposição: o P&B fica de fantasma e some (Rosana)
        if 0 <= t - tv < 0.45 and _ult_pb[0] is not None: im = tela(_ult_pb[0], im, 0.8 * (1 - (t - tv) / 0.45))
    if T_BOCAS is not None and -0.25 <= t - T_BOCAS < 0.3:              # flash laranja quente entrando nas bocas (Rosana)
        d = t - T_BOCAS; im = Image.blend(im, Image.new('RGB', (W, H), (255, 178, 70)), max(0, min(0.85, 0.85 * (1 - abs(d) / 0.3))))
    if t < T0 + 0.15: im = Image.blend(Image.new('RGB', (W, H)), im, clip01((t - T0) / 0.15))
    return np.asarray(im, np.float32)

fol = gerar(frame, T0, END, mus, OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'takes': len(segs),
                  'final': FIN if dfotos else None, 'folha': fol}, ensure_ascii=False))
