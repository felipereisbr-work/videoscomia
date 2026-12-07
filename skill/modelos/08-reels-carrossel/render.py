#!/usr/bin/env python3
"""Modelo 8 — Reels Carrossel.
Esteira de painéis verticais deslizando para a esquerda, sem corte, ocupando a altura toda (1,5 painel na tela).
Resultado (fotos) em cor com leve zoom no sorriso; bastidor (vídeos) em P&B.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "paineis": [ "foto1.jpg", {"arquivo": "bastidor.mov", "inicio": 2.0}, "foto2.jpg", ... ],   (4 a 10 itens, na ordem)
  "boca": {"foto1.jpg": [0.5, 0.6]},     (opcional: centro da boca, se a detecção errar)
  "musica": "..." }
Alternar foto (resultado) e vídeo (bastidor) fica melhor. Fotos verticais; foto horizontal é girada para ocupar o painel.
"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
import subprocess

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
PW = 720; avisos = []
items = [p if isinstance(p, dict) else {'arquivo': p} for p in cfg['paineis']]
if len(items) < 3: sys.exit('o carrossel precisa de pelo menos 3 fotos/vídeos')

def grade_color(f):
    f = f.astype(np.float32); f[..., 0] *= 1.025; f[..., 2] *= 0.975
    return np.clip((f - 128) * 1.04 + 128, 0, 255)
def grade_bw(f):
    g = cv2.cvtColor(np.ascontiguousarray(f), cv2.COLOR_RGB2GRAY).astype(np.float32); g = np.clip((g - 128) * 0.92 + 134, 0, 255)
    return np.clip(np.stack([g * 0.95, g * 1.0, g * 0.965], -1) + np.array([4, 8, 6], np.float32), 0, 255)

PAN = []
for it in items:
    p = Pth(it['arquivo'])
    if eh_video(p):
        PAN.append(dict(tipo='video', path=p, ss=it.get('inicio', 0.5), vel=it.get('vel', 1.0), pb=it.get('pb', True)))   # vídeo: P&B por padrão; "pb": false = cor (sorriso, caras e bocas)
    else:
        im = foto(p)
        if horizontal(im):
            PAN.append(dict(tipo='fixo', img=np.asarray(em_pe(im, PW, H), np.float32), pb=it.get('pb', False))); avisos.append(f'{it["arquivo"]}: foto horizontal girada')
            continue
        r = rosto(im); cx, cy, mw = centro_boca(im, r, (cfg.get('boca') or {}).get(it['arquivo']))
        PAN.append(dict(tipo='foto', img=np.asarray(im), c=(cx, cy), mw=mw, pb=it.get('pb', False)))   # "pb": true = antes em P&B

def photo_panel(pn, u):
    im = pn['img']; s = H / im.shape[0] * (1.06 + 0.06 * u)
    # largura mínima: a boca inteira (com margem) cabe no painel
    s = min(s, PW / (pn['mw'] * 2.0)) if pn['mw'] * 2.0 * s > PW else s
    mx, my = pn['c']; M = np.float32([[s, 0, PW / 2 - mx * s], [0, s, H * 0.56 - my * s]])
    return grade_color(cv2.warpAffine(im, M, (PW, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT))

# REGRA 10: termina DEVAGAR na foto AMPLIADA do MAIOR sorriso (fora da esteira, pra não repetir)
cand_f = list(cfg.get('depois_fotos', [])) or [it['arquivo'] for it in items if not eh_video(Pth(it['arquivo']))]
if cfg.get('final_foto'): cand_f = [cfg['final_foto']]
notas_f = [tamanho_sorriso(foto(Pth(p_))) for p_ in cand_f]; FIN_P = cand_f[int(np.argmax(notas_f))]
_imf = foto(Pth(FIN_P)); FINAL_S = cfg.get('final_s', 3.4); FIM_FN = final_sorriso(_imf, rosto(_imf), FINAL_S)
B, T0, m = grade(cfg['musica'], 4, 8)
beat = B(1) - B(0)
SPEED = PW / min(3.0, max(2.2, 4.5 * beat))      # cada painel atravessa em ~2,2 a 3 s (música lenta não arrasta)
DUR = (len(PAN) * PW - W) / SPEED
DUR = max(8.0, min(DUR, 30.0))
if m['dur'] - T0 - 0.3 - FINAL_S < DUR:                   # música acaba antes: começa mais cedo na música (numa batida)
    T0 = max([b for b in m['batidas'] if b <= max(0.0, m['dur'] - DUR - FINAL_S - 0.3)] or [0.0])
DUR = max(8.0, min(DUR, m['dur'] - T0 - FINAL_S - 0.3)); SPEED = (len(PAN) * PW - W) / DUR   # nunca passa do fim da música
T_FIM = T0 + DUR
T_FIM = min([b for b in m['batidas'] if b >= T_FIM - 0.25] or [T_FIM])   # o final entra na batida
END = T_FIM + FINAL_S
RD = {}
# cada vídeo tem que ter MOVIMENTO do começo ao fim do painel: nunca acabar/repetir (loop) nem ficar parado
VIS_D = (W + PW) / SPEED                                   # quanto tempo cada painel fica visível
for k, pn in enumerate(PAN):
    if pn['tipo'] != 'video': continue
    dv = info(pn['path'])['dur']; precisa = VIS_D * pn['vel']
    if pn['ss'] + precisa > dv - 0.05:
        if dv - 0.05 >= precisa: pn['ss'] = dv - 0.05 - precisa; avisos.append(f"{os.path.basename(pn['path'])}: início puxado para {pn['ss']:.1f}s (o vídeo acabava no meio do painel)")
        else:
            pn['ss'] = 0.0; pn['vel'] = max(0.4, (dv - 0.05) / VIS_D)
            avisos.append(f"{os.path.basename(pn['path'])}: vídeo curto ({dv:.1f}s) — câmera lenta {pn['vel']:.2f} para cobrir o painel")
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-ss', f"{pn['ss']:.2f}", '-t', f'{precisa:.2f}', '-i', pn['path'], '-vf', 'fps=10,scale=54:96,format=gray',
                          '-f', 'rawvideo', '-'], capture_output=True).stdout
    q = np.frombuffer(raw, np.uint8)
    if q.size > 54 * 96 * 3:
        q = q[:q.size // (54 * 96) * 54 * 96].reshape(-1, 96, 54).astype(np.float32); mov = float(np.abs(np.diff(q, axis=0)).mean())
        if mov < 3.5: avisos.append(f"{os.path.basename(pn['path'])} (a partir de {pn['ss']:.1f}s): QUASE SEM MOVIMENTO ({mov:.1f}) — troque por um momento com mais ação")

def frame(t):
    if t >= T_FIM: return FIM_FN(t - T_FIM)
    tt = min(t, T0 + DUR) - T0; f = np.zeros((H, W, 3), np.float32); S = SPEED * tt
    for k, pn in enumerate(PAN):
        x = int(round(k * PW - S))
        if x >= W or x + PW <= 0: continue
        if pn['tipo'] == 'foto':
            t_in = (k * PW - W) / SPEED; t_out = (k * PW + PW) / SPEED
            pan = photo_panel(pn, clip01((tt - t_in) / (t_out - t_in)))
            if pn['pb']: pan = grade_bw(np.clip(pan, 0, 255).astype(np.uint8))
        elif pn['tipo'] == 'fixo':
            pan = grade_bw(pn['img'].astype(np.uint8)) if pn['pb'] else grade_color(pn['img'])
        else:
            if k not in RD: RD[k] = Leitor(pn['path'], pn['ss'], (PW, H), speed=pn['vel'])   # "vel": 0.5 = câmera lenta (abraço inteiro no painel)
            q = RD[k].next(); pan = grade_bw(q) if pn['pb'] else grade_color(q)
        a, b = max(x, 0), min(x + PW, W); f[:, a:b] = pan[:, a - x:b - x]
    return f * clip01(tt / 0.25)

fol = gerar(frame, T0, END, cfg['musica'], OUT, 1.6)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(END - T0, 2), 'final': FIN_P, 'bpm': round(m['bpm'], 1), 'folha': fol}, ensure_ascii=False))
