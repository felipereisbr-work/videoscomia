"""Modelos de IA que rodam no próprio Claude do aluno (sem internet além do GitHub/PyPI):
- transcrever(video) -> palavras com tempo (Whisper base, whisper.cpp)
- Recorte(...)       -> máscara da pessoa quadro a quadro (U²-Net human seg, onnxruntime)
Os modelos ficam no GitHub (pasta modelos-ia, em partes) e são baixados/juntados uma vez por conversa.
"""
import os, sys, json, hashlib, subprocess, shutil
import numpy as np, cv2

REPO = 'https://github.com/felipereisbr-work/videoscomia'
CACHE = os.environ.get('VIDEOCLINICA_IA', '/tmp/videoclinica_ia')

def _sh(*a, cwd=None): return subprocess.run(a, cwd=cwd, capture_output=True, text=True)

def modelo(nome):
    """Baixa (só as partes daquele modelo), junta e confere. Devolve o caminho do arquivo."""
    os.makedirs(CACHE, exist_ok=True); dst = os.path.join(CACHE, nome)
    if os.path.exists(dst) and os.path.getsize(dst) > 1e6: return dst
    rp = os.path.join(CACHE, 'repo')
    if not os.path.isdir(os.path.join(rp, '.git')):
        r = _sh('git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse', REPO, rp)
        if r.returncode: raise RuntimeError('não consegui baixar os modelos do GitHub: ' + r.stderr[-300:])
        _sh('git', 'sparse-checkout', 'init', '--no-cone', cwd=rp)
        pats = ['/modelos-ia/SHA256SUMS']
    else:
        pats = [l.strip() for l in open(os.path.join(rp, '.git', 'info', 'sparse-checkout')) if l.strip()]
    pats.append(f'/modelos-ia/{nome}.part*'); _sh('git', 'fetch', '-q', '--depth', '1', 'origin', cwd=rp); _sh('git', 'reset', '-q', '--hard', 'FETCH_HEAD', cwd=rp)
    r = _sh('git', 'sparse-checkout', 'set', '--no-cone', *pats, cwd=rp)
    if r.returncode: raise RuntimeError('falha no sparse-checkout: ' + r.stderr[-300:])
    pdir = os.path.join(rp, 'modelos-ia'); parts = sorted(p for p in os.listdir(pdir) if p.startswith(nome + '.part'))
    if not parts: raise RuntimeError(f'modelo {nome} não encontrado no GitHub')
    with open(dst + '.tmp', 'wb') as out:
        for p in parts:
            with open(os.path.join(pdir, p), 'rb') as f: shutil.copyfileobj(f, out)
    esperado = {l.split()[1]: l.split()[0] for l in open(os.path.join(pdir, 'SHA256SUMS')) if l.strip()}.get(nome)
    h = hashlib.sha256(open(dst + '.tmp', 'rb').read()).hexdigest()
    if esperado and h != esperado: raise RuntimeError(f'modelo {nome} veio corrompido — rode de novo')
    os.replace(dst + '.tmp', dst)
    _sh('git', 'sparse-checkout', 'set', '--no-cone', '/modelos-ia/SHA256SUMS', cwd=rp)   # libera espaço (tira as partes)
    return dst

# ------------------------------------------------------------------ transcrição
def transcrever(video, idioma='pt'):
    """Palavras faladas com início/fim em segundos: [{"w": "sorriso", "t0": 1.23, "t1": 1.71}, ...]
    O texto pode ter erros de grafia; o tempo de cada palavra é o que importa. Corrija o texto se precisar."""
    from vc import FF
    wav = os.path.join(CACHE, 'audio_' + hashlib.md5(os.path.abspath(video).encode()).hexdigest()[:8] + '.wav')
    os.makedirs(CACHE, exist_ok=True)
    subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-i', video, '-vn', '-ar', '16000', '-ac', '1', wav], check=True)
    from pywhispercpp.model import Model
    m = Model(modelo(globals().get('_WMODEL', 'ggml-base.bin')), n_threads=max(2, os.cpu_count() or 2), print_progress=False, print_realtime=False,
              language=idioma, token_timestamps=True, max_len=1, split_on_word=True, redirect_whispercpp_logs_to=None)
    out = []
    for s in m.transcribe(wav):
        w = s.text.strip().lstrip('-–').strip()
        if w: out.append({'w': w, 't0': round(s.t0 / 100, 2), 't1': round(s.t1 / 100, 2)})
    return out

