"""VideoClínica IA — funções comuns a todos os modelos.

Fotos: carrega respeitando a rotação do celular (EXIF), acha rosto/olhos e enquadra pelo olhar.
Vídeos: lê qualquer clipe do celular (inclusive HDR/HLG do iPhone) já convertido pra cor normal.
Saída: codifica 1080x1920 30 fps H.264 + AAC, áudio normalizado em -14 LUFS.
"""
import os, json, re, shutil, subprocess
import numpy as np, cv2
from PIL import Image, ImageOps, ImageEnhance

W, H, FPS = 1080, 1920, 30

def _ffmpeg():
    f = shutil.which('ffmpeg')
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()   # setup.py instala se o sistema não tiver ffmpeg
FF = _ffmpeg()
_TEM_ZSCALE = 'zscale' in subprocess.run([FF, '-hide_banner', '-filters'], capture_output=True, text=True).stdout
AQUI = os.path.dirname(os.path.abspath(__file__))
HAAR = os.path.join(AQUI, 'haar')
_face = cv2.CascadeClassifier(os.path.join(HAAR, 'haarcascade_frontalface_default.xml'))
_prof = cv2.CascadeClassifier(os.path.join(HAAR, 'haarcascade_profileface.xml'))
_eye = cv2.CascadeClassifier(os.path.join(HAAR, 'haarcascade_eye.xml'))
_smile = cv2.CascadeClassifier(os.path.join(HAAR, 'haarcascade_smile.xml'))

# ------------------------------------------------------------------ fotos
def foto(path):
    try:
        from pillow_heif import register_heif_opener; register_heif_opener()
    except ImportError:
        pass
    img = ImageOps.exif_transpose(Image.open(path)).convert('RGB')
    if horizontal(img):                                  # foto vertical que veio deitada: gira para o lado com o rosto em pé
        r0 = rosto(img)
        if r0 is None or r0['nota'] < 3:
            cands = [(r0['nota'] if r0 else 0, 0, img)]
            for ang in (90, 270):
                g = img.rotate(ang, expand=True); r = rosto(g)
                if r and r['nota'] >= 3: cands.append((r['nota'], ang, g))   # só gira se achar rosto de verdade (com olhos)
            best = max(cands, key=lambda c: (c[0], c[1] == 0))
            return best[2]
    return img

def em_pe(img, outw, outh):
    """Foto horizontal que precisa ocupar um quadro vertical: gira 90° (fica 'em pé') e preenche o quadro.
    O comprimento da boca vai na altura, então os cantos não são cortados (só sobra/falta acima e abaixo)."""
    return ImageOps.fit(img.rotate(90, expand=True), (outw, outh), Image.LANCZOS, centering=(0.5, 0.5))

def horizontal(img):
    """REGRA: foto horizontal nunca vai em quadro vertical (tela cheia, mosaico). Só pode em tela dividida."""
    return img.width > img.height * 1.05

