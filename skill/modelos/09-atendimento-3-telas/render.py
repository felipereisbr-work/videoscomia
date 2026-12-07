#!/usr/bin/env python3
"""Modelo 9 — Atendimento 3 Telas.
Abre com 3 telas empilhadas ao mesmo tempo (dentista trabalhando · boca no procedimento · reação do paciente),
corta na batida para o atendimento em sequência (chegada, preparo, procedimento, closes) com fusões rápidas e luz vazando,
e termina num take longo da REAÇÃO do paciente se vendo no espelho, com a voz dele por cima da música; fecha com a assinatura.

Uso:  python3 render.py material.json saida.mp4
material.json:
{ "telas": [ {"arquivo": "dentista_trabalhando.mov", "inicio": 2.0},           (obrigatório: 3 vídeos, de cima para baixo)
             {"arquivo": "boca_procedimento.mov",   "inicio": 1.0},
             {"arquivo": "reacao_espelho.mov",      "inicio": 5.0} ],
  "takes":  [ {"arquivo": "chegada.mov", "inicio": 0.5}, ... ],                (obrigatório: 4 a 10 takes do atendimento, na ordem)
  "reacao": {"arquivo": "reacao_espelho.mov", "inicio": 3.0, "dur": 10, "som": 1.0},   (obrigatório: o paciente se vendo; "inicio": "auto" = pelo sorriso)
  "assinatura": "@dra.renata",                                                 (opcional: aparece pequena no topo e digitada no final)
  "musica": "..." }
Opcionais em cada tela/take: "foco": 0..1 (altura do que importa no quadro: 0 = topo, 1 = pé; padrão = rosto achado sozinho), "lenta": true.
"""
import sys, os, json, math, subprocess, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from PIL import Image, ImageDraw

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
norm = lambda x: x if isinstance(x, dict) else {'arquivo': x}
TELAS = [norm(x) for x in cfg.get('telas', [])]; TAKES = [norm(x) for x in cfg.get('takes', [])]; REA = norm(cfg['reacao']) if cfg.get('reacao') else None
if len(TELAS) != 3: sys.exit('precisa de 3 vídeos em "telas" (de cima para baixo: dentista, boca, reação)')
if len(TAKES) < 2: sys.exit('precisa de pelo menos 2 takes do atendimento em "takes" (o ideal é de 4 a 10)')
if not REA: sys.exit('precisa do vídeo da reação do paciente em "reacao"')
avisos = []; GOLD = (226, 190, 120); ASS = cfg.get('assinatura', '')

# ---------------- reação: começo e duração
ri = info(Pth(REA['arquivo']))
if REA.get('inicio') in (None, 'auto'):
    try:
        import rosto as RO; pk = RO.inicio_auto(Pth(REA['arquivo']), antes=2.0, n=1)
    except Exception: pk = []
    want = float(REA.get('dur', 10))                                  # começa antes do sorriso, sem passar do fim do vídeo
    REA['inicio'] = max(0.0, min(pk[0], ri['dur'] - want - 0.2)) if pk else 0.0
    avisos.append(f"reação: começo automático em {REA['inicio']:.1f}s" if pk else 'reação: não achei o sorriso, comecei do início')
R_DUR = float(min(REA.get('dur', 10), max(3.0, ri['dur'] - REA['inicio'] - 0.2)))

# ---------------- batidas: 3 telas (4 batidas) + takes (2 batidas, ~1 s ou mais cada) -> drop na reação
bpm = batidas(cfg['musica'])['bpm']; bpm = bpm / 2 if bpm > 120 else bpm
lenta = 60 / bpm >= 0.85                                             # música lenta: 1 batida por take já passa de 0,85 s
NT, NB = (3, 1) if lenta else (4, 2); ANTES = NT + NB * len(TAKES)
B, T0, m = grade(cfg['musica'], ANTES, int(R_DUR * bpm / 60) + 6, max_bpm=120)
R0 = B(ANTES); FIM_R = R0 + R_DUR
# REGRA 10: depois da reação, termina DEVAGAR na foto AMPLIADA do MAIOR sorriso ("depois_fotos"); sem fotos, fecha com a assinatura
DFOT = cfg.get('depois_fotos', [])
if DFOT:
    _n = [tamanho_sorriso(foto(Pth(p_))) for p_ in DFOT]; FIN_P = DFOT[int(np.argmax(_n))]; _imf = foto(Pth(FIN_P))
    FIM_FN = final_sorriso(_imf, rosto(_imf), cfg.get('final_s', 3.4)); END = FIM_R + cfg.get('final_s', 3.4)