# ------------------------------------------------------------------ recorte da pessoa
class Recorte:
    """Máscara da pessoa (0..1) para quadros RGB. Bordas suavizadas; use .mascara(quadro).
    reforco=True: soma um segundo modelo (IS-Net) a cada 3 quadros — pega braço/roupa clara em fundo claro (mais lento)."""
    def __init__(self, reforco=False):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = max(2, os.cpu_count() or 2)
        self.s = ort.InferenceSession(modelo('u2net_human_seg.onnx'), so, providers=['CPUExecutionProvider'])
        self.inp = self.s.get_inputs()[0].name
        self.r = ort.InferenceSession(modelo('isnet-general-use.onnx'), so, providers=['CPUExecutionProvider']) if reforco else None
        self.n = 0; self.ult = None
    def _isnet(self, rgb):
        h, w = rgb.shape[:2]; x = cv2.resize(np.asarray(rgb), (1024, 1024), interpolation=cv2.INTER_AREA).astype(np.float32) / 255 - 0.5
        y = self.r.run(None, {self.r.get_inputs()[0].name: x.transpose(2, 0, 1)[None]})[0][0, 0]
        y = (y - y.min()) / max(1e-6, y.max() - y.min()); return cv2.resize(y, (w, h))
    def mascara(self, rgb, suave=1.5):
        h, w = rgb.shape[:2]
        x = cv2.resize(np.asarray(rgb, np.float32), (320, 320), interpolation=cv2.INTER_AREA) / 255.0
        x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
        y = self.s.run(None, {self.inp: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0, 0]
        y = (y - y.min()) / max(1e-6, y.max() - y.min())
        m = cv2.resize(y, (w, h), interpolation=cv2.INTER_LINEAR)
        m = np.clip((m - 0.35) / 0.3, 0, 1)                       # contraste na borda
        if self.r is not None:
            if self.n % 3 == 0 or self.ult is None: self.ult = np.clip((self._isnet(rgb) - 0.4) / 0.2, 0, 1)
            self.n += 1; m = np.maximum(m, self.ult)
        if suave: m = cv2.GaussianBlur(m, (0, 0), suave)
        return m.astype(np.float32)

if __name__ == '__main__':      # python3 ia.py transcrever video.mov  -> imprime as palavras
    if sys.argv[1] == 'transcrever': print(json.dumps(transcrever(sys.argv[2]), ensure_ascii=False))

# ------------------------------------------------------------------ 3D: profundidade, malha do rosto, recorte em vídeo
def profundidade(rgb):
    """Mapa de profundidade 0..1 (1 = mais perto) da foto, no tamanho da foto. Depth Anything V2 Small."""
    import onnxruntime as ort
    global _DEP
    if '_DEP' not in globals(): _DEP = ort.InferenceSession(modelo('depth_anything_v2_vits.onnx'), providers=['CPUExecutionProvider'])
    h, w = rgb.shape[:2]; x = cv2.resize(np.asarray(rgb, np.float32), (518, 518), interpolation=cv2.INTER_CUBIC) / 255
    x = (x - np.array([0.485, 0.456, 0.406], np.float32)) / np.array([0.229, 0.224, 0.225], np.float32)
    d = _DEP.run(None, {_DEP.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0][0]
    d = (d - d.min()) / max(1e-6, d.max() - d.min()); return cv2.resize(d, (w, h), interpolation=cv2.INTER_CUBIC).astype(np.float32)

def foto3d(rgb, dep, ox=0.0, oy=0.0, zoom=1.0, forca=1.0):
    """Câmera 'entrando' na foto (paralaxe 2,5D). ox/oy em pixels (deslocamento da câmera), zoom aproxima mais o que está perto."""
    h, w = dep.shape; d = cv2.GaussianBlur(dep, (0, 0), 3) * forca
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); cx, cy = w / 2, h / 2
    s = 1 + (zoom - 1) * (0.35 + 0.65 * d)
    mx = cx + (xx - cx) / s - ox * d; my = cy + (yy - cy) / s - oy * d
    return cv2.remap(np.asarray(rgb, np.float32), mx, my, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

def malha(rgb):
    """478 pontos 3D do rosto (x, y em pixels; z relativo) ou None. MediaPipe Face Landmarker.
    Devolve (pontos Nx3, lista de ligações (i, j) da malha, dict de regiões: 'labios', 'olhos', 'contorno')."""
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    global _FM
    if '_FM' not in globals():
        _FM = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=BaseOptions(model_asset_path=modelo('face_landmarker.task')), num_faces=1))
    h, w = rgb.shape[:2]
    r = _FM.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(rgb, np.uint8))))
    if not r.face_landmarks: return None
    P = np.array([[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]], np.float32)
    C = vision.FaceLandmarksConnections
    lig = lambda L: [(c.start, c.end) for c in L]
    return P, lig(C.FACE_LANDMARKS_TESSELATION), {'labios': lig(C.FACE_LANDMARKS_LIPS), 'olhos': lig(C.FACE_LANDMARKS_LEFT_EYE) + lig(C.FACE_LANDMARKS_RIGHT_EYE),
                                                  'contorno': lig(C.FACE_LANDMARKS_FACE_OVAL)}

