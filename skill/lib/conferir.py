#!/usr/bin/env python3
"""Conferente automático — roda no FINAL de todo vídeo, antes de entregar.

Uso:  python3 conferir.py video_final.mp4 [plano_ou_material.json]

Faz:
  1. Folhas com um quadro a cada 0,5 s do vídeo INTEIRO (conferir_01.jpg, conferir_02.jpg...) — abra e olhe TODAS.
  2. Travadas: trecho de vídeo parado/congelado (take que acabou antes da hora).
  3. Momento repetido: o mesmo momento (mesmo lugar, mesma roupa, mesma ação) aparecendo em dois pontos separados do vídeo.
  4. P&B demais: quanto do vídeo está em preto e branco (regra: ~20% dos takes).
  5. Fala: transcreve o vídeo pronto e marca vícios ("né", "tipo", "hã"), palavra repetida e final seco.
Devolve JSON com "problemas" (corrigir TODOS e gerar de novo) e "folhas" (olhar todas).
"""
import sys, os, json, subprocess
import numpy as np, cv2
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vc import FF, info

VID = sys.argv[1]; PLANO = json.load(open(sys.argv[2])) if len(sys.argv) > 2 and os.path.exists(sys.argv[2]) else {}
base = os.path.splitext(VID)[0]; dur = info(VID)['dur']; problemas = []; FPS_A = 10

# ------------------------------------------------------------------ quadros do vídeo inteiro (10 por segundo, pequenos)
raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', VID, '-vf', f'fps={FPS_A},scale=108:192', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                     capture_output=True).stdout
Q = np.frombuffer(raw, np.uint8).reshape(-1, 192, 108, 3).astype(np.float32); n = len(Q)

# 1) folhas: um quadro a cada 0,5 s, com o tempo escrito
folhas = []; passo = FPS_A // 2; idx = list(range(0, n, passo)); por = 24
for k in range(0, len(idx), por):
    tiles = []
    for i in idx[k:k + por]:
        im = cv2.resize(Q[i].astype(np.uint8), (180, 320)); im = cv2.cvtColor(im, cv2.COLOR_RGB2BGR)
        cv2.rectangle(im, (0, 0), (70, 22), (0, 0, 0), -1); cv2.putText(im, f'{i / FPS_A:.1f}s', (3, 16), 0, 0.5, (0, 255, 255), 1, cv2.LINE_AA)
        tiles.append(im)
    while len(tiles) % 8: tiles.append(np.zeros_like(tiles[0]))
    folha = np.vstack([np.hstack(tiles[r:r + 8]) for r in range(0, len(tiles), 8)])
    fn = f'{base}_conferir_{len(folhas) + 1:02d}.jpg'; cv2.imwrite(fn, folha, [cv2.IMWRITE_JPEG_QUALITY, 80]); folhas.append(fn)

# 2) travadas e 3) momento repetido — pelo plano (cada take usado, de onde veio e quanto tempo precisa)
base_pl = os.path.dirname(os.path.abspath(sys.argv[2])) if len(sys.argv) > 2 else '.'
Pth = lambda p: p if os.path.isabs(p) else os.path.join(base_pl, p)
eh_vid = lambda p: os.path.splitext(p)[1].lower() in ('.mov', '.mp4', '.m4v', '.avi', '.mkv', '.webm')
VIS = sorted([v for v in PLANO.get('visuais', []) if v.get('arquivo')], key=lambda v: v['de'])
def quadros(f, ini, d_):
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-ss', f'{max(0, ini):.2f}', '-t', f'{max(0.5, d_):.2f}', '-i', f, '-vf', 'fps=2,scale=108:192',
                          '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    a_ = np.frombuffer(raw, np.uint8)
    return a_.reshape(-1, 192, 108, 3) if a_.size else np.zeros((1, 192, 108, 3), np.uint8)
def foto_q(f):
    from vc import foto
    im = np.asarray(foto(f).convert('RGB').resize((108, 192))); return im[None]
sig = []
for v in VIS:
    f = Pth(v['arquivo'])
    if not os.path.exists(f): continue
    if eh_vid(f):
        dv = info(f)['dur']; need = v['ate'] - v['de']; ini = v.get('inicio', 0)
        if ini + need > dv - 0.1 and not v.get('_ok_curto'):
            problemas.append({'tipo': 'take_curto', 'arquivo': v['arquivo'],
                              'msg': f'{v["arquivo"]}: a cena pede {need:.1f}s a partir de {ini:.1f}s, mas o vídeo tem {dv:.1f}s — vai travar/ficar lento no fim. Encurte a cena ou use outro take'})
        ims = quadros(f, ini, min(need, max(0.5, dv - ini)))
    else: ims = foto_q(f)
    hs = []; ly = []
    for im in ims:
        hsv = cv2.cvtColor(im, cv2.COLOR_RGB2HSV); h = cv2.calcHist([hsv], [0, 1], None, [18, 8], [0, 180, 0, 256]); cv2.normalize(h, h); hs.append(h)
        ly.append(cv2.resize(cv2.cvtColor(im, cv2.COLOR_RGB2LAB).astype(np.float32), (6, 10), interpolation=cv2.INTER_AREA).ravel())
    sig.append((v, np.mean(hs, 0), np.array(ly)))
