"""Rosto, mãos e sorriso em 3D — tudo roda no Claude do aluno (MediaPipe + Segment Anything, licenças livres).

  Rastreador()             acompanha rosto (478 pontos 3D + expressões) e mãos quadro a quadro num vídeo
  sorriso(expr)            nota 0..1 do sorriso a partir das expressões
  melhor_sorriso(video)    momentos do vídeo com o sorriso mais aberto (para escolher o 'inicio' sozinho)
  guias(P)                 medidas faciais reais: pupilas, linha média, comissuras, terços, arco do sorriso
  labios(P)                contorno de fora e de dentro dos lábios
  card_sorriso(path)       card quadrado padronizado: sorriso no centro, foto melhorada se for ruim
  Rosto3D(img)             rosto em 3D a partir de UMA foto: gira, ilumina, mostra a malha
  cabelo(img)              máscara fina do cabelo
"""
import os, numpy as np, cv2
from ia import modelo

# ------------------------------------------------------------------ rastreio (vídeo)
class Rastreador:
    """r = Rastreador(); for cada quadro: d = r.quadro(rgb, t_ms) -> {'rosto': P (478x3) ou None, 'expr': {nome: 0..1}, 'maos': [21x3, ...]}"""
    def __init__(self, maos=True, rosto=True):
        import mediapipe as mp
        from mediapipe.tasks.python import vision, BaseOptions
        self.mp = mp; self.fl = self.hl = None; self.last_t = -1
        if rosto:
            self.fl = vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=modelo('face_landmarker.task')), running_mode=vision.RunningMode.VIDEO,
                num_faces=1, output_face_blendshapes=True))
        if maos:
            self.hl = vision.HandLandmarker.create_from_options(vision.HandLandmarkerOptions(
                base_options=BaseOptions(model_asset_path=modelo('hand_landmarker.task')), running_mode=vision.RunningMode.VIDEO, num_hands=2))
        self.Pf = None
        import atexit; atexit.register(self.fechar)
    def quadro(self, rgb, t_ms):
        t_ms = int(max(t_ms, self.last_t + 1)); self.last_t = t_ms
        h, w = rgb.shape[:2]; im = self.mp.Image(image_format=self.mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(rgb, np.uint8)))
        out = {'rosto': None, 'expr': {}, 'maos': []}
        if self.fl:
            r = self.fl.detect_for_video(im, t_ms)
            if r.face_landmarks:
                P = np.array([[p.x * w, p.y * h, p.z * w] for p in r.face_landmarks[0]], np.float32)
                self.Pf = P if self.Pf is None else self.Pf * 0.45 + P * 0.55          # suaviza o tremido
                out['rosto'] = self.Pf
                if r.face_blendshapes: out['expr'] = {b.category_name: b.score for b in r.face_blendshapes[0]}
        if self.hl:
            r = self.hl.detect_for_video(im, t_ms)
            out['maos'] = [np.array([[p.x * w, p.y * h, p.z * w] for p in hd], np.float32) for hd in r.hand_landmarks]
        return out
    def fechar(self):
        for x in (self.fl, self.hl):
            if x is None: continue
            try: x.close()
            except Exception: pass
            try: x.close = lambda: None                    # não tenta fechar de novo na saída do Python
            except Exception: pass
        self.fl = self.hl = None

def sorriso(expr):
    if not expr: return 0.0
    s = (expr.get('mouthSmileLeft', 0) + expr.get('mouthSmileRight', 0)) / 2
    return float(np.clip(0.75 * s + 0.25 * min(1, expr.get('jawOpen', 0) * 2.5) * s, 0, 1))

def medidor(video, fps=5):
    """Nota do sorriso ao longo do vídeo: [(segundo, nota 0..1), ...] — 5 leituras por segundo."""
    import subprocess
    from vc import FF, info, _vf
    inf = info(video); w, h = (360, 640) if not inf.get('horizontal') else (640, 360)
    raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', video, '-vf', f'fps={fps},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'],
                         capture_output=True).stdout
    n = len(raw) // (w * h * 3); r = Rastreador(maos=False); out = []
    for k in range(n):
        f = np.frombuffer(raw, np.uint8, w * h * 3, k * w * h * 3).reshape(h, w, 3)
        out.append((round(k / fps, 2), round(sorriso(r.quadro(f, k * 1000 / fps)['expr']), 3)))
    r.fechar(); return out

def melhor_sorriso(video, n=3, dur_min=1.2, minimo=0.3):
    """Os n momentos (segundos) com o sorriso mais aberto, separados por pelo menos dur_min. [{'t', 'sorriso'}] do maior para o menor."""
    notas = medidor(video); sm = np.convolve([s for _, s in notas], np.ones(3) / 3, 'same') if notas else []
    ordem = sorted(range(len(notas)), key=lambda k: -sm[k]); out = []
    for k in ordem:
        if sm[k] < minimo: break
        t = notas[k][0]
        if all(abs(t - o['t']) >= dur_min for o in out): out.append({'t': t, 'sorriso': round(float(sm[k]), 2)})
        if len(out) >= n: break
    return out