class RecorteVideo:
    """Recorte da pessoa em VÍDEO, estável quadro a quadro (cabelo e roupa clara bem recortados). Robust Video Matting.
    Use um objeto por vídeo e chame .mascara(quadro) na ordem dos quadros."""
    def __init__(self):
        import onnxruntime as ort
        so = ort.SessionOptions(); so.intra_op_num_threads = max(2, os.cpu_count() or 2)
        self.s = ort.InferenceSession(modelo('rvm_mobilenetv3_fp32.onnx'), so, providers=['CPUExecutionProvider'])
        self.rec = [np.zeros([1, 1, 1, 1], np.float32)] * 4
    def mascara(self, rgb):
        src = (np.asarray(rgb, np.float32) / 255).transpose(2, 0, 1)[None]
        _, pha, *self.rec = self.s.run(None, {'src': src, 'r1i': self.rec[0], 'r2i': self.rec[1], 'r3i': self.rec[2], 'r4i': self.rec[3],
                                              'downsample_ratio': np.array([0.25], np.float32)})
        return pha[0, 0].astype(np.float32)

import atexit
@atexit.register
def _fecha():
    try:
        if '_FM' in globals(): _FM.close()
    except Exception: pass

# ------------------------------------------------------------------ 1) melhorar foto (Real-ESRGAN)
def melhorar_foto(rgb, max_lado=2200, tile=256):
    """Deixa foto escura/granulada/pequena mais nítida (Real-ESRGAN x4) e devolve no tamanho original x2 (até max_lado).
    Fotos grandes são reduzidas antes, então funciona com foto de celular. ~10-40 s por foto."""
    import onnxruntime as ort
    global _ESR
    if '_ESR' not in globals(): _ESR = ort.InferenceSession(modelo('realesr-general-x4v3.onnx'), providers=['CPUExecutionProvider'])
    img = np.asarray(rgb, np.float32) / 255; h, w = img.shape[:2]
    s = min(1.0, (max_lado / 4) / max(h, w)) * 2         # entrada ~1/2 do tamanho final
    s = min(s, 1.0); small = cv2.resize(img, (max(8, int(w * s)), max(8, int(h * s))), interpolation=cv2.INTER_AREA) if s < 1 else img
    sh, sw = small.shape[:2]; out = np.zeros((sh * 4, sw * 4, 3), np.float32); pad = 12
    for y in range(0, sh, tile):
        for x in range(0, sw, tile):
            y0, x0 = max(0, y - pad), max(0, x - pad); y1, x1 = min(sh, y + tile + pad), min(sw, x + tile + pad)
            t = _ESR.run(None, {'input': small[y0:y1, x0:x1].transpose(2, 0, 1)[None].astype(np.float32)})[0][0].transpose(1, 2, 0)
            oy, ox = (y - y0) * 4, (x - x0) * 4; hh, ww = min(tile, sh - y) * 4, min(tile, sw - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = t[oy:oy + hh, ox:ox + ww]
    k = min(2.0, max_lado / max(h, w)); out = cv2.resize(out, (int(w * k), int(h * k)), interpolation=cv2.INTER_AREA)
    return np.clip(out * 255, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ 2) dentes um a um (Segment Anything + malha do rosto)
_UPI = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308]; _LOI = [95, 88, 178, 87, 14, 317, 402, 318, 324]
def dentes_sam(rgb, pontos=21):
    """Contorno REAL de cada dente de cima visível na foto. Devolve lista de máscaras (bool, tamanho da foto), da esquerda p/ direita.
    Usa a malha do rosto para achar a boca e o Segment Anything para recortar dente por dente (~12 s por foto)."""
    import onnxruntime as ort
    global _SE, _SD
    if '_SE' not in globals():
        _SE = ort.InferenceSession(modelo('sam_vit_b-encoder-quant.onnx'), providers=['CPUExecutionProvider'])
        _SD = ort.InferenceSession(modelo('sam_vit_b-decoder-quant.onnx'), providers=['CPUExecutionProvider'])
    img = np.asarray(rgb, np.uint8); H_, W_ = img.shape[:2]; M = malha(img)
    if M is None: return []
    P = M[0][:, :2]; x0, y0 = P[[61, 291, 0, 17]].min(0); x1, y1 = P[[61, 291, 0, 17]].max(0)
    S = int((x1 - x0) * 1.5); bx0, by0 = int((x0 + x1) / 2 - S / 2), int((y0 + y1) / 2 - S / 2)
    crop = cv2.copyMakeBorder(img, S, S, S, S, cv2.BORDER_REFLECT)[by0 + S:by0 + 2 * S, bx0 + S:bx0 + 2 * S]
    x = (cv2.resize(crop, (1024, 1024)).astype(np.float32) - [123.675, 116.28, 103.53]) / [58.395, 57.12, 57.375]
    e = _SE.run(None, {_SE.get_inputs()[0].name: x.transpose(2, 0, 1)[None].astype(np.float32)})[0]; k = 1024 / S
    up, lo = P[_UPI], P[_LOI]; L, R = P[78], P[308]; xs = np.linspace(L[0], R[0], 60)
    upy = np.interp(xs, *zip(*sorted(zip(up[:, 0], up[:, 1])))); loy = np.interp(xs, *zip(*sorted(zip(lo[:, 0], lo[:, 1]))))
    ms = []
    for fx in np.linspace(0.08, 0.92, pontos):
        xx = L[0] + (R[0] - L[0]) * fx; yu = np.interp(xx, xs, upy); yl = np.interp(xx, xs, loy)
        if yl - yu < 4: continue
        yy = yu + (yl - yu) * 0.3
        p = np.array([[[(xx - bx0) * k, (yy - by0) * k], [0, 0]]], np.float32)
        _, iou, lr = _SD.run(None, {'image_embeddings': e, 'point_coords': p, 'point_labels': np.array([[1, -1]], np.float32),
                                    'mask_input': np.zeros((1, 1, 256, 256), np.float32), 'has_mask_input': np.zeros(1, np.float32),
                                    'orig_im_size': np.array([1024, 1024], np.float32)})
        mk = cv2.resize(lr[0][0], (S, S)) > 0
        a = mk.sum()
        if a < 0.002 * S * S or a > 0.05 * S * S or iou[0][0] < 0.6: continue
        cs, _ = cv2.findContours(mk.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea)
        if cv2.contourArea(c) / max(1.0, cv2.contourArea(cv2.convexHull(c))) < 0.85: continue      # forma de dente (sem lábio/gengiva junto)
        if any((mk & m).sum() > 0.4 * min(a, m.sum()) for m in ms): continue
        ms.append(mk)
    out = []
    for mk in ms:                                         # volta para o tamanho da foto
        full = np.zeros((H_, W_), bool); ya, xa = max(0, by0), max(0, bx0); yb, xb = min(H_, by0 + S), min(W_, bx0 + S)
        full[ya:yb, xa:xb] = mk[ya - by0:yb - by0, xa - bx0:xb - bx0]; out.append(full)
    return sorted(out, key=lambda m: np.nonzero(m)[1].mean())

