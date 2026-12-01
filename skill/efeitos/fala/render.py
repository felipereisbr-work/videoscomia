#!/usr/bin/env python3
"""Motor dos EFEITOS 6 a 18 — sobre o vídeo do dentista falando (vertical), com legenda palavra por palavra.

Uso:
  python3 render.py material.json saida.mp4                 # gera o vídeo
  python3 render.py material.json saida.mp4 --palavras      # só transcreve e imprime as palavras com tempo (para escolher os momentos)

material.json:
{ "video": "dentista.mov",            (obrigatório: vídeo vertical do dentista falando)
  "inicio": 12.0, "fim": 18.5,        (trecho a usar, em segundos do vídeo; padrão = vídeo todo)
  "legenda": true,                    (legenda palavra por palavra; padrão true)
  "destaques": ["sorriso", "confiança"],   (palavras da legenda em dourado itálico)
  "correcoes": {"palavra errada": "palavra certa"},   (corrige a transcrição)
  "efeitos": [ {...}, ... ]           (ver EFEITOS.md: texto_atras, carimbo, checklist, camera_foco, manchetes, chat,
                                       barras, moldura, pb, zoom_seco, adesivo, lupa, orbita)
}
Tempos dos efeitos em segundos DO VÍDEO ORIGINAL (os mesmos da lista de palavras).
"""
import sys, os, json, re, math
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'))
from vc import *
import ia
from PIL import Image, ImageDraw, ImageFilter

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
VID = Pth(cfg['video']); inf = info(VID)
pal_cache = os.path.splitext(OUT)[0] + '_palavras.json'
if os.path.exists(pal_cache) and '--palavras' not in sys.argv: PAL = json.load(open(pal_cache))
else:
    PAL = ia.transcrever(VID); json.dump(PAL, open(pal_cache, 'w'), ensure_ascii=False)
if '--palavras' in sys.argv:
    print(json.dumps({'palavras': PAL, 'duracao': inf['dur'], 'arquivo': pal_cache}, ensure_ascii=False)); sys.exit()
for w in PAL:
    for a, b in (cfg.get('correcoes') or {}).items():
        if w['w'].lower().strip('.,!?') == a.lower(): w['w'] = b
T_IN = float(cfg.get('inicio', 0.0)); T_OUT = float(cfg.get('fim', inf['dur'])); DUR = T_OUT - T_IN
EF = cfg.get('efeitos', []); avisos = []
GOLD = (226, 190, 120); CREAM = (244, 236, 220); WHITE = (255, 255, 255)
norm = lambda s: re.sub(r'[^\wà-ú]', '', s.lower())
DEST = {norm(d) for d in cfg.get('destaques', [])}

