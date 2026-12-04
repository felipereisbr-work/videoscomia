#!/usr/bin/env python3
"""Modelo 3 — Reels Momentos.
Bastidores e momentos marcantes do paciente, sem narração conduzindo: pequenas falas de impacto misturadas às cenas,
na batida de uma música emocional (a música abaixa sozinha quando alguém fala).

Uso:
  python3 render.py plano.json saida.mp4 --palavras    # transcreve os vídeos com fala e sai (pra escolher as frases)
  python3 render.py plano.json saida.mp4

plano.json:
{ "musica": "...",
  "cenas": [                                         na ordem; cada cena dura um número de batidas
    {"tipo": "fala", "arquivo": "espelho.mov", "pedacos": [[2.2, 4.1], [12.3, 14.0]]},     frases de impacto (com legenda e som)
    {"tipo": "cena", "arquivo": "bastidor.mov", "inicio": 0.4, "batidas": 2, "pb": true},  bastidor / momento (sem som)
    {"tipo": "cena", "arquivo": "risada.mov", "inicio": 3.0, "batidas": 4, "lenta": true, "som": 0.5},   câmera lenta; som ambiente baixinho
    {"tipo": "boca", "arquivo": "depois.jpg", "batidas": 4},       zoom lento no sorriso (boca inteira)
    {"tipo": "foto", "arquivo": "depois2.jpg", "batidas": 4},
    {"tipo": "virada", "antes": "antes.jpg", "depois": "depois.jpg", "batidas": 5},   antes em tela cheia -> cortina de luz revela o depois (use no lugar do dividido)
    {"tipo": "dividido", "antes": "antes.jpg", "depois": "depois.jpg", "batidas": 4},  (evite: rosto inteiro lado a lado não fica bonito)
    {"tipo": "flash"},                                                flash branco no próximo corte
    {"tipo": "fim", "texto": "HIGH CLINIC", "batidas": 4}            fade para o logo/nome da clínica (ou "logo": "logo.png")
  ],
  "luz": [3, 9],                    índices das cenas que ganham luz vazando
  "correcoes": {"errado": "certo"}
}
"""
import sys, os, json, re
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
from vc import _vf
from PIL import Image, ImageDraw, ImageFilter

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
CENAS = cfg['cenas']; avisos = []
for c in CENAS:                     # medidor de sorriso: cena/boca em vídeo com "inicio": "auto" começa no sorriso mais aberto
    if c['tipo'] in ('cena', 'boca') and c.get('inicio') == 'auto':
        try:
            import rosto as RO; pk = RO.inicio_auto(Pth(c['arquivo']), n=1)
        except Exception: pk = []
        c['inicio'] = pk[0] if pk else 0.3
        if pk: avisos.append(f"{c['arquivo']}: começo automático no sorriso mais aberto ({pk[0]:.1f}s)")
falas = sorted({c['arquivo'] for c in CENAS if c['tipo'] == 'fala'})
cache = os.path.splitext(OUT)[0] + '_palavras.json'
if falas and (not os.path.exists(cache) or '--palavras' in sys.argv):
    import ia
    TR = {a: ia.transcrever_fala(Pth(a)) for a in falas}; json.dump(TR, open(cache, 'w'), ensure_ascii=False)
else: TR = json.load(open(cache)) if falas else {}
if '--palavras' in sys.argv: print(json.dumps({'palavras': TR, 'arquivo': cache}, ensure_ascii=False)); sys.exit()
norm = lambda s: re.sub(r'[^\wà-ú]', '', s.lower())
for lst in TR.values():
    for w in lst:
        for a, b in (cfg.get('correcoes') or {}).items():
            if norm(w['w']) == norm(a): w['w'] = b
for arq_, t_ in cfg.get('tirar_legenda', []):          # palavra errada/gaguejo só na legenda: [arquivo, tempo da palavra]
    for w in TR.get(arq_, []):
        if abs(w['t0'] - t_) < 0.08: w['w'] = ''