# ------------------------------------------------------------------ 3) câmera lenta suave (fluxo óptico)
def interpolar(a, b, n):
    """n quadros intermediários entre a e b, seguindo o movimento (fluxo óptico DIS do OpenCV) — câmera lenta sem 'fantasma'."""
    ga, gb = (cv2.cvtColor(np.asarray(x, np.uint8), cv2.COLOR_RGB2GRAY) for x in (a, b))
    dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
    fab = dis.calc(ga, gb, None); fba = dis.calc(gb, ga, None)
    h, w = ga.shape; yy, xx = np.mgrid[0:h, 0:w].astype(np.float32); out = []
    for i in range(1, n + 1):
        t = i / (n + 1)
        wa = cv2.remap(np.asarray(a, np.float32), xx - fba[..., 0] * t, yy - fba[..., 1] * t, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        wb = cv2.remap(np.asarray(b, np.float32), xx - fab[..., 0] * (1 - t), yy - fab[..., 1] * (1 - t), cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
        out.append(wa * (1 - t) + wb * t)
    return out

# ------------------------------------------------------------------ 4) voz limpa (RNNoise)
def limpar_voz(video, saida_wav=None):
    """Tira ruído de fundo (ar-condicionado, rua, eco leve) da voz. Devolve o caminho de um .wav limpo."""
    from vc import FF
    saida_wav = saida_wav or os.path.join(CACHE, 'voz_' + hashlib.md5(os.path.abspath(video).encode()).hexdigest()[:8] + '.wav')
    m = modelo('rnnoise-sh.rnnn').replace(':', '\\:')
    subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-i', video, '-vn', '-ac', '1', '-ar', '48000',
                    '-af', f"highpass=f=80,arnndn=m='{m}':mix=0.92,afftdn=nf=-30,loudnorm=I=-16:TP=-1.5", saida_wav], check=True)
    return saida_wav