def rosto(img):
    """Acha o rosto e os olhos. Devolve dict(box=(x,y,w,h), olhos=(cx,cy), dist=distância entre olhos) em pixels da foto,
    ou None se não houver rosto (ex.: foto só da boca)."""
    sc = 900 / max(img.size); small = img.resize((int(img.width * sc), int(img.height * sc)))
    g = cv2.equalizeHist(cv2.cvtColor(np.array(small), cv2.COLOR_RGB2GRAY))
    fs = _face.detectMultiScale(g, 1.08, 6, minSize=(90, 90))
    if len(fs) == 0:
        fs = _prof.detectMultiScale(g, 1.08, 5, minSize=(90, 90))
        if len(fs) == 0: fs = _prof.detectMultiScale(cv2.flip(g, 1), 1.08, 5, minSize=(90, 90)); \
            fs = [(g.shape[1] - x - w, y, w, h) for x, y, w, h in fs]
    if len(fs) == 0: return None
    x, y, w, h = max(fs, key=lambda b: b[2] * b[3])
    roi = g[y:y + int(h * 0.6), x:x + w]
    es = _eye.detectMultiScale(roi, 1.05, 6, minSize=(w // 10, w // 10), maxSize=(w // 3, w // 3))
    es = sorted(es, key=lambda e: e[2] * e[3], reverse=True)[:2]
    if len(es) == 2 and abs((es[0][1] - es[1][1])) < h * 0.12 and abs(es[0][0] - es[1][0]) > w * 0.2:
        c = [(x + ex + ew / 2, y + ey + eh / 2) for ex, ey, ew, eh in es]
        cx, cy = (c[0][0] + c[1][0]) / 2, (c[0][1] + c[1][1]) / 2; d = abs(c[0][0] - c[1][0]); ok = 2
    else:                                                  # sem os 2 olhos: estima pela caixa do rosto
        cx, cy, d = x + w / 2, y + h * 0.40, w * 0.40; ok = 0
    sm = _smile.detectMultiScale(g[y + h // 2:y + h, x:x + w], 1.3, 18, minSize=(w // 5, h // 10))   # sorriso na metade de baixo
    k = 1 / sc
    return dict(box=(x * k, y * k, w * k, h * k), olhos=(cx * k, cy * k), dist=d * k, nota=1 + ok + (1 if len(sm) else 0))

def enquadra(img, r, outw, outh, olho_y, olho_dist, olho_x=None, cobrir=True):
    """Recorta/escala a foto para outw x outh com o meio dos olhos em (olho_x, olho_y) e distância entre olhos = olho_dist.
    cobrir=True: se a foto não alcançar a borda, aproxima e desliza o mínimo necessário para não sobrar faixa preta."""
    s = olho_dist / r['dist']; ox = outw / 2 if olho_x is None else olho_x
    if cobrir: s = max(s, outw / img.width, outh / img.height)
    x0 = r['olhos'][0] - ox / s; y0 = r['olhos'][1] - olho_y / s; bw, bh = outw / s, outh / s
    if cobrir:
        x0 = min(max(x0, 0), img.width - bw); y0 = min(max(y0, 0), img.height - bh)
    return img.transform((outw, outh), Image.EXTENT, (x0, y0, x0 + bw, y0 + bh), Image.BICUBIC, fillcolor=(8, 8, 8))

def boca(img, r, outw, outh, largura_rosto=1.0, desce=0.0):
    """Recorte da boca INTEIRA com margem (cantos nunca cortados).
    Posição pela distância entre os olhos: boca ~1,1x abaixo do meio dos olhos; largura do recorte = 2,4 x largura_rosto x distância."""
    if r is None: return conter(img, outw, outh)          # foto só da boca: mostra inteira, nunca corta os cantos
    (ex, ey), d = r['olhos'], r['dist']
    cx, cy = ex, ey + d * (1.1 + desce)
    cw = 2.4 * d * largura_rosto; ch = cw * outh / outw
    return img.transform((outw, outh), Image.EXTENT, (cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2), Image.BICUBIC, fillcolor=(8, 8, 8))

def conter(img, outw, outh):
    """Encaixa a foto INTEIRA (nada cortado) em outw x outh, com a própria foto desfocada e escurecida no fundo."""
    from PIL import ImageFilter
    bg = ImageOps.fit(img, (outw, outh)).filter(ImageFilter.GaussianBlur(28)); bg = ImageEnhance.Brightness(bg).enhance(0.45)
    fg = img.copy(); fg.thumbnail((outw, outh), Image.LANCZOS)
    bg.paste(fg, ((outw - fg.width) // 2, (outh - fg.height) // 2)); return bg

def pb(im): return ImageEnhance.Contrast(ImageOps.grayscale(im).convert('RGB')).enhance(1.15)

def push(im, p, amt=0.05):
    """zoom lento de 1 até 1+amt (p de 0 a 1)."""
    z = 1 + amt * p; w, h = im.size; cw, ch = w / z, h / z
    return im.crop(((w - cw) / 2, (h - ch) / 2, (w + cw) / 2, (h + ch) / 2)).resize((w, h), Image.BICUBIC)

# ------------------------------------------------------------------ vídeos
def info(path):
    """duração e se é HDR (iPhone), lendo o cabeçalho pelo próprio ffmpeg."""
    e = subprocess.run([FF, '-hide_banner', '-i', path], capture_output=True, text=True).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e)
    dur = int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0
    d = re.search(r'Video: .*?(\d{3,5})x(\d{3,5})', e); w, h = (int(d[1]), int(d[2])) if d else (1080, 1920)
    rot = re.search(r'rotation of (-?[\d.]+)', e)
    if rot and abs(abs(float(rot[1])) - 90) < 1: w, h = h, w
    return dict(dur=dur, hdr=('arib-std-b67' in e or 'smpte2084' in e), w=w, h=h, horizontal=w > h * 1.05)

def clipe(path, ss, n, speed=1.0, size=(W, H), gray=False):
    """n quadros a partir de ss segundos, já em 30 fps, preenchendo size. speed<1 = câmera lenta."""
    vf, i, cx = _vf(path, size, speed)
    ss = max(0.0, min(ss, max(0.0, i['dur'] - 0.5)))
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-ss', str(ss), '-i', path, '-filter_complex' if cx else '-vf', vf,
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)
    if fr.size == 0: raise RuntimeError(f'não consegui ler o vídeo {os.path.basename(path)}')
    fr = fr.reshape(-1, size[1], size[0], 3)
    out = [Image.fromarray(f) for f in fr]
    if gray: out = [pb(o) for o in out]
    while len(out) < n: out.append(out[-1])
    return out

# ------------------------------------------------------------------ música
_BAT = {}
def batidas(path):
    if path in _BAT: return dict(_BAT[path], batidas=list(_BAT[path]['batidas']))
    _BAT[path] = _batidas(path); return dict(_BAT[path], batidas=list(_BAT[path]['batidas']))
def _batidas(path):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True)
    tempo, fr = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(fr, sr=sr); tempo = float(np.atleast_1d(tempo)[0])
    while tempo > 120:          # REGRA: troca de take nunca rápida demais — batida de no mínimo 0,5 s (take de 2 batidas >= 1 s)
        bt = bt[::2]; tempo /= 2
    rms = librosa.feature.rms(y=y)[0]; tr = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
    return dict(bpm=tempo, batidas=[float(b) for b in bt], rms_t=tr, rms=rms, dur=len(y) / sr)

def melhor_drop(m, antes, depois):
    """Índice da batida onde a música mais 'sobe' (o drop), deixando `antes` batidas antes e `depois` batidas depois."""
    bt = np.array(m['batidas']); e = np.interp(bt, m['rms_t'], m['rms'])
    best, bi = -1e9, antes
    for j in range(antes, len(bt) - depois):
        g = e[j:j + 4].mean() - (e[max(0, j - 4):j].mean() if j > 0 else 0)
        if g > best: best, bi = g, j
    return bi

# ------------------------------------------------------------------ saída
def encoder(out, musica, t0, dur, fade=0.6):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    return subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', musica,
                             '-af', f'apad,afade=t=out:st={max(0, dur - fade):.3f}:d={fade},loudnorm=I=-14:TP=-1',   # apad: música curta não corta o vídeo
                             '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                             '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], stdin=subprocess.PIPE)

def folha(video, out, n=12):
    """Folha de conferência: n quadros do vídeo lado a lado (para o Claude olhar antes de entregar)."""
    cap = cv2.VideoCapture(video); tot = int(cap.get(cv2.CAP_PROP_FRAME_COUNT)); ims = []
    for k in range(n):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int(tot * (k + 0.5) / n)); ok, f = cap.read()
        if ok: ims.append(cv2.resize(f, (180, 320)))
    rows = [np.hstack(ims[i:i + 6] + [np.zeros_like(ims[0])] * (6 - len(ims[i:i + 6]))) for i in range(0, len(ims), 6)]
    cv2.imwrite(out, np.vstack(rows)); return out

