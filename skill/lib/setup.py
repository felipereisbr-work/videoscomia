#!/usr/bin/env python3
"""Prepara o ambiente do Claude para os modelos VideoClínica IA (roda uma vez por conversa, ~1 min).
Instala só o que faltar: librosa (batidas), opencv (rosto), pillow-heif (fotos HEIC do iPhone), ffmpeg (se o sistema não tiver)."""
import importlib, shutil, subprocess, sys

PIP = [sys.executable, '-m', 'pip', 'install', '-q', '--disable-pip-version-check']
def pip(*pk):
    r = subprocess.run(PIP + list(pk), capture_output=True, text=True)
    if r.returncode:   # alguns ambientes pedem esta flag
        r = subprocess.run(PIP + ['--break-system-packages'] + list(pk), capture_output=True, text=True)
    return r.returncode == 0

need = {'librosa': 'librosa', 'cv2': 'opencv-python-headless', 'pillow_heif': 'pillow-heif', 'PIL': 'pillow', 'numpy': 'numpy'}
if '--fala' in sys.argv:          # modelos/efeitos com o dentista falando: transcrição + recorte da pessoa
    need.update({'pywhispercpp': 'pywhispercpp', 'onnxruntime': 'onnxruntime', 'mediapipe': 'mediapipe'})   # mediapipe: órbita 3D segue a cabeça e a mão
if '--3d' in sys.argv:            # foto 3D, malha/rosto 3D, dentes reais (scanners, zoom, planejamento), medidor de sorriso
    need.update({'onnxruntime': 'onnxruntime', 'mediapipe': 'mediapipe'})
if '--extras' in sys.argv:        # melhorar foto, dentes um a um, quem fala
    need.update({'onnxruntime': 'onnxruntime', 'mediapipe': 'mediapipe', 'sherpa_onnx': 'sherpa-onnx', 'pywhispercpp': 'pywhispercpp'})
falta = []
for mod, pk in need.items():
    try: importlib.import_module(mod)
    except Exception: falta.append(pk)
if 'opencv-python-headless' in falta: falta[falta.index('opencv-python-headless')] = 'opencv-python-headless<5'
if falta: pip(*falta)
try:                                   # OpenCV 5 tirou o detector de rosto clássico: garante a versão 4
    import cv2
    if not hasattr(cv2, 'CascadeClassifier'): raise ImportError
except Exception:
    pip('--force-reinstall', '--no-deps', 'opencv-python-headless<5')
if not shutil.which('ffmpeg'):
    pip('imageio-ffmpeg')

ok = []
chk = subprocess.run([sys.executable, '-c', 'import numpy, PIL, librosa, cv2; assert hasattr(cv2, "CascadeClassifier"); print(cv2.__version__)'],
                     capture_output=True, text=True)
if chk.returncode: print('ERRO na preparação:', chk.stderr.strip()[-400:]); sys.exit(1)
ff = shutil.which('ffmpeg')
if not ff:
    import imageio_ffmpeg; ff = imageio_ffmpeg.get_ffmpeg_exe()
print('ok — ambiente pronto', '(ffmpeg:', ff + ')')