# ------------------------------------------------------------------ 5) transcrição precisa (Whisper small)
def transcrever_preciso(video, idioma='pt'):
    """Igual a transcrever(), com o Whisper small: erra menos a grafia, ~3x mais lento."""
    global _WMODEL
    _WMODEL = 'ggml-small.bin'
    try: return transcrever(video, idioma)
    finally: _WMODEL = 'ggml-base.bin'


def _energia(video):
    from vc import FF
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', video, '-vn', '-ac', '1', '-ar', '16000', '-f', 's16le', '-'], capture_output=True).stdout
    a = np.frombuffer(raw, np.int16).astype(np.float32) / 32768
    rms = np.sqrt(np.convolve(a ** 2, np.ones(320) / 320, 'same')[::320] + 1e-12)          # 50 valores por segundo
    return a, rms

def trechos_de_fala(video, gap=0.3):
    """[(t0, t1), ...] onde tem voz (pelo volume). Pausas menores que `gap` ficam dentro do trecho."""
    _, rms = _energia(video); thr = max(0.008, float(np.percentile(rms, 20)) * 3); v = rms > thr; out = []; k = 0
    while k < len(v):
        if v[k]:
            j = k
            while j < len(v) and (v[j] or (j + int(gap * 50) < len(v) and v[j:j + int(gap * 50)].any())): j += 1
            if j - k >= 5: out.append((k / 50, j / 50))
            k = j
        k += 1
    return out

