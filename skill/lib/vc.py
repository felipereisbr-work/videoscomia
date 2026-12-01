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

def enquadra(img, r, outw, outh, olho_y, olho_dist, olho_x=None):
    """Recorta/escala a foto para outw x outh com o meio dos olhos em (olho_x, olho_y) e distância entre olhos = olho_dist."""
    s = olho_dist / r['dist']; ox = outw / 2 if olho_x is None else olho_x
    x0 = r['olhos'][0] - ox / s; y0 = r['olhos'][1] - olho_y / s
    return img.transform((outw, outh), Image.EXTENT, (x0, y0, x0 + outw / s, y0 + outh / s), Image.BICUBIC, fillcolor=(8, 8, 8))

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
    return dict(dur=dur, hdr=('arib-std-b67' in e or 'smpte2084' in e))

def clipe(path, ss, n, speed=1.0, size=(W, H), gray=False):
    """n quadros a partir de ss segundos, já em 30 fps, preenchendo size (recorte central). speed<1 = câmera lenta."""
    i = info(path)
    vf = []
    if i['hdr'] and not _TEM_ZSCALE:
        vf.append('eq=saturation=1.25:contrast=1.08:gamma=0.92')
    elif i['hdr']:   # HDR do iPhone -> cor normal (SDR)
        vf.append('zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=hable:desat=0,'
                  'zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=saturation=1.12:contrast=1.04')
    if speed != 1:
        vf.append(f'setpts={1 / speed}*PTS,minterpolate=fps={FPS}:mi_mode=blend')
    else:
        vf.append(f'fps={FPS}')
    vf.append(f'scale={size[0]}:{size[1]}:force_original_aspect_ratio=increase,crop={size[0]}:{size[1]}')
    ss = max(0.0, min(ss, max(0.0, i['dur'] - 0.5)))
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-ss', str(ss), '-i', path, '-vf', ','.join(vf),
                          '-frames:v', str(n), '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
    fr = np.frombuffer(raw, np.uint8)
    if fr.size == 0: raise RuntimeError(f'não consegui ler o vídeo {os.path.basename(path)}')
    fr = fr.reshape(-1, size[1], size[0], 3)
    out = [Image.fromarray(f) for f in fr]
    if gray: out = [pb(o) for o in out]
    while len(out) < n: out.append(out[-1])
    return out

# ------------------------------------------------------------------ música
def batidas(path):
    import librosa
    y, sr = librosa.load(path, sr=22050, mono=True)
    tempo, fr = librosa.beat.beat_track(y=y, sr=sr)
    bt = librosa.frames_to_time(fr, sr=sr); tempo = float(np.atleast_1d(tempo)[0])
    while tempo > 175:                                       # batida dobrada: usa uma sim, outra não
        bt = bt[::2]; tempo /= 2
    rms = librosa.feature.rms(y=y)[0]; tr = librosa.frames_to_time(np.arange(len(rms)), sr=sr)
    return dict(bpm=tempo, batidas=[float(b) for b in bt], rms_t=tr, rms=rms, dur=len(y) / sr)

def melhor_drop(m, antes, depois):
    """Índice da batida onde a música mais 'sobe' (o drop), deixando `antes` batidas antes e `depois` batidas depois."""
    bt = np.array(m['batidas']); e = np.interp(bt, m['rms_t'], m['rms'])
    best, bi = -1e9, antes
    for j in range(antes, len(bt) - depois):
        g = e[j:j + 4].mean() - e[max(0, j - 4):j].mean()
        if g > best: best, bi = g, j
    return bi

# ------------------------------------------------------------------ saída
def encoder(out, musica, t0, dur, fade=0.6):
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    return subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                             '-ss', f'{t0:.3f}', '-t', f'{dur:.3f}', '-i', musica,
                             '-af', f'afade=t=out:st={max(0, dur - fade):.3f}:d={fade},loudnorm=I=-14:TP=-1',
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