else:
    FIN_P = None; FIM_FN = None; END = FIM_R + 2.4; avisos.append('sem "depois_fotos": não termina na foto ampliada do maior sorriso (regra 10)')

# ---------------- leitores
def foco_auto(path, ss):
    try:
        im = clipe(path, ss + 0.3, 1)[0]; r = rosto(im)
        if r: x, y, w, h = r['box']; return (y + h * 0.55) / H
    except Exception: pass
    return 0.45
BH = H // 3
class Tela:
    """vídeo recortado numa faixa horizontal (1080 x 640), centrada no que importa."""
    def __init__(self, it):
        p = Pth(it['arquivo']); self.hz = info(p)['horizontal']; sp = 0.5 if it.get('lenta') else 1.0
        if self.hz: self.le = Leitor(p, it.get('inicio', 0.0), (W, BH), sp)               # horizontal: já é faixa, preenche inteira
        else:
            self.le = Leitor(p, it.get('inicio', 0.0), (W, H), sp)
            fy = it.get('foco', None); fy = foco_auto(p, it.get('inicio', 0.0)) if fy is None else fy
            self.y0 = int(np.clip(fy * H - BH / 2, 0, H - BH))
    def next(self):
        f = np.asarray(self.le.next(), np.float32)
        return f if self.hz else f[self.y0:self.y0 + BH]
class Take:
    def __init__(self, it):
        p = Pth(it['arquivo']); sp = 0.5 if it.get('lenta') else 1.0
        if info(p)['horizontal']: avisos.append(f"{it['arquivo']}: take horizontal — aparece inteiro sobre o fundo desfocado (melhor gravar em pé)")
        self.le = Leitor(p, it.get('inicio', 0.0), (W, H), sp)
    def next(self): return np.asarray(self.le.next(), np.float32)
TL = [Tela(x) for x in TELAS]
TK = [None] * len(TAKES)
RL = Leitor(Pth(REA['arquivo']), REA['inicio'], (W, H))

# ---------------- acabamento
F_ASS = fonte('Montserrat', 26, 700); F_FIM = fonte('Montserrat', 58, 700)
def quente(f): return np.clip(f * np.array([1.035, 1.0, 0.94], np.float32) + np.array([6, 3, 0], np.float32), 0, 255)
def luz(f, a, lado=0):
    """luz vazando: mancha dourada/rosada que atravessa a tela."""
    if a <= 0: return f
    yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); cx = W * (0.15 + 0.7 * lado); cy = H * 0.35
    g = np.exp(-(((xx - cx) / (W * 0.55)) ** 2 + ((yy - cy) / (H * 0.45)) ** 2))
    g = cv2.resize(g, (W, H))[..., None] * a
    cor = np.array([255, 214, 160], np.float32) if lado < 0.5 else np.array([235, 190, 230], np.float32)
    return f + (cor - f * 0.55) * g * 0.5
def marca(f, a=0.85):
    return textos(f, [(ASS, W / 2, 62, F_ASS, (255, 255, 255), a, 'mm')]) if ASS else f