# nunca cortar a fala no meio: se o pedaço termina com som (palavra ou risada), estica até o silêncio (no máximo +0,7 s)
if cfg.get('ajustar_fim', True) and falas:
    import ia as _ia
    _EN = {}
    for c in CENAS:
        if c['tipo'] != 'fala': continue
        if c['arquivo'] not in _EN:
            _, e_ = _ia._energia(Pth(c['arquivo'])); db_ = 20 * np.log10(e_ + 1e-9); _EN[c['arquivo']] = (db_, np.percentile(db_, 90))
        db_, ref_ = _EN[c['arquivo']]; novo = []
        for j, (a, b) in enumerate(c['pedacos']):
            lim = c['pedacos'][j + 1][0] if j + 1 < len(c['pedacos']) else b + 0.7
            prox = [w['t0'] for w in TR.get(c['arquivo'], []) if w['t0'] >= b - 0.01]
            if prox: lim = min(lim, prox[0] - 0.03)          # não entra na palavra seguinte (que foi tirada de propósito)
            i = int(b * 50); i1 = int(min(lim, b + 0.7) * 50)
            while i < min(i1, len(db_) - 5) and not np.all(db_[i:i + 5] < ref_ - 20): i += 1
            b2 = min(lim, i / 50 + 0.08)
            if b2 > b + 0.02: avisos.append(f"{c['arquivo']}: fala terminava com som em {b:.2f}s — estiquei até {b2:.2f}s pra não cortar")
            novo.append([a, max(b, b2)])
        c['pedacos'] = novo
m = batidas(cfg['musica']); bt = m['batidas']; BEAT = float(np.median(np.diff(bt))) if len(bt) > 2 else 0.6
T0 = bt[0] if bt else 0.0
SEG = []; t = 0.0; FLASH = []; CAPS = []
for k, c in enumerate(CENAS):
    tp = c['tipo']
    if tp == 'flash': FLASH.append(t); continue
    if tp == 'fala':
        L = sum(e - s for s, e in c['pedacos']); D = np.ceil((L + 0.15) / BEAT) * BEAT
        acc = 0.0
        for s, e in c['pedacos']:
            grp = []
            for w in TR.get(c['arquivo'], []):
                if s - 0.05 <= w['t0'] < e: grp.append((t + acc + max(w['t0'], s) - s, t + acc + min(w['t1'], e) - s, w['w']))
            # frases de até 4 palavras
            g = []
            for x in grp:                                   # blocos de até 3 palavras; pontuação fecha o bloco (como as referências)
                if not x[2].strip(): continue
                g.append(x)
                if len(g) >= 3 or x[2].rstrip()[-1:] in '.,!?':
                    CAPS.append([g[0][0], g[-1][1] + 0.2, ' '.join(y[2] for y in g)]); g = []
            if g: CAPS.append([g[0][0], g[-1][1] + 0.2, ' '.join(y[2] for y in g)])
            acc += e - s
        SEG.append(dict(c, k=k, de=t, ate=t + D, fala=L)); t += D
    elif tp == 'rajada':                                   # sequência rápida de takes/fotos (~0,4 s cada, no ritmo da música)
        if 'passo' not in c: c['passo'] = max(0.25, round(0.4 / BEAT * 4) / 4)
        D = len(c['arquivos']) * c['passo'] * BEAT; SEG.append(dict(c, k=k, de=t, ate=t + D)); t += D
    else:
        D = c.get('batidas', 3) * BEAT; SEG.append(dict(c, k=k, de=t, ate=t + D)); t += D
DUR = t
for i in range(len(CAPS) - 1): CAPS[i][1] = min(CAPS[i][1], CAPS[i + 1][0])
LUZ = [s['de'] for s in SEG if s['k'] in set(cfg.get('luz', []))]

class Leitura:
    def __init__(s, path, speed=1.0): s.path = path; s.p = None; s.nx = None; s.last = None; s.speed = speed; s.vf = _vf(path, (W, H), speed)
    def get(s, t):
        fi = int(round(t * FPS)); n = W * H * 3
        if s.p is None or s.nx != fi:
            if s.p is not None and s.nx is not None and 0 < fi - s.nx <= 4:
                while s.nx < fi: s.p.stdout.read(n); s.nx += 1
            else:
                if s.p: s.p.kill()
                vf, _, cx = s.vf
                s.p = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-ss', f'{fi / FPS * s.speed:.4f}', '-i', s.path, '-filter_complex' if cx else '-vf', vf,
                                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=n * 2); s.nx = fi
        b = s.p.stdout.read(n); s.nx += 1
        if len(b) == n: s.last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        if s.last is None: s.last = np.zeros((H, W, 3), np.uint8)
        return s.last.astype(np.float32)