# ------------------------------------------------------------------ textos
from PIL import ImageDraw, ImageFont
FONTES = os.path.join(os.path.dirname(AQUI), 'fonts')
_fc = {}
def fonte(nome, tam, peso=None):
    """nome: Montserrat, JetBrainsMono, PlayfairDisplay, PlayfairDisplay-Italic, Anton, Bangers, LaBelleAurore, Poppins-Regular, Poppins-Bold, Inter"""
    k = (nome, tam, peso)
    if k not in _fc:
        f = ImageFont.truetype(os.path.join(FONTES, nome + '.ttf'), tam)
        if peso is not None:
            try: f.set_variation_by_axes([peso] if nome != 'Inter' else [14, peso])
            except Exception: pass
        _fc[k] = f
    return _fc[k]

def textos(f, itens):
    """itens: (texto, x, y, fonte, cor, alpha, anchor). f: array float32 HxWx3 ou PIL."""
    pil = isinstance(f, Image.Image); a = np.asarray(f, np.float32) if pil else f
    L = Image.new('RGBA', (a.shape[1], a.shape[0]), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for (s, x, y, ft, col, al, anc) in itens:
        if al > 0: d.text((x, y), s, font=ft, fill=tuple(int(c) for c in col) + (int(255 * min(1, al)),), anchor=anc)
    arr = np.asarray(L, np.float32); m = arr[..., 3:4] / 255; out = a * (1 - m) + arr[..., :3] * m
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)) if pil else out