# ------------------------------------------------------------------ legenda palavra por palavra
F_CAP = fonte('Montserrat', 58, 900); F_DEST = fonte('PlayfairDisplay-Italic', 80, 900)
def blocos(pal):
    out, cur = [], []
    for k, w in enumerate(pal):
        if cur and (len(cur) >= 3 or w['t0'] - cur[-1]['t1'] > 0.35 or norm(w['w']) in DEST or norm(cur[-1]['w']) in DEST
                    or cur[-1]['w'][-1:] in '.!?,'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
BL = [b for b in blocos(PAL) if b[-1]['t1'] > T_IN and b[0]['t0'] < T_OUT]
def legenda(f, t):
    if not cfg.get('legenda', True): return f
    bl = next((b for b in BL if b[0]['t0'] <= t < (b[-1]['t1'] + 0.25)), None)
    if not bl: return f
    ws = [w for w in bl if w['t0'] <= t]
    if not ws: return f
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if len(ws) == 1 and norm(ws[0]['w']) in DEST:
        s = ws[0]['w'].strip('.,!?').lower()
        d.text((W / 2, 1450), s, font=F_DEST, fill=GOLD + (255,), anchor='mm', stroke_width=5, stroke_fill=(30, 22, 12, 255))
    else:
        s = ' '.join(w['w'] for w in ws).upper().strip(',')
        while F_CAP.getlength(s) > W - 120 and len(ws) > 1: ws = ws[1:]; s = ' '.join(w['w'] for w in ws).upper()
        d.text((W / 2, 1450), s, font=F_CAP, fill=WHITE + (255,), anchor='mm', stroke_width=6, stroke_fill=(0, 0, 0, 255))
    return textos_rgba(f, L)
def textos_rgba(f, L):
    a = np.asarray(L, np.float32); m = a[..., 3:4] / 255; return f * (1 - m) + a[..., :3] * m

# ------------------------------------------------------------------ apoio
PRECISA_MASCARA = any(e['tipo'] in ('texto_atras', 'moldura', 'adesivo', 'lupa', 'orbita') for e in EF)
REC = ia.Recorte() if PRECISA_MASCARA else None
LE = Leitor(VID, T_IN)
R0 = None
def rosto_video():
    global R0
    if R0 is None:
        im = clipe(VID, T_IN + min(1.0, DUR / 2), 1)[0]
        R0 = rosto(im) or {'box': (340, 300, 400, 400), 'olhos': (540, 460), 'dist': 160, 'nota': 0}
    return R0
def y_atras():
    x, y, w, h = rosto_video()['box']; return max(300, min(900, y + h * 0.15))     # na altura da cabeça, atrás dela
def ent(t, t0, d=0.25): return eio(P(t, t0, t0 + d))
def big_behind(f, mask, texto, a, y=380, cor=CREAM, tam=300, sub=None):
    """Palavra gigante atrás da pessoa (a pessoa fica na frente)."""
    if a <= 0: return f
    ft = fonte('Anton', tam); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    while ft.getlength(texto) > W * 1.02 and tam > 120: tam -= 10; ft = fonte('Anton', tam)
    d.text((W / 2, y), texto, font=ft, fill=cor + (int(235 * a),), anchor='mm')
    if sub: d.text((W / 2, y - tam * 0.62), sub, font=fonte('Montserrat', 34, 800), fill=GOLD + (int(255 * a),), anchor='mm')
    arr = np.asarray(L, np.float32); al = arr[..., 3:4] / 255 * (1 - mask[..., None])
    return f * (1 - al) + arr[..., :3] * al
def card(w, h, r=22, fill=(255, 255, 255, 245)):
    L = Image.new('RGBA', (w + 30, h + 30), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((15, 19, 15 + w, 19 + h), r, fill=(0, 0, 0, 70)); L = L.filter(ImageFilter.GaussianBlur(6))
    d = ImageDraw.Draw(L); d.rounded_rectangle((15, 15, 15 + w, 15 + h), r, fill=fill); return L
def colar(f, L, x, y, a=1.0):
    arr = np.asarray(L, np.float32); h, w = arr.shape[:2]; x, y = int(x), int(y)
    xa, ya, xb, yb = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if xb <= xa or yb <= ya or a <= 0: return f
    sub = arr[ya - y:yb - y, xa - x:xb - x]; m = sub[..., 3:4] / 255 * a
    f[ya:yb, xa:xb] = f[ya:yb, xa:xb] * (1 - m) + sub[..., :3] * m; return f
def foto_quadrada(p, lado):
    im = foto(Pth(p)); r = rosto(im)
    if r: cx, cy, mw = centro_boca(im, r); s_ = mw * 2.6; box = (cx - s_ / 2, cy - s_ * 0.62, cx + s_ / 2, cy + s_ * 0.38)
    else: box = None
    im = im.transform((lado, lado), Image.EXTENT, box, Image.BICUBIC) if box else ImageOps.fit(im, (lado, lado))
    return im

# pré-carregados
for e in EF:
    if e['tipo'] == 'moldura' and e.get('fundo'):
        e['_le'] = Leitor(Pth(e['fundo']), e.get('fundo_inicio', 0.5)) if eh_video(Pth(e['fundo'])) else None
        if not e['_le']: e['_img'] = np.asarray(ImageOps.fit(foto(Pth(e['fundo'])), (W, H)), np.float32)
    if e['tipo'] == 'adesivo':
        fs = e.get('fundo', [])
        if isinstance(fs, str): fs = [fs]
        e['_fundos'] = []
        for p in fs:
            if eh_video(Pth(p)): e['_fundos'].append(Leitor(Pth(p), 0.5))
            else: e['_fundos'].append(np.asarray(ImageOps.fit(foto(Pth(p)), (W, H), centering=(0.5, 0.0)), np.float32))
    if e['tipo'] == 'lupa': e['_foto'] = np.asarray(foto_quadrada(e['foto'], 360), np.float32)
    if e['tipo'] == 'orbita':
        e['_fotos'] = []
        for p in e.get('fotos', [])[:12]:
            q = foto_quadrada(p, 150); L = Image.new('RGBA', (170, 170), (255, 255, 255, 255)); L.paste(q, (10, 10)); e['_fotos'].append(L)

# ------------------------------------------------------------------ efeitos
def aplica(f, t, mask):
    for e in EF:
        tp = e['tipo']; t0 = e.get('t0', T_IN); t1 = e.get('t1', T_OUT)
        if tp == 'pb' and t0 <= t < t1:
            g = f.mean(2, keepdims=True); g = np.clip((g - 128) * 1.35 + 128, 0, 255)
            yy, xx = np.mgrid[0:H, 0:W]; v = 1 - 0.45 * (((xx - 540) / 700) ** 2 + ((yy - 900) / 1100) ** 2)
            f = np.repeat(g, 3, 2) * np.clip(v, 0.35, 1)[..., None]
        elif tp == 'texto_atras' and t >= t0 and t < t1:
            f = big_behind(f, mask, e['texto'].upper(), ent(t, t0, 0.3) * (1 - P(t, t1 - 0.2, t1)), e.get('y', y_atras()), sub=e.get('subtexto'))
        elif tp == 'carimbo' and t0 <= t < t1:
            u = P(t, t0, t0 + 0.16); z = 2.2 - 1.2 * eio(u); a = u * (1 - P(t, t1 - 0.25, t1))
            ft = fonte('Anton', 96); tw = int(ft.getlength(e['texto'].upper())) + 60
            L = Image.new('RGBA', (tw + 40, 190), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            d.rounded_rectangle((20, 20, tw + 20, 170), 14, outline=(214, 40, 40, 255), width=10)
            d.text((tw / 2 + 20, 97), e['texto'].upper(), font=ft, fill=(214, 40, 40, 255), anchor='mm')
            L = L.resize((max(1, int(L.width * z)), max(1, int(L.height * z)))).rotate(8, expand=True, resample=Image.BICUBIC)
            f = colar(f, L, W / 2 - L.width / 2, e.get('y', 260) - L.height / 2, a)
            if 0 < t - t0 < 0.12: f = f + (np.random.rand(1, 1, 1) * 0)          # (tremida sutil abaixo)
        elif tp == 'checklist' and t >= t0 and t < t1:
            its = e['itens']; a = ent(t, t0) * (1 - P(t, t1 - 0.2, t1)); hh = 110 + 62 * len(its)
            L = card(430, hh); d = ImageDraw.Draw(L)
            d.text((45, 60), e.get('titulo', '').upper(), font=fonte('Anton', 40), fill=(25, 25, 25, 255), anchor='lm')
            for k, (txt, tk) in enumerate(its):
                y = 118 + 62 * k; ok = t >= tk
                d.ellipse((45, y - 15, 75, y + 15), fill=(46, 160, 90, 255) if ok else None, outline=(170, 170, 170, 255), width=2)
                if ok:
                    d.line((52, y, 58, y + 7), fill=WHITE, width=4); d.line((58, y + 7, 69, y - 7), fill=WHITE, width=4)
                    d.text((92, y), txt.upper(), font=fonte('Montserrat', 30, 800), fill=(25, 25, 25, 255), anchor='lm')
            f = colar(f, L, 40, 150, a)
        elif tp == 'camera_foco' and t0 <= t < t1:
            r = rosto_video(); x, y, w, h = r['box']
            z = 1 + 0.18 * eio(P(t, t0, t0 + 0.35)); cx, cy = x + w / 2, y + h * 0.55
            f = cv2.warpAffine(f, np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
            ov = f.copy()
            for (px, py, sx, sy) in ((60, 220, 1, 1), (1020, 220, -1, 1), (60, 1760, 1, -1), (1020, 1760, -1, -1)):
                cv2.line(ov, (px, py), (px + 70 * sx, py), (245, 240, 230), 3, cv2.LINE_AA); cv2.line(ov, (px, py), (px, py + 70 * sy), (245, 240, 230), 3, cv2.LINE_AA)
            bw = int(w * 0.45); bx, by = int(cx), int(cy)
            cv2.rectangle(ov, (bx - bw, by - bw), (bx + bw, by + bw), GOLD, 3, cv2.LINE_AA)
            cv2.circle(ov, (90, 180), 10, (230, 60, 60), -1, cv2.LINE_AA)
            f = f * 0.2 + ov * 0.8
            if e.get('rotulo') and t >= e.get('t_rotulo', t0 + 0.5):
                ft = fonte('Montserrat', 26, 800); tw = int(ft.getlength(e['rotulo'].upper())) + 36
                L = Image.new('RGBA', (tw, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.rounded_rectangle((0, 0, tw - 1, 49), 25, fill=GOLD + (255,))
                d.text((tw / 2, 26), e['rotulo'].upper(), font=ft, fill=(20, 20, 20, 255), anchor='mm')
                f = colar(f, L, bx - tw / 2, by + bw + 20, ent(t, e.get('t_rotulo', t0 + 0.5)))
            f = textos(f, [('REC', 110, 188, fonte('JetBrainsMono', 22, 600), WHITE, 1, 'ls')])
        elif tp == 'manchetes' and t >= t0 and t < t1:
            a = 1 - P(t, t1 - 0.2, t1)
            for k, (txt, tk) in enumerate(e['itens']):
                if t < tk: continue
                u = ent(t, tk, 0.22); estilo = k % 3
                ft = fonte('Anton', 46); tw = int(ft.getlength(txt.upper())) + 40
                bg, fg = [((214, 40, 40, 255), WHITE + (255,)), ((255, 255, 255, 255), (20, 20, 20, 255)), ((20, 20, 20, 255), WHITE + (255,))][estilo]
                if k % 4 == 3: bg, fg = (GOLD + (255,), (20, 20, 20, 255))
                L = Image.new('RGBA', (tw, 70), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.rectangle((0, 0, tw, 70), fill=bg)
                d.text((tw / 2, 36), txt.upper(), font=ft, fill=fg, anchor='mm'); L = L.rotate((-3, 2, -1, 3)[k % 4], expand=True, resample=Image.BICUBIC)
                x = (70, 330, 120, 260, 90)[k % 5]; y = 150 + 88 * k - 160 * (1 - u)
                f = colar(f, L, x, y, u * a)
        elif tp == 'chat' and t >= t0 and t < t1:
            a = 1 - P(t, t1 - 0.2, t1); y = 150
            for k, m in enumerate(e['mensagens']):
                txt, tk = m[0], m[1]; eu = len(m) > 2 and m[2] == 'eu'
                if t < tk: continue
                u = ent(t, tk, 0.2); ft = fonte('Inter', 34, 600); tw = int(ft.getlength(txt)) + 56
                L = Image.new('RGBA', (tw, 76), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rounded_rectangle((0, 0, tw - 1, 75), 36, fill=((40, 120, 255, 255) if eu else (255, 255, 255, 250)))
                d.text((tw / 2, 38), txt, font=ft, fill=(WHITE + (255,)) if eu else (30, 30, 30, 255), anchor='mm')
                L = L.resize((max(1, int(L.width * (0.8 + 0.2 * u))), max(1, int(L.height * (0.8 + 0.2 * u)))))
                x = (W - 50 - L.width) if eu else 50; f = colar(f, L, x, y, u * a); y += 96
        elif tp == 'barras' and t >= t0 and t < t1:
            its = e['itens']; a = ent(t, t0) * (1 - P(t, t1 - 0.2, t1)); hh = 120 + 70 * len(its)
            L = card(520, hh, fill=(22, 22, 24, 240)); d = ImageDraw.Draw(L)
            d.text((45, 60), e.get('titulo', '').upper(), font=fonte('Anton', 40), fill=WHITE + (255,), anchor='lm')
            for k, (txt, tk) in enumerate(its):
                y = 122 + 70 * k; u = eio(P(t, tk, tk + 0.6))
                d.text((45, y - 14), txt.upper(), font=fonte('Montserrat', 22, 700), fill=(220, 220, 220, 255), anchor='lm')
                d.rounded_rectangle((45, y + 6, 445, y + 18), 6, fill=(60, 60, 64, 255))
                if u > 0: d.rounded_rectangle((45, y + 6, 45 + 400 * u, y + 18), 6, fill=GOLD + (255,))
                d.text((505, y + 2), f'{int(100 * u)}%', font=fonte('JetBrainsMono', 22, 600), fill=WHITE + (255,), anchor='rm')
            f = colar(f, L, 40, 150, a)
        elif tp == 'zoom_seco':
            for tz in e.get('tempos', []):
                if tz <= t < tz + e.get('dur', 0.8):
                    z = e.get('zoom', 1.25); r = rosto_video(); x, y, w, h = r['box']; cx, cy = x + w / 2, y + h * 0.6
                    f = cv2.warpAffine(f, np.float32([[z, 0, cx - cx * z], [0, z, cy - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

def frame_antes_mascara(t, f, mask):
    """efeitos que trocam o fundo / recortam a pessoa (moldura, adesivo) e os que vão atrás/na frente dela (lupa, órbita)."""
    for e in EF:
        tp = e['tipo']; t0 = e.get('t0', T_IN); t1 = e.get('t1', T_OUT)
        if not (t0 <= t < t1): continue
        if tp == 'moldura':
            bg = np.asarray(e['_le'].next(), np.float32) if e.get('_le') else e['_img']
            bg = cv2.GaussianBlur(bg, (0, 0), 3) * 0.72
            sc = 0.66; fw, fh_ = int(W * sc), int(H * sc); small = cv2.resize(f, (fw, fh_)); ms = cv2.resize(mask, (fw, fh_))
            x_, y_, w_, h_ = rosto_video()['box']; ct = int(np.clip((y_ + h_ * 0.45) * sc, 40, fh_ * 0.45))   # topo da moldura na altura dos olhos
            ih = fh_ - ct; cw_, ch_ = fw + 44, ih + 44
            canv = np.zeros((ch_, cw_, 3), np.float32) + np.array([250, 248, 242], np.float32); canv[22:22 + ih, 22:22 + fw] = small[ct:]
            ang = e.get('giro', 4); cxm, cym = W / 2, 520 + ch_ / 2
            M = cv2.getRotationMatrix2D((cw_ / 2, ch_ / 2), ang, 1.0); M[:, 2] += [cxm - cw_ / 2, cym - ch_ / 2]
            fr = cv2.warpAffine(canv, M, (W, H)); fa = cv2.warpAffine(np.ones((ch_, cw_), np.float32), M, (W, H))[..., None]
            sh = cv2.GaussianBlur(np.roll(np.roll(fa[..., 0], 18, 0), 10, 1), (0, 0), 14)[..., None] * 0.5
            out = bg * (1 - sh) ; out = out * (1 - fa) + fr * fa
            # pessoa inteira (sem corte) na mesma posição: o que fica ACIMA da moldura "sai" dela
            pcanv = np.zeros((ch_ + ct, cw_, 3), np.float32); pcanv[22:22 + fh_, 22:22 + fw] = small
            mcanv = np.zeros((ch_ + ct, cw_), np.float32); mcanv[22:22 + fh_, 22:22 + fw] = ms
            M2 = M.copy(); M2[:, 2] -= M[:, :2] @ np.float32([0, ct])
            pc = cv2.warpAffine(pcanv, M2, (W, H)); pm = cv2.warpAffine(mcanv, M2, (W, H)) * (1 - fa[..., 0])
            f = out * (1 - pm[..., None]) + pc * pm[..., None]
            if e.get('texto_baixo'): f = textos(f, [(e['texto_baixo'], W / 2, 1545, fonte('LaBelleAurore', 54), CREAM, 1, 'mm')])
            mask = np.zeros((H, W), np.float32)
        elif tp == 'adesivo':
            fs = e['_fundos']; k = int((t - t0) / max(0.4, e.get('troca', 0.9))) % max(1, len(fs))
            bg = (np.asarray(fs[k].next(), np.float32) if isinstance(fs[k], Leitor) else fs[k]) if fs else np.zeros((H, W, 3), np.float32) + 30
            if e.get('texto'): bg = big_behind(bg, np.zeros((H, W), np.float32), e['texto'].upper(), 1, e.get('y', y_atras()))
            borda = cv2.dilate((mask > 0.5).astype(np.uint8), np.ones((19, 19), np.uint8)).astype(np.float32)
            borda = cv2.GaussianBlur(borda, (0, 0), 1.2)
            sombra = cv2.GaussianBlur(np.roll(np.roll(borda, 12, 0), 8, 1), (0, 0), 10) * 0.45
            f2 = bg * (1 - sombra[..., None]); f2 = f2 * (1 - borda[..., None]) + 255 * borda[..., None]
            f = f2 * (1 - mask[..., None]) + f * mask[..., None]
        elif tp == 'lupa':
            if e.get('texto'): f = big_behind(f, mask, e['texto'].upper(), ent(t, e.get('t_texto', t0 + 0.6)), e.get('y', y_atras()))
            r = rosto_video(); x, y, w, h = r['box']; u = eio(P(t, t0, t0 + 0.5)); R = int(190 * u)
            if R > 4:
                cx, cy = int(x + w * 0.35), int(min(H - 260, y + h * 2.0))
                ph = cv2.resize(e['_foto'], (2 * R, 2 * R)); yy, xx = np.mgrid[-R:R, -R:R]; disk = (np.hypot(xx, yy) < R).astype(np.float32)[..., None]
                xa, ya = cx - R, cy - R
                if xa >= 0 and ya >= 0 and xa + 2 * R <= W and ya + 2 * R <= H:
                    f[ya:ya + 2 * R, xa:xa + 2 * R] = f[ya:ya + 2 * R, xa:xa + 2 * R] * (1 - disk) + ph * disk
                    cv2.circle(f, (cx, cy), R, GOLD, 8, cv2.LINE_AA)
        elif tp == 'orbita':
            if e.get('texto'): f = big_behind(f, mask, e['texto'].upper(), ent(t, e.get('t_texto', t0 + 0.6)), e.get('y', y_atras()))
            r = rosto_video(); x, y, w, h = r['box']; cx, cy = x + w / 2, y + h * 1.6
            n = len(e['_fotos']); u = ent(t, t0, 0.5)
            for k, L in enumerate(e['_fotos']):
                ang = 2 * math.pi * k / n + (t - t0) * 1.1; z = math.sin(ang)
                px, py = cx + 470 * math.cos(ang) * u, cy + 90 * z * u
                s = 0.75 + 0.25 * (z + 1) / 2; Ls = L.resize((int(170 * s), int(170 * s)))
                if z >= 0: f = colar(f, Ls, px - Ls.width / 2, py - Ls.height / 2, u)
                else:          # atrás da pessoa
                    tmp = colar(f.copy(), Ls, px - Ls.width / 2, py - Ls.height / 2, u); f = tmp * (1 - mask[..., None]) + f * mask[..., None]
    return f

_mk = {'i': -9, 'm': None}
def frame(t):
    tv = T_IN + (t - 0)
    f = np.asarray(LE.next(), np.float32)
    precisa = REC is not None and any(e.get('t0', T_IN) <= tv < e.get('t1', T_OUT) and e['tipo'] in
                                                                     ('texto_atras', 'moldura', 'adesivo', 'lupa', 'orbita') for e in EF)
    i = int(round(t * FPS))
    if precisa and (i - _mk['i'] >= 2 or _mk['m'] is None): _mk['i'], _mk['m'] = i, REC.mascara(f.astype(np.uint8))   # máscara a cada 2 quadros
    mask = _mk['m'] if precisa else np.zeros((H, W), np.float32)
    f = frame_antes_mascara(tv, f, mask)
    f = aplica(f, tv, mask)
    f = legenda(f, tv)
    return f

# render: áudio original do trecho (a fala), sem música
dur = DUR; enc = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-ss', f'{T_IN:.3f}', '-t', f'{dur:.3f}', '-i', VID, '-map', '0:v', '-map', '1:a?',
                                   '-af', 'loudnorm=I=-14:TP=-1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                                   '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(round(dur * FPS))):
    enc.stdin.write(np.clip(frame(i / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(dur, 2), 'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg')}, ensure_ascii=False))