def inicio_auto(video, antes=0.4, n=3):
    """Começos de take bons: um pouco antes de cada pico de sorriso. [] se não achar rosto sorrindo."""
    try: return [max(0.0, o['t'] - antes) for o in melhor_sorriso(video, n)]
    except Exception: return []

# ------------------------------------------------------------------ medidas do rosto (malha)
IRIS_E, IRIS_D = 468, 473
def guias(P):
    """Medidas reais a partir da malha (pixels da imagem)."""
    pe, pd = P[IRIS_E, :2], P[IRIS_D, :2]
    topo = P[10, :2]; glabela = P[9, :2]; subnasal = P[2, :2]; mento = P[152, :2]
    meio = np.array([P[i, :2] for i in (10, 9, 168, 6, 197, 195, 5, 4, 1, 2, 0, 17, 152)], np.float32)
    ce, cd = P[61, :2], P[291, :2]
    up = P[[78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308], :2]
    return dict(pupila_e=pe, pupila_d=pd, linha_media=meio, comissura_e=ce, comissura_d=cd, topo=topo, glabela=glabela,
                subnasal=subnasal, mento=mento, labio_cima_dentro=up,
                tercos=[float(glabela[1] - topo[1]), float(subnasal[1] - glabela[1]), float(mento[1] - subnasal[1])],
                largura_sorriso=float(np.linalg.norm(cd - ce)), distancia_pupilas=float(np.linalg.norm(pd - pe)))

LAB_FORA = [61, 185, 40, 39, 37, 0, 267, 269, 270, 409, 291, 375, 321, 405, 314, 17, 84, 181, 91, 146]
LAB_DENTRO = [78, 191, 80, 81, 82, 13, 312, 311, 310, 415, 308, 324, 318, 402, 317, 14, 87, 178, 88, 95]
def labios(P):
    return P[LAB_FORA, :2].astype(np.float32), P[LAB_DENTRO, :2].astype(np.float32)
def mascara_labios(P, h, w):
    fora, dentro = labios(P); m = np.zeros((h, w), np.uint8)
    cv2.fillPoly(m, [np.round(fora).astype(np.int32)], 1); cv2.fillPoly(m, [np.round(dentro).astype(np.int32)], 0); return m.astype(bool)

# ------------------------------------------------------------------ malha com volume e rosto 3D
def triangulos(P):
    """Triângulos da malha (Delaunay sobre os 468 pontos do rosto)."""
    pts = P[:468, :2].astype(np.float32)
    rect = (int(pts[:, 0].min()) - 5, int(pts[:, 1].min()) - 5, int(np.ptp(pts[:, 0])) + 12, int(np.ptp(pts[:, 1])) + 12)
    sd = cv2.Subdiv2D(rect)
    for p in pts: sd.insert((float(p[0]), float(p[1])))
    T = sd.getTriangleList().reshape(-1, 3, 2); tri = []
    for t in T:
        d = np.linalg.norm(pts[None, :, :] - t[:, None, :], axis=2); ids = d.argmin(1)
        if d[np.arange(3), ids].max() < 0.5 and len(set(ids)) == 3: tri.append(ids)
    return np.array(tri, np.int32)