# ------------------------------------------------------------------ boca
def centro_boca(img, r, manual=None):
    """(cx, cy, largura_da_boca) em pixels. manual = [fx, fy] ou [fx, fy, fw] em frações da foto (o Claude pode passar olhando a foto)."""
    if manual:
        fx, fy = manual[0], manual[1]; fw = manual[2] if len(manual) > 2 else 0.30
        return fx * img.width, fy * img.height, fw * img.width
    if r is None: return img.width / 2, img.height * 0.55, img.width * 0.35
    if r['nota'] >= 3:                                   # rosto de frente com os dois olhos
        (ex, ey), d = r['olhos'], r['dist']; return ex, ey + 1.0 * d, 1.05 * d
    x, y, w, h = r['box']; return x + w / 2, y + h * 0.80, w * 0.50

# ------------------------------------------------------------------ batidas -> linha do tempo
def grade(musica, antes, depois, cauda=0.0, max_bpm=None):
    """Analisa a música e devolve (B, T0, m): B(i) = tempo da batida i, com o drop na batida `antes`.
    max_bpm: para modelos com animação detalhada, usa uma batida sim, outra não quando a música é rápida."""
    m = batidas(musica); bt = m['batidas']
    while max_bpm and m['bpm'] > max_bpm:
        bt = bt[::2]; m['bpm'] /= 2; m['batidas'] = bt
    if len(bt) < antes + depois and m['bpm'] * 2 <= 130:          # música lenta e curta: conta no tempo dobrado (batida ~0,5 s ou mais)
        bt = sorted(bt + [(a + b) / 2 for a, b in zip(bt, bt[1:])]); m['bpm'] *= 2; m['batidas'] = bt
    if len(bt) < antes + depois: raise SystemExit('música curta demais para o modelo — rode musica.py de novo')
    j = melhor_drop(m, antes, depois)
    B = lambda i: bt[j - antes + i] if 0 <= j - antes + i < len(bt) else bt[-1] + (j - antes + i - len(bt) + 1) * (bt[-1] - bt[-2])
    return B, max(0.0, B(0) - 0.08), m

def gerar(frame, t0, end, musica, out, fade=0.6):
    """Renderiza frame(t) -> imagem (PIL ou array) de t0 até end com a música, e devolve o caminho da folha de conferência."""
    dur = end - t0; enc = encoder(out, musica, t0, dur, fade)
    for i in range(int(round(dur * FPS))):
        im = frame(t0 + i / FPS)
        if not isinstance(im, Image.Image): im = Image.fromarray(np.clip(im, 0, 255).astype(np.uint8))
        enc.stdin.write(im.tobytes())
    enc.stdin.close(); enc.wait()
    return folha(out, os.path.splitext(out)[0] + '_folha.jpg')

