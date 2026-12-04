#!/usr/bin/env python3
"""Modelo 4 — Na Batida FRAMES (subcategoria do Reels na Batida; a outra é a MOSAICO = render.py).

Padrão das referências "frames" (Ana Carolina, Lethicia, Rosana): tela cheia o tempo todo, um quadro por vez,
alternando P&B (antes / bastidor) e COR (depois), ~2 s cada, corte seco na batida, zoom lento em cada quadro,
pares na MESMA POSE (antes de frente -> depois de frente; boca do antes -> boca do depois).
Final (regra 10): a foto AMPLIADA do maior sorriso, devagar.

Uso:  python3 frames.py material.json saida.mp4
material.json (mesmos campos do render.py do modelo 4):
{ "antes_frente": "...", "depois_frente": "...",            (obrigatório)
  "depois_extra": [...], "depois_lado": "...",                (opcional: fotos do depois)
  "antes_boca": "...", "depois_boca": "...",                  (opcional: closes horizontais da boca, mesma escala)
  "depois_video": {"arquivo": ..., "inicio": s},              (opcional: o depois rindo/sorrindo)
  "bastidores": [{"arquivo": ..., "inicio": s}, ...],         (opcional: vídeos com ação — viram P&B)
  "sequencia": [...],                                         (opcional: monta você mesmo, ver abaixo)
  "musica": "..." }
"sequencia": lista de {"arquivo": ..., "inicio": s, "pb": true/false, "boca": true/false}; se não vier, o script monta:
  bastidor P&B -> depois de frente -> antes de frente P&B -> vídeo do depois -> bastidor P&B -> foto do depois ->
  boca do antes P&B -> boca do depois, cortando o que não couber na música.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
avisos = []

def boca_tela(path):
    """Close da boca em tela cheia (vertical): boca inteira com os dois cantos e margem, centro na boca."""
    im = foto(Pth(path)); a = np.asarray(im)
    try:
        import ia
        M = ia.malha(a); Pm = M[0][:, :2]; c = (Pm[61] + Pm[291] + Pm[0] + Pm[17]) / 4; lw = np.linalg.norm(Pm[291] - Pm[61]) * 1.3
        bw, bh = lw, lw * 16 / 9; x0 = min(max(0, c[0] - bw / 2), im.width - bw); y0 = min(max(0, c[1] - bh * 0.45), im.height - bh)
        return im.transform((W, H), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC)
    except Exception:
        if horizontal(im): return conter(im, W, H)
        r = rosto(im); return boca(im, r, W, H, 1.0) if r else ImageOps.fit(im, (W, H))

def foto_tela(path):
    im = foto(Pth(path)); r = rosto(im)
    if horizontal(im): avisos.append(f'{path}: foto horizontal — girada'); return em_pe(im, W, H)
    return enquadra(im, r, W, H, 800, 300) if r else ImageOps.fit(im, (W, H))

# ---------------- sequência
seq = cfg.get('sequencia')
if not seq:
    bast = cfg.get('bastidores', []); ext = [x for x in [cfg.get('depois_lado')] + cfg.get('depois_extra', []) if x]
    seq = []
    if bast: seq.append(dict(bast[0], pb=True))
    seq.append({'arquivo': cfg['depois_frente']})
    seq.append({'arquivo': cfg['antes_frente'], 'pb': True})
    if cfg.get('depois_video'): seq.append(dict(cfg['depois_video']))
    elif ext: seq.append({'arquivo': ext.pop(0)})
    if len(bast) > 1: seq.append(dict(bast[1], pb=True))
    if ext: seq.append({'arquivo': ext.pop(0)})
    if cfg.get('antes_boca') or cfg.get('depois_boca'):
        seq.append({'arquivo': cfg.get('antes_boca') or cfg['antes_frente'], 'boca': True, 'pb': True})
        seq.append({'arquivo': cfg.get('depois_boca') or cfg['depois_frente'], 'boca': True})

# final (regra 10): maior sorriso entre as fotos do depois, que não seja repetida na sequência
cand = [x for x in [cfg['depois_frente'], cfg.get('depois_lado')] + cfg.get('depois_extra', []) if x]
if cfg.get('final_foto'): cand = [cfg['final_foto']]
notas = [tamanho_sorriso(foto(Pth(p))) for p in cand]; FIN = cand[int(np.argmax(notas))]
seq = [s for s in seq if not (s['arquivo'] == FIN and not s.get('boca'))] or seq
_imf = foto(Pth(FIN)); FINAL_S = cfg.get('final_s', 3.4)

# ---------------- música: cada quadro ~2 s (múltiplo de batida); corta o que não couber
mus = cfg['musica']; m = batidas(mus); bt = list(m['batidas']); dmus = info(mus)['dur']
beat = float(np.median(np.diff(bt))) if len(bt) > 2 else 0.5
nb = max(1, int(round(2.05 / beat)))                                   # batidas por quadro (~2 s)
t0 = bt[0] if bt else 0.0
grid = [t0 + k * nb * beat for k in range(200)]
cab = max(2, int((dmus - t0 - FINAL_S + 0.4) // (nb * beat)))           # quantos quadros cabem antes do final
if len(seq) > cab:
    tira = len(seq) - cab                                               # tira primeiro bastidor extra e fotos soltas, mantém pares
    for k in range(len(seq) - 1, -1, -1):
        if tira and seq[k].get('pb') and not seq[k].get('boca') and seq[k]['arquivo'] != cfg['antes_frente'] and k > 0: seq.pop(k); tira -= 1
    seq = seq[:cab]
    avisos.append(f'música curta: usei {len(seq)} quadros')
PRIMEIRO = 0.75                                                          # o 1º quadro é um pouco mais curto (como nas referências)
cortes = [t0 + PRIMEIRO * nb * beat * 0] + [t0 + (k - (1 - PRIMEIRO)) * nb * beat for k in range(1, len(seq) + 1)]
T_FIM = cortes[-1]; END = T_FIM + FINAL_S; T0 = max(0.0, t0 + (1 - PRIMEIRO) * 0)

# ---------------- peças
pecas = []
for s in seq:
    n = int((cortes[1] - cortes[0] + nb * beat) * FPS) + 8
    if eh_video(s['arquivo']):
        fr = clipe(Pth(s['arquivo']), s.get('inicio', 0.5), n, speed=s.get('vel', 1.0), gray=s.get('pb', False)); pecas.append(('v', fr))
    else:
        im = boca_tela(s['arquivo']) if s.get('boca') else foto_tela(s['arquivo'])
        pecas.append(('f', pb(im) if s.get('pb') else im))
FIM_FN = final_sorriso(_imf, rosto(_imf), FINAL_S)

def frame(t):
    if t >= T_FIM: return FIM_FN(t - T_FIM)
    k = max(0, min(len(pecas) - 1, next((i for i in range(len(pecas)) if cortes[i] <= t < cortes[i + 1]), 0)))
    a, b = cortes[k], cortes[k + 1]; u = clip01((t - a) / (b - a)); tipo, x = pecas[k]
    if tipo == 'v': im = x[min(int((t - a) * FPS), len(x) - 1)]; return np.asarray(push(im, u, 0.03), np.float32)
    return np.asarray(push(x, u, 0.05), np.float32)                     # zoom lento em cada quadro

fol = gerar(frame, cortes[0], END, mus, OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - cortes[0], 2), 'bpm': round(m['bpm'], 1), 'quadros': len(seq),
                  'final': FIN, 'folha': fol}, ensure_ascii=False))