def silencio_perto(video, t, raio=0.25, _cache={}):
    """O ponto mais silencioso perto de t (para cortar entre palavras, nunca no meio)."""
    if video not in _cache: _cache[video] = _energia(video)[1]
    rms = _cache[video]; c = int(t * 50); lo, hi = max(0, c - int(raio * 50)), min(len(rms), c + int(raio * 50) + 1)
    return (lo + int(np.argmin(rms[lo:hi]))) / 50 if hi > lo else t

def transcrever_fala(video, idioma='pt', alvo=9.0):
    """Transcrição para EDITAR fala. Corta o áudio em pedaços de ~9 s onde tem voz e transcreve cada um.
    Em áudio longo o Whisper "limpa" gaguejos e frases repetidas e os tempos escorregam; em pedaços curtos que começam
    na voz ele mostra a fala como ela é (ex.: "clique no perfil aqui do meu... então clique no link")."""
    import tempfile, wave
    a, _ = _energia(video); sr = 16000; regs = trechos_de_fala(video); grupos = []
    for r in regs:
        if grupos and r[1] - grupos[-1][0] <= alvo: grupos[-1] = (grupos[-1][0], r[1])
        else: grupos.append(r)
    out = []; tmp = tempfile.mkdtemp()
    for i, (g0, g1) in enumerate(grupos):
        c0, c1 = max(0.0, g0 - 0.12), min(len(a) / sr, g1 + 0.15)
        fn = os.path.join(tmp, f'p{i}.wav'); pcm = (a[int(c0 * sr):int(c1 * sr)] * 32767).astype(np.int16)
        with wave.open(fn, 'wb') as wv: wv.setnchannels(1); wv.setsampwidth(2); wv.setframerate(sr); wv.writeframes(pcm.tobytes())
        for w in transcrever(fn, idioma):
            if w['w'].strip() and not w['w'].startswith('['): out.append({**w, 't0': round(w['t0'] + c0, 3), 't1': round(w['t1'] + c0, 3)})
    return out

# ------------------------------------------------------------------ 6) quem está falando
def falantes(video, n=None):
    """Separa quem fala em cada trecho: [{"t0": s, "t1": s, "falante": 0}, ...]. n = número de pessoas (se souber)."""
    import sherpa_onnx
    from vc import FF
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', video, '-vn', '-ac', '1', '-ar', '16000', '-f', 'f32le', '-'], capture_output=True).stdout
    audio = np.frombuffer(raw, np.float32)
    cfg = sherpa_onnx.OfflineSpeakerDiarizationConfig(
        segmentation=sherpa_onnx.OfflineSpeakerSegmentationModelConfig(
            pyannote=sherpa_onnx.OfflineSpeakerSegmentationPyannoteModelConfig(model=modelo('pyannote-segmentation-3-0.onnx'))),
        embedding=sherpa_onnx.SpeakerEmbeddingExtractorConfig(model=modelo('3dspeaker_speech_campplus_sv_en_voxceleb_16k.onnx')),
        clustering=sherpa_onnx.FastClusteringConfig(num_clusters=n if n else -1, threshold=0.6),
        min_duration_on=0.3, min_duration_off=0.4)
    sd = sherpa_onnx.OfflineSpeakerDiarization(cfg)
    return [{'t0': round(r.start, 2), 't1': round(r.end, 2), 'falante': r.speaker} for r in sd.process(audio).sort_by_start_time()]