bloco = []; b_ = 0                                            # takes colados um no outro (sem o dentista no meio) = um bloco contínuo
for k, (v, _, _) in enumerate(sig):
    if k and v['de'] - sig[k - 1][0]['ate'] > 0.6: b_ += 1
    bloco.append(b_)
vistos = {}
for k, (v, _, _) in enumerate(sig):
    if v['arquivo'] in vistos: problemas.append({'tipo': 'arquivo_repetido', 'msg': f'{v["arquivo"]} usado mais de uma vez — não repetir cena'})
    vistos[v['arquivo']] = 1
for i in range(len(sig)):
    for j in range(i + 1, len(sig)):
        if bloco[i] == bloco[j] or sig[i][0]['arquivo'] == sig[j][0]['arquivo']: continue
        hc = cv2.compareHist(sig[i][1], sig[j][1], cv2.HISTCMP_CORREL)
        ld = float(np.mean([min(np.abs(a_ - b2).mean() for b2 in sig[j][2]) for a_ in sig[i][2]]))
        if hc >= 0.88 and ld <= 15:
            problemas.append({'tipo': 'momento_repetido', 'arquivos': [sig[i][0]['arquivo'], sig[j][0]['arquivo']],
                              'msg': f'{sig[i][0]["arquivo"]} (fala {sig[i][0]["de"]:.1f}s) e {sig[j][0]["arquivo"]} (fala {sig[j][0]["de"]:.1f}s) parecem o MESMO MOMENTO '
                                     '(mesmo lugar/roupa) em pontos separados do vídeo — olhe as folhas; se for, junte num bloco só, na ordem, ou tire um'})
if not VIS: problemas.append({'tipo': 'aviso', 'msg': 'sem plano com "visuais": confira os momentos repetidos e travadas olhando TODAS as folhas'})

# 4) P&B
sat = np.array([np.abs(q - q.mean(2, keepdims=True)).mean() for q in Q]); pb = float((sat < 4).mean())
if pb > 0.30: problemas.append({'tipo': 'pb_demais', 'msg': f'{pb:.0%} do vídeo em P&B — a regra é ~20% dos takes, a maioria colorida'})

# 5) fala do vídeo pronto
fala = ''
try:
    import ia
    ws = ia.transcrever_fala(VID); fala = ' '.join(w['w'] for w in ws)
    vicios = {'né', 'tipo', 'hã', 'éé', 'ahn', 'hum'}
    for a, b in zip(ws, ws[1:]):
        na, nb = a['w'].lower().strip('.,!?"'), b['w'].lower().strip('.,!?"')
        if na == nb and len(na) > 2: problemas.append({'tipo': 'repeticao', 'em': round(a['t0'], 1), 'msg': f'palavra repetida "{na} {nb}" em {a["t0"]:.1f}s'})
    for w in ws:
        if w['w'].lower().strip('.,!?"') in vicios: problemas.append({'tipo': 'vicio', 'em': round(w['t0'], 1), 'msg': f'"{w["w"]}" em {w["t0"]:.1f}s — tire'})
    if any(k in fala.lower() for k in ('artlist', 'licensing', 'epidemic', 'envato', 'audiojungle')):
        problemas.append({'tipo': 'musica_com_propaganda', 'msg': 'a música tem marca d\'água falada (propaganda/locução) — troque a faixa e avise qual é'})
    if ws and dur - ws[-1]['t1'] < 0.6: problemas.append({'tipo': 'final_seco', 'msg': f'a última palavra termina a {dur - ws[-1]["t1"]:.1f}s do fim — deixe o final respirar (~0,8 s)'})
except Exception as e:
    fala = f'(sem transcrição: {e})'

print(json.dumps({'video': VID, 'duracao_s': round(dur, 1), 'problemas': problemas, 'pb': round(pb, 2), 'fala_do_video_pronto': fala,
                  'folhas': folhas, 'leia': 'Abra e olhe TODAS as folhas (um quadro a cada 0,5 s). Leia a fala inteira. Corrija todos os problemas e gere de novo.'},
                 ensure_ascii=False, indent=1))