RD = {}
def vid(path, t, speed=1.0, canal=0):
    k = (path, speed, canal)                       # canal: um segundo leitor do mesmo arquivo (fusão sem ficar pulando)
    if k not in RD:
        while len(RD) >= 3:                        # no máximo 3 vídeos abertos (vídeo 4K pesa: evita estourar a memória)
            k0 = next(iter(RD)); r0 = RD.pop(k0)
            if r0.p: r0.p.kill()
        RD[k] = Leitura(Pth(path), speed)
    else: RD[k] = RD.pop(k)                        # o mais usado vai pro fim da fila
    return RD[k].get(t / speed if speed != 1 else t)
IMG = {}
def foto_cheia(p):
    if p not in IMG:
        im = foto(Pth(p)); r = rosto(im)
        IMG[p] = np.asarray(em_pe(im, W, H) if horizontal(im) else (enquadra(im, r, W, H, 780, 300) if r and r['nota'] >= 3 else ImageOps.fit(im, (W, H), centering=(0.5, 0.45))), np.float32)
    return IMG[p]
def boca_cheia(p):
    k = ('boca', p)
    if k not in IMG:
        im = foto(Pth(p)); r = rosto(im); IMG[k] = np.asarray(boca(im, r, W, H, 0.6) if r else ImageOps.fit(im, (W, H)), np.float32)
    return IMG[k]
def lado(p):
    im = foto(Pth(p)); r = rosto(im)
    return np.asarray(enquadra(im, r, 540, H, 900, 300) if r and r['nota'] >= 3 else ImageOps.fit(im, (540, H)), np.float32)
def zoom(img, z, cx=540, cy=960):
    return cv2.warpAffine(img, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
def pb(f):
    g = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11; g = np.clip((g - 128) * 1.1 + 128, 0, 255); return np.repeat(g[..., None], 3, 2)
def quente(f): f = f * np.array([1.03, 1.0, 0.96], np.float32); return (f - 128) * 1.04 + 130
def leak(f, u):
    if u <= 0 or u >= 1: return f
    a = np.sin(np.pi * u) ** 1.5; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); cx = -200 + 1500 * u; cy = 500 + 500 * u
    g = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 900) ** 2))
    L = cv2.resize(g, (W, H))[..., None] * np.array([255, 140, 60], np.float32); return 255 - (255 - f) * (1 - np.clip(L * a / 255 * 0.8, 0, 1))
FCAP = fonte('Inter', 50, 700); FEND = fonte('PlayfairDisplay', 84, 600)
SPLIT = {}
FACE = {}
def rosto_de(path):
    if path not in FACE:
        r = rosto(clipe(Pth(path), 0.5, 1)[0]); FACE[path] = r
    return FACE[path]

XF = cfg.get('fusao', 0.0)                          # corte seco como as referências; > 0 = fusão suave (s)
def fala_quadro(s, lt):
    acc = 0.0; st = s['pedacos'][-1][1] + (lt - s['fala']); prev = None
    for i_, (a, b) in enumerate(s['pedacos']):
        if lt < acc + (b - a):
            st = a + lt - acc
            if i_ > 0 and lt - acc < 0.25: prev = (s['pedacos'][i_ - 1][1] + lt - acc, (lt - acc) / 0.25)   # pulo dentro da fala: fusão curtinha
            break
        acc += b - a
    f = vid(s['arquivo'], st)
    if prev: f = vid(s['arquivo'], prev[0], canal=1) * (1 - eio(prev[1])) + f * eio(prev[1])
    return f
