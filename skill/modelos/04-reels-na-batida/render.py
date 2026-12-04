#!/usr/bin/env python3
"""Modelo 4 — Reels na Batida.
Fotos (e vídeos, se tiver) do antes e depois do mesmo paciente, cortando na batida da música.

Uso:  python3 render.py material.json saida.mp4
material.json:
{
  "antes_frente":  "foto do antes, de frente, sorrindo",          (obrigatório)
  "depois_frente": "foto do depois, de frente, sorrindo",         (obrigatório)
  "antes_lado":    "antes 3/4 ou de lado",                          (opcional)
  "depois_lado":   "depois 3/4 ou de lado",                         (opcional)
  "antes_boca":    "close só da boca, antes",                       (opcional)
  "depois_boca":   "close só da boca, depois",                      (opcional)
  "depois_extra":  ["outras fotos do depois (risada, pose)"],       (opcional)
  "depois_video":  {"arquivo": "vídeo do depois sorrindo", "inicio": 2.0},   (opcional; inicio em segundos)
  "bastidores":    [{"arquivo": "vídeo da clínica/bastidor", "inicio": 1.0}], (opcional, até 4; viram P&B)
  "musica":        "caminho da música (de scripts/musica.py)"       (obrigatório)
}
Estrutura (em batidas): montagem do antes 2x2 → bastidores P&B → antes em tela cheia → DROP: depois →
antes|depois lado a lado → poses do depois → boca antes/depois → pisca-pisca → mosaico final.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image, ImageOps

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1]))
P = lambda p: p if os.path.isabs(p) else os.path.join(base, p)

# REGRA: foto horizontal nunca em quadro vertical. Foto deitada é girada (vc.foto). Horizontal de verdade só entra
# em tela dividida (aqui: boca antes em cima / depois embaixo); nos outros lugares é ignorada.
avisos = []
def st(key, path=None):
    path = path or cfg.get(key)
    if not path: return None
    im = foto(P(path)); return (im, rosto(im), horizontal(im))
def vert(s, nome):
    if s and s[2]: avisos.append(f'{nome}: foto horizontal — usada só em tela dividida ou ignorada'); return None
    return s

aF, dF = st('antes_frente'), st('depois_frente')
if not aF or not dF: sys.exit('faltou antes_frente ou depois_frente')
for nome, s in (('antes_frente', aF), ('depois_frente', dF)):
    if s[2]: sys.exit(f'a foto {nome} está na horizontal — peça a mesma foto na VERTICAL (em pé)')
    if s[1] is None: sys.exit(f'não achei o rosto na foto {nome} — precisa ser foto do rosto de frente')
a34, d34 = vert(st('antes_lado'), 'antes_lado'), vert(st('depois_lado'), 'depois_lado')
a34 = a34 if a34 and a34[1] else None; d34 = d34 if d34 and d34[1] else None
aB, dB = st('antes_boca'), st('depois_boca')                # podem ser horizontais: só vão na tela dividida
extras = [s for s in (vert(st(None, p), 'depois_extra') for p in cfg.get('depois_extra', [])) if s and s[1]]

def cell(s): return enquadra(s[0], s[1], 540, 960, 400, 150)
def full(s): return enquadra(s[0], s[1], W, H, 800, 300)
def mboca(s_boca, s_frente, w, h, lr):          # close de boca: usa a foto de boca se tiver, senão recorta da frontal
    if s_boca: return boca(s_boca[0], s_boca[1], w, h, lr)
    return boca(s_frente[0], s_frente[1], w, h, lr)

# ---------------- música e batidas: o DROP da música cai na revelação do depois (batida 14)
m = batidas(cfg['musica']); bt = m['batidas']
N_ANTES, N_DEPOIS = 14, 19
if len(bt) < N_ANTES + N_DEPOIS: sys.exit('música curta demais para o modelo (precisa de ~33 batidas)')
j = melhor_drop(m, N_ANTES, N_DEPOIS)
B = lambda i: bt[j - N_ANTES + i]
T0 = max(0.0, B(0) - 0.08); T_FIM = B(33) if j - N_ANTES + 33 < len(bt) else B(30) + 1.8
END = T_FIM + cfg.get('final_s', 3.4)          # REGRA: termina DEVAGAR na foto ampliada do maior sorriso
beat = B(1) - B(0)

# ---------------- peças
cA_FR = cell(aF); cA_34 = cell(a34) if a34 else pb(cell(aF)).transpose(Image.FLIP_LEFT_RIGHT)
if aB and aB[2]:                                     # boca horizontal num quadro vertical: gira pra ocupar o quadro todo
    cA_M = em_pe(aB[0], 540, 960); avisos.append('antes_boca: foto horizontal girada para ocupar o quadro vertical')
else:
    cA_M = mboca(aB, aF, 540, 960, 0.75)
cD_FR = cell(dF); cD_34 = cell(d34) if d34 else (cell(extras[0]) if extras else cD_FR)

bast = []
for b in cfg.get('bastidores', [])[:4]:
    bast.append(clipe(P(b['arquivo']), b.get('inicio', 0.5), int(6 * beat * FPS) + 30, size=(540, 960), gray=True))
pbs = list(bast)
for extra in [pb(cA_34), pb(cA_M), pb(cA_FR), pb(cA_FR.transpose(Image.FLIP_LEFT_RIGHT))]:   # menos de 4 bastidores: completa com o antes em P&B
    if len(pbs) >= 4: break
    pbs.append(extra)

dv = cfg.get('depois_video')
n_drop = int((B(18) - B(14)) * FPS) + 2
drop = clipe(P(dv['arquivo']), dv.get('inicio', 0.5), n_drop, speed=0.5) if dv else None
poses = []
fotos_dep = [x for x in [d34] + extras if x]
if fotos_dep:                                          # poses com as FOTOS do depois: o vídeo já foi usado no drop (não repetir o momento)
    poses = [full(fotos_dep[k % len(fotos_dep)]) for k in range(2)]
elif dv:
    vi = info(P(dv['arquivo']))['dur']; s0 = dv.get('inicio', 0.5) + (B(18) - B(14)) * 0.5 + 0.3
    for k in range(2):
        ss = s0 + k * 1.2 if s0 + k * 1.2 < vi - 1 else max(0, vi - 1.5 - k)
        poses.append(clipe(P(dv['arquivo']), ss, int(2 * beat * FPS) + 2, speed=0.5))
else:
    ps = [s for s in [d34] + extras + [dF] if s]
    poses = [full(ps[k % len(ps)]) for k in range(2)]

POS = [(0, 0), (540, 0), (0, 960), (540, 960)]
def mosaic(cells):
    c = Image.new('RGB', (W, H), (0, 0, 0))
    for k, im in enumerate(cells):
        if im is not None: c.paste(im, POS[k])
    return c
pick = lambda x, f: x[min(f, len(x) - 1)] if isinstance(x, list) else x

segs = []
def seg(a, b, fn): segs.append((a, b, fn))
# 1) TELA INICIAL (regra do Felipe): antes em foto + depois em foto + VÍDEO da paciente (se emocionando, no espelho,
#    sorrindo, caras e bocas) + boca do antes em pé. Sem vídeo: só fotos (outra foto do depois no lugar).
av = cfg.get('abertura_video')
cD_FR0 = cell(dF)
fotos_dep0 = [x for x in [d34] + extras if x]
if av:
    emo = clipe(P(av['arquivo']), av.get('inicio', 0.5), int(9 * beat * FPS) + 10, speed=av.get('vel', 1.0), size=(540, 960))
    zz = av.get('zoom', 1.0)                         # aproxima na paciente: "zoom": 1.6, "centro": [x, y] (0 a 1 no quadro)
    if zz > 1:
        cx, cy = av.get('centro', [0.5, 0.45]); w2, h2 = 540 / zz, 960 / zz
        l = min(max(0, cx * 540 - w2 / 2), 540 - w2); t_ = min(max(0, cy * 960 - h2 / 2), 960 - h2)
        emo = [im.crop((int(l), int(t_), int(l + w2), int(t_ + h2))).resize((540, 960), Image.LANCZOS) for im in emo]
else:
    emo = cell(fotos_dep0[0]) if fotos_dep0 else cD_FR0.transpose(Image.FLIP_LEFT_RIGHT)
ABRE = [cA_FR, cD_FR0, emo, cA_M]; ENT = [B(0), B(2), B(4), B(6)]
def abertura(t, so=None):
    cs = []
    for i in range(4):
        if t < ENT[i] or (so is not None and i not in so): cs.append(None); continue
        im = ABRE[i]; idade = t - ENT[i]
        if isinstance(im, list): im = im[min(int(idade * FPS), len(im) - 1)]
        cs.append(pop(im, idade))
    return cs
seg(B(0), B(8), lambda f, p: mosaic(abertura(B(0) + f / FPS)))
# 2) bastidores P&B entrando um por batida por cima da tela inicial (o vídeo continua rodando até ser coberto)
ORD = [0, 1, 3, 2]                                   # o vídeo da paciente é o último a ser coberto
for k in range(4):
    a_ = B(8 + k); b_ = B(9 + k) if k < 3 else B(12)
    def fn(f, p, k=k, a_=a_):
        cs = abertura(a_ + f / FPS)
        for j in range(k + 1): cs[ORD[j]] = pick(pbs[j % len(pbs)], f + 10)
        return mosaic(cs)
    seg(a_, b_, fn)
# 3) antes em tela cheia, zoom lento até o drop
fA = full(aF); seg(B(12), B(14), lambda f, p: push(fA, p, 0.06))
# 4) DROP: depois em tela cheia (vídeo em câmera lenta ou foto com zoom)
fD = full(dF)
seg(B(14), B(18), (lambda f, p: push(drop[f], p, 0.03)) if drop else (lambda f, p: push(fD, p, 0.06)))
# 5) cortina: o antes em tela cheia e uma linha de luz passa revelando o depois (mesmo enquadramento, olhos alinhados)
#    NUNCA rosto inteiro do antes e do depois lado a lado (não fica bonito — regra do Felipe)
fA2 = np.asarray(full(aF), np.float32); fD2 = np.asarray(full(dF), np.float32); XX = np.arange(W, dtype=np.float32)[None, :, None]
def cortina(f, p):
    w_ = min(1.0, max(0.0, (p - 0.3) / 0.4)); w_ = w_ * w_ * (3 - 2 * w_); xc = W * w_
    z = 1 + 0.03 * p; A_ = np.asarray(push(Image.fromarray(fA2.astype(np.uint8)), p, 0.03), np.float32)
    D_ = np.asarray(push(Image.fromarray(fD2.astype(np.uint8)), p, 0.03), np.float32)
    m_ = (XX < xc).astype(np.float32); c = D_ * m_ + A_ * (1 - m_)
    if 0 < w_ < 1: g = np.exp(-((XX - xc) / 24) ** 2); c = c * (1 - 0.8 * g) + np.array([255, 238, 205], np.float32) * 0.8 * g
    return Image.fromarray(np.clip(c, 0, 255).astype(np.uint8))
seg(B(18), B(22), cortina)
# 6) poses do depois, troca a cada 2 batidas
seg(B(22), B(24), lambda f, p: pick(poses[0], f) if isinstance(poses[0], list) else push(poses[0], p, 0.04))
seg(B(24), B(26), lambda f, p: pick(poses[1], f) if isinstance(poses[1], list) else push(poses[1], p, 0.04))
# 7) boca: antes em cima, depois embaixo — boca inteira, com margem
par = aB and dB                                    # fotos de boca só se tiver as duas (antes e depois na mesma escala)
if par and aB[2] and dB[2]:                         # bocas horizontais na mesma escala: preenche a faixa inteira (sem tarja), boca inteira
    mA, mD = ImageOps.fit(aB[0], (1080, 958), centering=(0.5, 0.5)), ImageOps.fit(dB[0], (1080, 958), centering=(0.5, 0.5))
else:
    mA = mboca(aB if par else None, aF, 1080, 958, 1.0); mD = mboca(dB if par else None, dF, 1080, 958, 1.0)
def mouth(f, p):
    c = Image.new('RGB', (W, H), (255, 255, 255)); c.paste(push(mA, p, 0.03), (0, 0)); c.paste(push(mD, p, 0.03), (0, 962)); return c
seg(B(26), B(28), mouth)
# 8) pisca-pisca: uma célula acesa por meia batida
full4 = [cA_FR, cD_FR, cA_34, cD_34]; order = [0, 1, 3, 2, 1, 0, 2, 3]
def flick(f, p):
    k = min(int(p * len(order)), len(order) - 1); cs = [None] * 4; cs[order[k]] = full4[order[k]]; return mosaic(cs)
seg(B(28), B(30), flick)
# 9) mosaico final + fade
dep4 = [cD_FR] + [cell(x) for x in fotos_dep][:3]          # mosaico final só com o depois (sem rosto do antes ao lado do depois)
while len(dep4) < 4: dep4.append(dep4[len(dep4) % max(1, len(dep4))].transpose(Image.FLIP_LEFT_RIGHT))
def pop(im, idade):                                          # quadrinho entra com um pulinho (referências)
    if idade >= 0.12: return im
    z = 1.08 - 0.08 * (idade / 0.12); w_, h_ = im.size; im2 = im.resize((int(w_ * z), int(h_ * z)))
    l, t = (im2.width - w_) // 2, (im2.height - h_) // 2; return im2.crop((l, t, l + w_, t + h_))
# 9) mosaico final do depois montando na meia batida -> cartão do depois por cima (picture-in-picture)
hb = (B(31) - B(30)) / 2; ENT9 = [B(30) + k * hb for k in range(4)]; T_CARD = B(32)
card = full(extras[0] if extras else dF).resize((520, 924))
def final(f, p):
    t = B(30) + f / FPS
    c = mosaic([pop(dep4[k], t - ENT9[k]) if t >= ENT9[k] else None for k in range(4)])
    if t >= T_CARD:
        z = min(1.0, 0.8 + 0.2 * min(1, (t - T_CARD) / 0.15)); cw, ch = int(520 * z), int(924 * z)
        c.paste(card.resize((cw, ch)), ((W - cw) // 2, (H - ch) // 2))
    return c
seg(B(30), T_FIM, final)
# 10) REGRA DO FELIPE: SEMPRE termina na foto AMPLIADA da pessoa com o MAIOR SORRISO, e termina DEVAGAR
def tamanho_sorriso(st_):
    try:
        import ia
        M = ia.malha(np.asarray(st_[0])); Pm = M[0][:, :2]; rosto_w = np.linalg.norm(Pm[454] - Pm[234])
        return (np.linalg.norm(Pm[291] - Pm[61]) + 2.0 * np.linalg.norm(Pm[14] - Pm[13])) / rosto_w
    except Exception: return 0.0
cands = [x for x in [dF, d34] + extras if x]
if cfg.get('final_foto'): cands = [st('final_foto')]
notas_s = [round(tamanho_sorriso(x), 3) for x in cands]; maior = cands[int(np.argmax(notas_s))]
avisos.append(f'final: foto do maior sorriso (notas {notas_s})')
fF = enquadra(maior[0], maior[1], W, H, 800, 250)            # rosto grande na tela, rosto e sorriso inteiros
def fim_lento(f, p):
    t = f / FPS; D = END - T_FIM; u = min(1.0, t / D); e = 1 - (1 - u) ** 2   # zoom bem lento, desacelerando
    im = push(fF, e, 0.10)
    fd = max(0.0, min(1.0, (t - (D - 1.4)) / 1.4))                            # escurece devagar no último 1,4 s
    return Image.blend(im, Image.new('RGB', (W, H)), fd * fd) if fd > 0 else im
seg(T_FIM, END, fim_lento)

dur = END - T0
enc = encoder(OUT, cfg['musica'], T0, dur, fade=1.6)   # música também sai devagar
for i in range(int(round(dur * FPS))):
    t = T0 + i / FPS
    if t < segs[0][0]: im = Image.new('RGB', (W, H))
    else:
        a, b, fn = next((s for s in segs if s[0] <= t < s[1]), segs[-1])
        im = fn(int((t - a) * FPS), min(1, (t - a) / (b - a)))
    enc.stdin.write(im.tobytes())
enc.stdin.close(); enc.wait()
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(dur, 2), 'bpm': round(m['bpm'], 1),
                  'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg')}, ensure_ascii=False))
