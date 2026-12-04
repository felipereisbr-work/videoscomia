#!/usr/bin/env python3
"""Modelo 5 — Caras e Bocas (refeito com as referências do Felipe: Rayssa, Rosana, Ana Paula).
Vídeos de sorriso, risada e caras e bocas do DEPOIS, em takes LONGOS e elegantes (~2 a 3 s), close da boca em vídeo,
um respiro do ANTES em P&B com "travadinha", flash quente na volta pra cor, as BOCAS antes/depois uma em cima da outra
e o final devagar na foto ampliada do maior sorriso (regra 10). Corte na batida, sem texto.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "depois_videos": [{"arquivo": "d.mov", "inicio": 17.3}, ...],   (obrigatório: 2 a 5 momentos DIFERENTES do depois — rindo, sorrindo, olhando pro lado)
  "depois_boca_video": {"arquivo": "d.mov", "inicio": 10.0},       (recomendado: momento com a boca bem aberta — vira close da boca em vídeo)
  "antes": [{"arquivo": "a.mov", "inicio": 5.0}, "antes.jpg"],      (obrigatório: vídeo ou foto do antes — vira P&B com travadinha)
  "antes_boca": "antes_boca.mov",                                    (recomendado: close da boca do antes — vídeo de preferência, vira P&B)
  "bocas_antes": "antes_boca.jpg",                                   (opcional: foto da boca do antes para a comparação; sem ela usa antes_boca)
  "depois_fotos": ["d1.jpg", "d2.jpg"],                              (recomendado: fotos REAIS do depois — a do maior sorriso fecha o vídeo)
  "musica": "..." }
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image, ImageFilter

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

# ---------------- plano (em batidas; ~2,3 s por take, como as referências)
mus = cfg['musica']; bpm = batidas(mus)['bpm']; bpm = bpm / 2 if bpm > 130 else bpm; beat = 60 / bpm
nb = max(2, int(round(2.3 / beat))); nb2 = max(1, int(round(1.6 / beat)))
PL = [('d', 0, nb)]
if cfg.get('depois_boca_video'): PL.append(('dboca', None, nb))
PL.append(('a', 0, nb2))
if cfg.get('antes_boca') or len(AV) > 1: PL.append(('aboca' if cfg.get('antes_boca') else 'a', 1, nb2))
for k in range(1, len(DV)): PL.append(('d', k, nb))
dfotos = cfg.get('depois_fotos', [])
if cfg.get('antes_boca') and (dfotos or cfg.get('depois_boca_video')): PL.append(('bocas', None, nb + nb2))
B, T0, m = grade(mus, 0, sum(p[2] for p in PL) + 1, max_bpm=130)

# ---------------- peças (vídeos lidos quadro a quadro, sem carregar tudo na memória)
segs = []; i = 0
for kind, idx, n in PL:
    a, b = B(i), B(i + n)
    if kind == 'd':
        it = DV[idx]; segs.append((a, b, 'd', dict(path=Pth(it['arquivo']), ss=it['inicio'], vel=it.get('vel', 1.0))))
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

def warm(im):
    a = np.asarray(im, np.float32) / 255; a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1); a[..., 0] *= 1.03; a[..., 2] *= 0.97
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
T_VOLTA = next((s[0] for k, s in enumerate(segs) if s[2] == 'd' and k > 0 and segs[k - 1][2] == 'a'), None)
_hold = {}
def frame(t):
    if t >= T_FIM and FIM: return FIM(t - T_FIM)
    for k, (a, b, kind, x) in enumerate(segs):
        if t < b or k == len(segs) - 1: break
    f = int((t - a) * FPS); p = clip01((t - a) / (b - a))
    if kind == 'd': im = warm(push(quadro(k, x), p, 0.035))
    elif kind == 'a':
        if isinstance(x, dict):                                          # 'travadinha': segura cada quadro ~0,17 s
            q = quadro(k, x)
            if f % 5 == 0 or k not in _hold: _hold[k] = pb(q)
            im = _hold[k]
        else: im = push(x, p, 0.04)
    else:                                                                # bocas: depois em cima, antes embaixo
        im = Image.new('RGB', (W, H), (10, 10, 10)); im.paste(warm(push(x[0], p, 0.03)), (0, 0)); im.paste(push(x[1], p, 0.03), (0, 962))
    if T_VOLTA is not None and -0.07 <= t - T_VOLTA < 0.35:              # flash quente na volta pra cor
        d = t - T_VOLTA; im = Image.blend(im, Image.new('RGB', (W, H), (255, 236, 205)), max(0, min(1, 1 - abs(d + 0.07) / 0.42)))
    if t < T0 + 0.15: im = Image.blend(Image.new('RGB', (W, H)), im, clip01((t - T0) / 0.15))
    return np.asarray(im, np.float32)

fol = gerar(frame, T0, END, mus, OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'bpm': round(m['bpm'], 1), 'takes': len(segs),
                  'final': FIN if dfotos else None, 'folha': fol}, ensure_ascii=False))