class Rosto3D:
    """Rosto em 3D a partir de uma foto: r = Rosto3D(img); r.render(yaw_graus, pitch_graus, luz=True, malha=0..1, fundo=img)"""
    def __init__(self, img):
        from ia import malha
        self.img = np.asarray(img, np.float32); M = malha(self.img.astype(np.uint8))
        if M is None: raise ValueError('rosto não encontrado')
        self.P = M[0].copy(); self.tri = triangulos(self.P); self.ed = [e for e in M[1] if e[0] < 468 and e[1] < 468]
        c = self.P.mean(0); self.c = c
    def pontos(self, yaw, pitch):
        a, b = np.radians(yaw), np.radians(pitch)
        Ry = np.array([[np.cos(a), 0, np.sin(a)], [0, 1, 0], [-np.sin(a), 0, np.cos(a)]], np.float32)
        Rx = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]], np.float32)
        Q = (self.P - self.c) @ (Rx @ Ry).T; f = 2600.0; s = f / (f + Q[:, 2])
        return np.stack([Q[:, 0] * s + self.c[0], Q[:, 1] * s + self.c[1], Q[:, 2]], 1)
    def render(self, yaw=0, pitch=0, luz=True, malha=0.0, fundo=None, cor_malha=(235, 240, 245)):
        Q = self.pontos(yaw, pitch); out = (np.asarray(fundo, np.float32).copy() if fundo is not None else np.zeros_like(self.img))
        P0 = self.P[:, :2]; L = np.array([-0.4, -0.5, -0.77], np.float32); L /= np.linalg.norm(L)
        for t in sorted(self.tri, key=lambda t: -Q[t, 2].mean()):          # de trás para a frente
            src, dst = P0[t].astype(np.float32), Q[t, :2].astype(np.float32)
            cr = lambda p: (p[1, 0] - p[0, 0]) * (p[2, 1] - p[0, 1]) - (p[1, 1] - p[0, 1]) * (p[2, 0] - p[0, 0]); a0, a1 = cr(src), cr(dst)
            if a0 * a1 <= 0: continue                                       # triângulo virou de costas
            n = np.cross(Q[t[1]] - Q[t[0]], Q[t[2]] - Q[t[0]]); n = n if n[2] < 0 else -n
            x, y, w, h = cv2.boundingRect(dst)
            if w < 1 or h < 1: continue
            x0, y0 = max(0, x), max(0, y); x1, y1 = min(out.shape[1], x + w + 1), min(out.shape[0], y + h + 1)
            if x1 <= x0 or y1 <= y0: continue
            d2 = (dst - np.float32([x0, y0])).astype(np.float32); Mx = cv2.getAffineTransform(src, d2); patch = cv2.warpAffine(self.img, Mx, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
            m = np.zeros((y1 - y0, x1 - x0), np.float32); cv2.fillConvexPoly(m, np.round(d2 * 4).astype(np.int32), 1.0, cv2.LINE_AA, 2)
            if luz:
                nn = n / (np.linalg.norm(n) + 1e-6); sh = 0.75 + 0.35 * max(0.0, float(-nn @ L)); patch = patch * sh
            out[y0:y1, x0:x1] = out[y0:y1, x0:x1] * (1 - m[..., None]) + patch * m[..., None]
        if malha > 0:
            ov = out.copy()
            for i, j in self.ed: cv2.line(ov, tuple(np.int32(Q[i, :2])), tuple(np.int32(Q[j, :2])), cor_malha, 1, cv2.LINE_AA)
            out = out * (1 - malha) + ov * malha
        return out

def malha_volume(f, P, edges, alpha=0.6, cor=(235, 240, 245), corte_y=None):
    """Desenha a malha com volume: linhas mais claras no que está mais perto da câmera."""
    ov = f.copy(); z = P[:, 2]; zn = (z - z.min()) / max(1e-6, np.ptp(z))
    for i, j in edges:
        if corte_y is not None and (P[i, 1] > corte_y or P[j, 1] > corte_y): continue
        k = 1.0 - 0.65 * (zn[i] + zn[j]) / 2
        cv2.line(ov, tuple(np.int32(P[i, :2])), tuple(np.int32(P[j, :2])), tuple(int(c * k) for c in cor), 1, cv2.LINE_AA)
    return f * (1 - alpha) + ov * alpha

# ------------------------------------------------------------------ cabelo
def cabelo(rgb):
    import mediapipe as mp
    from mediapipe.tasks.python import vision, BaseOptions
    global _HS
    if '_HS' not in globals():
        _HS = vision.ImageSegmenter.create_from_options(vision.ImageSegmenterOptions(base_options=BaseOptions(model_asset_path=modelo('hair_segmenter.tflite')),
                                                                                     output_confidence_masks=True))
    r = _HS.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=np.ascontiguousarray(np.asarray(rgb, np.uint8))))
    return r.confidence_masks[-1].numpy_view().astype(np.float32).copy()

# ------------------------------------------------------------------ cards padronizados
def card_sorriso(path, lado=200, melhorar=True, vida=False):
    """Foto de paciente vira card quadrado com o SORRISO no centro (mesma escala em todos). Foto pequena/escura é melhorada.
    vida=True: foto da VIDA do paciente (corpo inteiro, rua, look): card com o ROSTO e o colo, sem zoom exagerado."""
    from vc import foto
    from ia import malha, melhorar_foto
    im = np.asarray(foto(path)); h, w = im.shape[:2]
    escura = im.mean() < 85
    if melhorar and (max(h, w) < 900 or escura):
        try: im = melhorar_foto(im, max_lado=1600)
        except Exception: pass
        if escura: im = np.clip((im.astype(np.float32) - im.mean()) * 1.05 + 120, 0, 255).astype(np.uint8)
    M = malha(im)
    if M is None:
        s = min(im.shape[:2]); x0 = (im.shape[1] - s) // 2; y0 = int((im.shape[0] - s) * (0.15 if vida else 0.5))
        return cv2.resize(im[y0:y0 + s, x0:x0 + s], (lado, lado), interpolation=cv2.INTER_AREA)
    P = M[0]; ce, cd = P[61, :2], P[291, :2]; c = (ce + cd) / 2; c[1] -= np.linalg.norm(cd - ce) * 0.25
    s = np.linalg.norm(cd - ce) * 2.3                         # boca ocupa ~43% da largura do card, inteira
    if vida:
        s = float(min(im.shape[0], im.shape[1])); c = P[1, :2].copy(); c[1] += s * 0.15     # o maior quadrado, com o rosto no terço de cima
        c[0] = np.clip(c[0], s / 2, im.shape[1] - s / 2); c[1] = np.clip(c[1], s / 2, im.shape[0] - s / 2)
    box = np.float32([[c[0] - s / 2, c[1] - s / 2], [c[0] + s / 2, c[1] - s / 2], [c[0] - s / 2, c[1] + s / 2]])
    A = cv2.getAffineTransform(box, np.float32([[0, 0], [lado, 0], [0, lado]]))
    return cv2.warpAffine(im, A, (lado, lado), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REFLECT)
