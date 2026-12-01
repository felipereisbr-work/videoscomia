"""Base comum dos EFEITOS de antes/depois (scanner, polaroid, contagem, zoom na boca...).

Uso dentro do render.py de um efeito:
    from efeito import *            # dá A, D (fotos alinhadas pelos olhos), FIN, B, T0, END, fontes, helpers
    def frame(t): ...
    finalizar(frame)

material.json:
{ "antes_frente": "...", "depois_frente": "...",     (obrigatório: fotos OFICIAIS de frente, verticais)
  "depois_extra": ["..."],                           (opcional: fotos do depois para o final)
  "musica": "..." }
Fotos alinhadas: olhos em y=800, distância entre olhos 380 px, quadro 1080x1920 (boca ~ y 1180).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vc import *
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter

CFG = json.load(open(sys.argv[1])); OUT = sys.argv[2]
_base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(_base, p)
AVISOS = []
GOLD = np.array([226, 190, 120], np.float32); WHITE = (255, 255, 255)

def _alinhada(key):
    if not CFG.get(key): sys.exit(f'faltou a foto {key}')
    im = foto(Pth(CFG[key])); r = rosto(im)
    if horizontal(im): sys.exit(f'a foto {key} está na horizontal — peça a mesma foto na VERTICAL')
    if r is None or r['nota'] < 3: sys.exit(f'não achei o rosto de frente (com os olhos) na foto {key}')
    return enquadra(im, r, W, H, 800, 380, cobrir=False)
A_IMG, D_IMG = _alinhada('antes_frente'), _alinhada('depois_frente')
A, D = np.asarray(A_IMG, np.float32), np.asarray(D_IMG, np.float32)

FIN = []
for p in CFG.get('depois_extra', []):
    im = foto(Pth(p)); r = rosto(im)
    if horizontal(im): FIN.append(np.asarray(em_pe(im, W, H), np.float32)); AVISOS.append(f'{p}: foto horizontal girada')
    elif r: FIN.append(np.asarray(enquadra(im, r, W, H, 760, 300), np.float32))
    else: FIN.append(np.asarray(ImageOps.fit(im, (W, H), centering=(0.5, 0.4)), np.float32))
if not FIN: FIN = [np.asarray(enquadra(D_IMG, rosto(D_IMG) or {'olhos': (540, 800), 'dist': 380, 'nota': 3}, W, H, 760, 300), np.float32)]
while len(FIN) < 2: FIN.append(FIN[0])

def batidas_do_efeito(drop=14, depois=18):
    """Liga a linha do tempo à música: B(i) = batida i; o drop da música cai na batida `drop`."""
    global B, T0, MUS
    B, T0, MUS = grade(CFG['musica'], drop, depois)
    return B, T0
def fim(batida, extra=0.0): return B(int(batida)) + (batida - int(batida)) * (B(int(batida) + 1) - B(int(batida))) + extra

# fontes e textos (mesmos nomes dos scripts originais)
def mfont(sz, wg): return fonte('Montserrat', sz, wg)
fm, fms = fonte('JetBrainsMono', 24, 500), fonte('JetBrainsMono', 20, 500)
fh, fbig, flab = mfont(30, 600), mfont(96, 300), mfont(26, 600)
def texts_on(f, items): return textos(f, items)
clip = clip01

def finalizar(frame, end, fade=0.7):
    def fr(t):
        f = frame(t)
        return np.asarray(f, np.float32) * clip01((end - t) / 0.5) * clip01((t - T0 + 0.01) / 0.15)
    fol = gerar(fr, T0, end, CFG['musica'], OUT, fade)
    print(json.dumps({'avisos': AVISOS, 'video': OUT, 'duracao_s': round(end - T0, 2), 'bpm': round(MUS['bpm'], 1), 'folha': fol}, ensure_ascii=False))
