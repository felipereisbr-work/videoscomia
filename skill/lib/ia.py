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
    m = Model(modelo('ggml-base.bin'), n_threads=max(2, os.cpu_count() or 2), print_progress=False, print_realtime=False,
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