prev = {'f': None, 'k': -1}
CUTS = [B(NT + NB * k) for k in range(len(TAKES))] + [R0]
def frame(t):
    if t < B(NT):                                            # 1) as 3 telas ao mesmo tempo
        f = np.zeros((H, W, 3), np.float32)
        for k, tl in enumerate(TL):
            y0 = k * BH; fr = tl.next(); f[y0:y0 + fr.shape[0]] = fr[:min(fr.shape[0], H - y0)]
        for k in (1, 2): f[k * BH - 2:k * BH + 2] = 12
        f = quente(f)
    elif t < R0:                                             # 2) atendimento em sequência
        k = max(i for i in range(len(TAKES)) if t >= CUTS[i])
        if TK[k] is None: TK[k] = Take(TAKES[k])
        f = quente(TK[k].next()); c0 = CUTS[k]
        z = 1 + 0.035 * P(t, c0, CUTS[k + 1])                        # leve aproximação em cada take
        f = cv2.warpAffine(f, np.float32([[z, 0, W / 2 * (1 - z)], [0, z, H / 2 * (1 - z)]]), (W, H), borderMode=cv2.BORDER_REFLECT)
        if prev['f'] is not None and t < c0 + 0.16: f = prev['f'] * (1 - P(t, c0, c0 + 0.16)) + f * P(t, c0, c0 + 0.16)   # fusão rápida
        if k % 3 == 2: f = luz(f, math.sin(math.pi * P(t, c0 - 0.15, c0 + 0.45)), (k // 3) % 2)
        if t >= CUTS[k + 1] - 1.5 / FPS: prev['f'] = f.copy()
    elif t < FIM_R:                                          # 3) reação do paciente (take longo)
        f = quente(np.asarray(RL.next(), np.float32))
        fl = P(t, R0 - 0.08, R0) * (1 - P(t, R0, R0 + 0.5)); f = f * (1 - 0.8 * fl) + 255 * 0.8 * fl
        f = luz(f, 0.4 * math.sin(math.pi * P(t, R0, R0 + 1.2)), 0)
        if FIM_FN is None: f = f * (1 - 0.6 * P(t, FIM_R - 0.5, FIM_R))
    elif FIM_FN is not None:                                 # 4) final lento no maior sorriso (assinatura pequena no topo continua)
        return marca(FIM_FN(t - FIM_R))
    else:                                                    # 4) assinatura digitada no fundo preto
        f = np.zeros((H, W, 3), np.float32)
        if ASS:
            L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); x = W / 2 - F_FIM.getlength(ASS) / 2
            for j, ch in enumerate(ASS):
                a = P(t, FIM_R + 0.25 + j * 0.05, FIM_R + 0.55 + j * 0.05)
                d.text((x, H / 2), ch, font=F_FIM, fill=(255, 255, 255, int(255 * a)), anchor='lm'); x += F_FIM.getlength(ch)
            arr = np.asarray(L, np.float32); al = arr[..., 3:4] / 255; f = f * (1 - al) + arr[..., :3] * al
        return f
    return marca(f)

# ---------------- render (vídeo) + som: música abaixa na reação e entra a voz do paciente
tmp = tempfile.mkdtemp(); VID = os.path.join(tmp, 'v.mp4'); dur = END - T0
enc = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-c:v', 'libx264', '-preset', 'medium', '-crf', '19', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
for i in range(int(round(dur * FPS))): enc.stdin.write(np.clip(frame(T0 + i / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
r0, r1 = R0 - T0, FIM_R - T0; som = float(REA.get('som', 1.0))
tem_audio = subprocess.run([FF, '-v', 'error', '-i', Pth(REA['arquivo']), '-map', '0:a:0', '-t', '0.1', '-f', 'null', '-'], capture_output=True).returncode == 0
ganho = 1.0                                                 # voz do paciente sempre audível: leva a voz a ~-17 dB de média
if tem_audio and som > 0:
    import re as _re
    _vd = subprocess.run([FF, '-nostdin', '-ss', f"{REA['inicio']:.2f}", '-t', f'{R_DUR:.2f}', '-i', Pth(REA['arquivo']), '-af', 'volumedetect', '-vn', '-f', 'null', '-'],
                         capture_output=True, text=True).stderr
    _mm = _re.search(r'mean_volume: (-?[0-9.]+)', _vd)
    if _mm: ganho = float(min(12.0, max(1.0, 10 ** ((-17.0 - float(_mm.group(1))) / 20))))
af = (f"[1:a]atrim={T0:.3f}:{END:.3f},asetpts=N/SR/TB,volume='if(between(t,{r0 + 0.3:.2f},{r1:.2f}),0.18,1)':eval=frame,"
      f"afade=t=out:st={dur - 1.6:.2f}:d=1.6[m]")
if tem_audio and som > 0:
    af += (f";[2:a]atrim={REA['inicio']:.3f}:{REA['inicio'] + R_DUR:.3f},asetpts=N/SR/TB,highpass=f=80,volume={som * ganho:.2f},alimiter=limit=0.9,"
           f"afade=t=in:d=0.3,afade=t=out:st={R_DUR - 0.5:.2f}:d=0.5,adelay={int(r0 * 1000)}:all=1[v];[m][v]amix=inputs=2:normalize=0[mx];[mx]loudnorm=I=-14:TP=-1,apad[a]")
else: af += ';[m]loudnorm=I=-14:TP=-1,apad[a]'
subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', cfg['musica']] + (['-i', Pth(REA['arquivo'])] if tem_audio and som > 0 else []) +
               ['-filter_complex', af, '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], check=True)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(dur, 2), 'bpm': round(m['bpm'], 1), 'reacao_s': [round(r0, 1), round(r1, 1)],
                  'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg')}, ensure_ascii=False))