clip01 = lambda x: max(0.0, min(1.0, x))
P = lambda t, a, b: clip01((t - a) / (b - a)) if b > a else float(t >= a)
eio = lambda u: 4 * u ** 3 if u < .5 else 1 - (-2 * u + 2) ** 3 / 2

def _vf(path, size, speed=1.0):
    """Filtros do ffmpeg: HDR -> cor normal, câmera lenta, e enquadramento.
    Vídeo vertical preenche o quadro. Vídeo HORIZONTAL num quadro vertical aparece inteiro (nada cortado),
    sobre ele mesmo desfocado no fundo."""
    i = info(path); pre = []
    if i['hdr'] and not _TEM_ZSCALE: pre.append('eq=saturation=1.25:contrast=1.08:gamma=0.92')
    elif i['hdr']:
        pre.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
                   'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.12:contrast=1.04')
    pre.append(f'setpts={1 / speed}*PTS,minterpolate=fps={FPS}:mi_mode=blend' if speed != 1 else f'fps={FPS}')
    w, h = size
    if i['horizontal'] and h > w * 1.05:
        g = ','.join(pre) + f',split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=30:2,eq=brightness=-0.18[bg];' \
            f'[b]scale={w}:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=rgb24'
        return g, i, True
    return ','.join(pre + [f'scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}']), i, False

class Leitor:
    """Lê um vídeo quadro a quadro sem carregar tudo na memória (para vídeos longos ou muitos painéis).
    Quando o vídeo acaba, recomeça do início (loop)."""
    def __init__(self, path, ss=0.0, size=(W, H), speed=1.0):
        self.path, self.ss, self.size, self.speed = path, ss, size, speed; self.last = None; self._abre()
    def _abre(self):
        vf, i, cx = _vf(self.path, self.size, self.speed)
        ss = max(0.0, min(self.ss, max(0.0, i['dur'] - 0.5)))
        self.p = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-ss', str(ss), '-i', self.path, '-filter_complex' if cx else '-vf', vf,
                                   '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    def next(self):
        n = self.size[0] * self.size[1] * 3; b = self.p.stdout.read(n)
        if len(b) < n:
            if self.last is None: raise RuntimeError(f'não consegui ler o vídeo {os.path.basename(self.path)}')
            self._abre(); b = self.p.stdout.read(n)
            if len(b) < n: return self.last
        self.last = np.frombuffer(b, np.uint8).reshape(self.size[1], self.size[0], 3); return self.last

def eh_video(path): return os.path.splitext(path)[1].lower() in ('.mov', '.mp4', '.m4v', '.avi', '.mkv', '.webm', '.3gp')

def tamanho_sorriso(img):
    """Quão aberto/largo é o sorriso numa foto (PIL ou array): largura da boca + 2 x abertura, em relação à largura do rosto.
    Regra 10: o vídeo termina na foto ampliada com o MAIOR sorriso. 0 se não achar o rosto."""
    try:
        import ia
        M = ia.malha(np.asarray(img)); Pm = M[0][:, :2]; rw = np.linalg.norm(Pm[454] - Pm[234])
        return float((np.linalg.norm(Pm[291] - Pm[61]) + 2.0 * np.linalg.norm(Pm[14] - Pm[13])) / rw)
    except Exception: return 0.0

def final_sorriso(img, r, D, olho_y=800, olho_dist=250):
    """Regra 10: devolve fn(t_local) -> quadro (array float32) da foto AMPLIADA do maior sorriso, zoom bem lento
    desacelerando e escurecendo devagar no último 1,4 s. D = duração (~3,4 s). Use fade de ~1,6 s na música."""
    base = enquadra(img, r, W, H, olho_y, olho_dist)
    def fn(t):
        u = min(1.0, max(0.0, t / D)); e = 1 - (1 - u) ** 2
        im = np.asarray(push(base, e, 0.10), np.float32)
        fd = max(0.0, min(1.0, (t - (D - 1.4)) / 1.4))
        return im * (1 - fd * fd)
    return fn