def cena_quadro(s, t):
    lt = t - s['de']; u = clip01(lt / max(0.1, s['ate'] - s['de'])); tp = s['tipo']
    if tp == 'fala' and s.get('sobre') and lt >= s.get('sobre_a_partir', 0):                    # a voz continua por cima de outra imagem (foto do antes, bastidor...)
        sb = s['sobre']
        if os.path.splitext(sb)[1].lower() in ('.mov', '.mp4', '.m4v'): f = zoom(vid(sb, s.get('sobre_inicio', 0) + lt), 1.0 + 0.04 * u)
        else: f = zoom(foto_cheia(sb), 1.0 + 0.06 * u, 540, 900)
        if s.get('pb'): f = pb(f)
    elif tp == 'fala':
        f = fala_quadro(s, lt); r = rosto_de(s['arquivo']); z0 = s.get('zoom', cfg.get('zoom_fala', 1.0))
        if r and z0 > 1.0: x, y, w, h = r['box']; f = zoom(f, z0 + 0.03 * u, x + w / 2, y + h * 0.8)
        else: f = zoom(f, 1.0 + 0.03 * u)
        if s.get('pb') and not s.get('sobre'): f = pb(f)          # com "sobre", só a imagem de cima fica P&B
    elif tp == 'rajada':
        ps = s['passo'] * BEAT; j = min(len(s['arquivos']) - 1, int(lt / ps)); it = s['arquivos'][j]
        it = it if isinstance(it, dict) else {'arquivo': it}; lj = lt - j * ps
        if os.path.splitext(it['arquivo'])[1].lower() in ('.mov', '.mp4', '.m4v'): f = vid(it['arquivo'], it.get('inicio', 0) + lj)
        else: f = zoom(foto_cheia(it['arquivo']), 1.0 + 0.03 * lj, 540, 900)
        if s.get('pb') or it.get('pb'): f = pb(f)
    elif tp == 'cena':
        sp = 0.5 if s.get('lenta') else 1.0
        f = zoom(vid(s['arquivo'], s.get('inicio', 0) + lt * sp, sp), 1.0 + 0.05 * u)
        if s.get('pb'): f = pb(f)
    elif tp == 'boca': f = zoom(boca_cheia(s['arquivo']), 1.0 + 0.06 * u)
    elif tp == 'foto': f = zoom(foto_cheia(s['arquivo']), 1.0 + 0.04 * u, 540, 900)
    elif tp == 'dividido':
        key = (s['antes'], s['depois'])
        if key not in SPLIT: SPLIT[key] = (lado(s['antes']), lado(s['depois']))
        a_, d_ = SPLIT[key]; al = eio(clip01(lt / 0.35)); f = np.zeros((H, W, 3), np.float32) + 10
        f[:, :540] = a_ * al + f[:, :540] * (1 - al); f[:, 540:] = d_ * al + f[:, 540:] * (1 - al); f[:, 538:542] = np.array([226, 190, 120], np.float32) * al
    elif tp == 'virada':                                 # antes em tela cheia (P&B) -> uma cortina de luz revela o depois em cor
        a_ = pb(foto_cheia(s['antes'])); d_ = foto_cheia(s['depois']); D_ = s['ate'] - s['de']; m0 = D_ * 0.42
        w_ = eio(clip01((lt - m0) / 0.55)); xc = int(W * w_)
        f = zoom(a_, 1.0 + 0.04 * clip01(lt / max(0.1, m0)), 540, 900).copy()
        if xc > 0:
            d2 = zoom(d_, 1.06 - 0.06 * clip01((lt - m0) / max(0.1, D_ - m0)), 540, 900); f[:, :xc] = d2[:, :xc]
            if 0 < w_ < 1:
                xx = np.arange(W, dtype=np.float32); g = np.exp(-((xx - xc) / 26) ** 2)[None, :, None]
                f = f * (1 - 0.8 * g) + np.array([255, 236, 200], np.float32) * 0.8 * g
    elif tp == 'fim':
        f = np.zeros((H, W, 3), np.float32) + 8
        if s.get('logo'):
            im = foto(Pth(s['logo'])); im.thumbnail((640, 640)); L = Image.new('RGB', (W, H), (8, 8, 8)); L.paste(im, ((W - im.width) // 2, (H - im.height) // 2))
            f = np.asarray(L, np.float32) * eio(clip01(lt / 0.8)) + f * (1 - eio(clip01(lt / 0.8)))
        else: f = textos(f, [(s.get('texto', ''), W / 2, H / 2, FEND, (240, 232, 215), eio(clip01(lt / 0.8)), 'mm')])
    return f

def frame(t):
    i = next((k for k, x in enumerate(SEG) if x['de'] <= t < x['ate']), len(SEG) - 1); s = SEG[i]; lt = t - s['de']; tp = s['tipo']
    f = cena_quadro(s, t)
    if XF > 0 and i > 0 and lt < XF and not any(abs(fl - s['de']) < 0.01 for fl in FLASH):
        a = eio(lt / XF); f = cena_quadro(SEG[i - 1], t) * (1 - a) + f * a           # a cena anterior continua e se dissolve na próxima
    pb_agora = s.get('pb') and not (tp == 'fala' and s.get('sobre') and lt < s.get('sobre_a_partir', 0))
    if tp != 'fim' and not pb_agora: f = quente(f)
    for l0 in LUZ: f = leak(f, (t - l0 + 0.2) / 1.1)
    for fl in FLASH:
        v = (t - fl + 0.08) / 0.5
        if 0 < v < 1: a = (1 - v) ** 2 if v > 0.16 else v / 0.16; f = f * (1 - 0.85 * a) + 255 * 0.85 * a
    for a, b, txt in CAPS:
        if a <= t < b:
            L = Image.new('RGBA', (W, 200), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            d.text((W / 2, 100), txt, font=FCAP, fill=(0, 0, 0, 170), anchor='mm', stroke_width=3, stroke_fill=(0, 0, 0, 170)); L = L.filter(ImageFilter.GaussianBlur(4))
            d = ImageDraw.Draw(L); d.text((W / 2, 98), txt, font=FCAP, fill=(255, 255, 255, 255), anchor='mm', stroke_width=1, stroke_fill=(40, 40, 40, 200))
            Lr = np.asarray(L, np.float32); al = Lr[..., 3:4] / 255; y = cfg.get('legenda_y', 1545) - 100; f[y:y + 200] = f[y:y + 200] * (1 - al) + Lr[..., :3] * al; break
    return f * clip01(t / 0.12) * (1 - 0.9 * clip01((t - (DUR - 0.7)) / 0.7))

def audio(path):
    SR = 48000; n = int(DUR * SR); voz = np.zeros(n, np.float32); duck = np.ones(n, np.float32); fd = int(0.015 * SR); C = {}
    def wav(p, extra=()):
        if p not in C:
            C[p] = np.frombuffer(subprocess.run([FF, '-nostdin', '-v', 'error', '-i', Pth(p), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)
        return C[p]
    for s in SEG:
        if s['tipo'] == 'fala':
            x = wav(s['arquivo']); acc = 0.0
            for a, b in s['pedacos']:
                seg = x[int(a * SR):int(b * SR)].copy(); r = np.linspace(0, 1, fd); seg[:fd] *= r; seg[-fd:] *= r[::-1]
                o = int((s['de'] + acc) * SR); voz[o:o + len(seg)] += seg[:max(0, n - o)]; acc += b - a
            duck[int(s['de'] * SR):int((s['de'] + s['fala']) * SR)] = 0.28
        elif s['tipo'] == 'cena' and s.get('som') and not s.get('lenta'):
            x = wav(s['arquivo']); seg = x[int(s.get('inicio', 0) * SR):int((s.get('inicio', 0) + s['ate'] - s['de']) * SR)].copy() * s['som']
            r = np.linspace(0, 1, min(len(seg) // 2, int(0.2 * SR))); seg[:len(r)] *= r; seg[len(seg) - len(r):] *= r[::-1]
            o = int(s['de'] * SR); voz[o:o + len(seg)] += seg[:max(0, n - o)]; duck[o:o + len(seg)] = np.minimum(duck[o:o + len(seg)], 0.6)
    if np.any(voz): voz *= 0.55 / max(1e-6, np.percentile(np.abs(voz[voz != 0]), 99.5))
    k = int(0.25 * SR); duck = np.convolve(duck, np.ones(k) / k, mode='same')
    mus = np.frombuffer(subprocess.run([FF, '-nostdin', '-v', 'error', '-ss', f'{T0:.3f}', '-i', cfg['musica'], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).copy()
    if len(mus) < n: mus = np.pad(mus, (0, n - len(mus)))
    mus = mus[:n] * 0.42 * duck; e = int(1.8 * SR); mus[-e:] *= np.linspace(1, 0, e) ** 1.5
    mix = np.tanh((voz + mus) * 1.3) / np.tanh(1.3) * 0.92
    open(path, 'wb').write(mix.astype(np.float32).tobytes()); return SR

wavp = os.path.splitext(OUT)[0] + '_audio.f32'; SR = audio(wavp)
enc = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wavp, '-map', '0:v', '-map', '1:a', '-af', 'loudnorm=I=-14:TP=-1',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(DUR * FPS)): enc.stdin.write(np.clip(frame(i / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wavp)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(DUR, 2), 'bpm': round(m['bpm'], 1), 'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg', 18)}, ensure_ascii=False))
