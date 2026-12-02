"""Mapeamento automático dos dentes de cima numa foto de frente ALINHADA pelos olhos
(olhos em y=800, distância entre olhos 380 px, quadro 1080x1920 — ver vc.enquadra(..., 800, 380)).

mapear(img) -> dict com:
  dentes:  [(fdi, x0, x1, topo, borda)]  posição real de cada dente visível (antes)
  formas:  {fdi: polígono}              contorno REAL de cada dente (segue a foto), ou None
  desenho: [(fdi, x0, x1, topo, borda)]  novo sorriso idealizado e simétrico (planejamento)
  meio:    x da linha média dentária;  ok: True se a detecção foi confiável
Como acha os dentes: máscara de "branco de dente" (claro e pouco saturado) dentro da boca → contorno de cima
(gengiva) → espaços entre os dentes = vales de brilho numa faixa logo abaixo da gengiva → cada divisa é puxada
para o vale mais próximo da posição esperada pela proporção dos dentes (central 1 : lateral 0,62 : canino 0,38 : pré 0,25).
"""
import numpy as np, cv2

PROP = {1: 1.0, 2: 0.62, 3: 0.38, 4: 0.25}           # largura visível (vista de frente) relativa ao central
FDI_D = {1: '11', 2: '12', 3: '13', 4: '14'}; FDI_E = {1: '21', 2: '22', 3: '23', 4: '24'}
X0, X1, Y0, Y1 = 200, 880, 1030, 1400                  # região da boca no quadro alinhado

def _mascara(roi):
    lab = cv2.cvtColor(roi, cv2.COLOR_RGB2LAB).astype(np.float32); hsv = cv2.cvtColor(roi, cv2.COLOR_RGB2HSV).astype(np.float32)
    L, a, b = lab[..., 0], lab[..., 1] - 128, lab[..., 2] - 128
    sc = L / 255 - np.abs(a) / 40 - np.maximum(b, 0) / 60 - hsv[..., 1] / 255 * 0.6
    m = (sc > np.percentile(sc, 86)).astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, lb, st, cen = cv2.connectedComponentsWithStats(m)
    if n < 2: return None, L
    cx0 = roi.shape[1] / 2
    # arcada de CIMA: grande, perto do centro e mais alta (aparelho/dentes de baixo não ganham)
    main = max(range(1, n), key=lambda i: st[i][4] - 4 * abs(cen[i][0] - cx0) - 6 * st[i][1])
    if st[main][4] < 800: return None, L
    keep = np.zeros_like(m); my = cen[main][1]; mh = st[main][3]
    for i in range(1, n):                               # junta pedaços da mesma arcada (dentes separados por vãos)
        if st[i][4] > 120 and abs(cen[i][1] - my) < mh * 0.6 and abs(cen[i][0] - cx0) < roi.shape[1] * 0.42: keep[lb == i] = 1
    keep = cv2.morphologyEx(keep, cv2.MORPH_CLOSE, np.ones((3, 9), np.uint8))
    return keep, L

def _fit_top(cols, top):
    ok = ~np.isnan(top)
    if ok.sum() < 10: return None
    c = np.polyfit(cols[ok], top[ok], 2)
    for _ in range(2):                                   # descarta pontos fora (lábio, reflexo) e reajusta
        res = np.abs(np.polyval(c, cols[ok]) - top[ok]); good = res < max(6, np.percentile(res, 75) * 1.5)
        idx = np.where(ok)[0][good]
        if len(idx) < 10: break
        c = np.polyfit(cols[idx], top[idx], 2)
    return c

def mapear(img, manual=None):
    """manual (opcional, nas coordenadas da imagem de conferência): {"divisas": [x, x, ...] da esquerda p/ direita da foto,
    "gengiva": y, "borda": y}. A divisa do meio (entre 11 e 21) é a que fica mais perto do centro."""
    if manual and manual.get('divisas'): return _manual(manual)
    roi = np.clip(img[Y0:Y1, X0:X1], 0, 255).astype(np.uint8)
    m, L = _mascara(roi)
    if m is None: return dict(ok=False)
    ys, xs = np.nonzero(m); bx0, bx1 = np.percentile(xs, 1), np.percentile(xs, 99)
    cols = np.arange(int(bx0), int(bx1) + 1)
    top = np.full(len(cols), np.nan); run = np.full(len(cols), np.nan); up = np.zeros_like(m)
    for k, c in enumerate(cols):
        col = m[:, c]; nz = np.nonzero(col)[0]
        if len(nz) == 0: continue
        t = nz[0]; e = t
        while e + 1 < len(col) and (col[e + 1] or (e + 2 < len(col) and col[e + 2])): e += 1   # desce até o vão escuro
        top[k], run[k] = t, e - t; up[t:e + 1, c] = 1
    ct = _fit_top(cols, top)
    if ct is None: return dict(ok=False)
    span = bx1 - bx0; mid0 = (bx0 + bx1) / 2
    WC0 = 0.165 * 380                                     # central visto de frente ~16,5% da distância entre os olhos
    cen = np.abs(cols - mid0) < WC0 * 1.2
    hc = np.nanmedian(run[cen]) if np.any(cen & ~np.isnan(run)) else WC0 * 1.2
    hc = float(np.clip(hc, WC0 * 0.9, WC0 * 1.5))
    # perfil de brilho numa faixa abaixo da gengiva -> vales = espaços entre dentes
    prof = np.zeros(len(cols))
    for k, c in enumerate(cols):
        y = int(np.polyval(ct, c)); a, b = int(y + 0.18 * hc), int(y + 0.60 * hc)
        prof[k] = L[max(0, a):max(a + 1, b), c].mean() if b > a else 0
    prof = cv2.GaussianBlur(prof.reshape(1, -1).astype(np.float32), (0, 0), max(1.2, WC0 * 0.035)).ravel()
    R = int(WC0 * 0.22); env = np.array([prof[max(0, k - R):k + R + 1].max() for k in range(len(prof))])
    bdip = np.clip(env - prof, 0, None); bdip = bdip / max(1e-6, np.percentile(bdip, 98))   # vale de brilho (0..1)
    # vale geométrico: entre dois dentes a altura visível do dente cai (ameia da borda + papila da gengiva)
    hh_ = np.nan_to_num(run, nan=0.0)
    hh_ = cv2.GaussianBlur(hh_.reshape(1, -1).astype(np.float32), (0, 0), max(1.0, WC0 * 0.03)).ravel()
    henv = np.array([hh_[max(0, k - R):k + R + 1].max() for k in range(len(hh_))])
    gdip = np.clip(henv - hh_, 0, None) / max(1.0, hc * 0.25)
    dip = 0.6 * bdip + 1.0 * np.clip(gdip, 0, 1.5)        # profundidade do vale (combinada)
    def dip_at(x, w):
        k0, k1 = int(max(0, x - w - bx0)), int(min(len(dip) - 1, x + w - bx0))
        if k1 <= k0: return x, 0.0
        k = k0 + int(np.argmax(dip[k0:k1 + 1])); return cols[k], float(dip[k])
    # linha média: vale mais forte perto do centro
    mid, _ = dip_at(mid0, WC0 * 0.6)
    # largura do central: a que melhor encaixa os vales esperados dos dois lados
    best, wc = -1, span / 9
    for w in np.linspace(WC0 * 0.80, WC0 * 1.20, 40):
        sc = 0
        for side in (-1, 1):
            acc = 0
            for t in (1, 2):
                acc += PROP[t]; sc += dip_at(mid + side * w * acc, w * 0.08)[1]
        if sc > best: best, wc = sc, w
    teeth = []
    for side, fdi in ((1, FDI_E), (-1, FDI_D)):        # direita da imagem = lado esquerdo do paciente (21, 22...)
        prev = mid
        for t in (1, 2, 3, 4):
            exp = prev + side * wc * PROP[t]
            x, s = dip_at(exp, wc * PROP[t] * 0.28)
            if s < 0.35: x = exp                         # sem vale claro: usa a proporção
            if (side > 0 and x > bx1 + wc * 0.1) or (side < 0 and x < bx0 - wc * 0.1): break
            a, b = sorted((prev, x)); xs_ = np.arange(int(a + (b - a) * 0.2), int(b - (b - a) * 0.2) + 1)
            if len(xs_) == 0: break
            tp = float(np.median([np.polyval(ct, c) for c in xs_]))
            rr = [run[int(c - bx0)] for c in xs_ if 0 <= int(c - bx0) < len(run) and not np.isnan(run[int(c - bx0)])]
            hh = float(np.clip(np.median(rr) if rr else hc * 0.9, hc * 0.70, hc * 1.10))
            ia, ib = int(round(a)), int(round(b)); sub = np.zeros_like(up); sub[:, ia:ib] = up[:, ia:ib]
            sub[int(tp + hh * 1.08):, :] = 0
            cov = sub[:, ia:ib].sum() / max(1.0, (ib - ia) * hh)
            if t >= 3 and cov < 0.45: break                 # canino/pré quase escondidos: não desenha
            cs, _ = cv2.findContours(sub.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
            forma = None
            if cs:
                cmax = max(cs, key=cv2.contourArea)
                if cv2.contourArea(cmax) > 0.35 * (ib - ia) * hh:
                    forma = cv2.approxPolyDP(cmax, 1.2, True).reshape(-1, 2).astype(np.float32) + np.float32([X0, Y0])
            teeth.append((fdi[t], a + X0, b + X0, tp + Y0, tp + hh + Y0, forma)); prev = x
    if len([t for t in teeth if t[0] in ('11', '21', '12', '22')]) < 4: return dict(ok=False)
    formas = {t[0]: t[5] for t in teeth}; teeth = [t[:5] for t in teeth]
    mx = mid + X0; des, wcd, hcd, tpc = _idealiza(teeth, mx)
    return dict(ok=True, dentes=teeth, formas=formas, desenho=des, meio=float(mx), largura_central=wcd, altura_central=hcd,
                boca=(float(mx), float(tpc + hcd * 0.5)), extremos=(float(bx0 + X0), float(bx1 + X0)))

def contorno(x0, x1, yt, yb, canino=False):
    """Contorno de um dente (incisal arredondada; canino com ponta)."""
    w = x1 - x0; neck = 0.12 * w; r = 0.22 * w; h = yb - yt; pts = []
    for k in range(13):
        u = k / 12; pts.append((x0 + neck + (w - 2 * neck) * u, yt + h * 0.12 * (1 - np.sin(np.pi * u)) - h * 0.02))
    for k in range(1, 9):
        u = k / 8; pts.append((x1 - neck * (1 - u) ** 1.5, yt + h * (0.08 + 0.80 * u)))
    for k in range(17):
        u = k / 16; x = x1 - w * u
        if canino: y = yb - h * 0.10 * abs(1 - 2 * u) ** 1.2
        else: e = min(u, 1 - u); y = yb - (r * 0.9) * max(0, 1 - e * w / r) ** 2
        pts.append((x, y))
    for k in range(1, 9):
        u = k / 8; pts.append((x0 + neck * u ** 1.5, yb - h * (0.12 + 0.80 * u)))
    return np.array(pts, np.float32)


def _idealiza(teeth, mx):
    """Novo sorriso: simétrico, central com proporção ~80% (largura/altura), zênites e arco do sorriso naturais."""
    byf = {t[0]: t for t in teeth}
    n_side = min(sum(1 for t in teeth if t[0][0] == '1'), sum(1 for t in teeth if t[0][0] == '2'))
    wcd = float(np.mean([byf['11'][2] - byf['11'][1], byf['21'][2] - byf['21'][1]]))
    hdet = float(np.mean([byf['11'][4] - byf['11'][3], byf['21'][4] - byf['21'][3]]))
    hcd = float(np.clip(wcd / 0.80, hdet * 0.95, hdet * 1.10)); tpc = float(np.mean([byf['11'][3], byf['21'][3]]))
    ZEN = {1: 0, 2: 0.06, 3: -0.02, 4: 0.03}; HR = {1: 1.0, 2: 0.86, 3: 0.95, 4: 0.80}; CURVA = {1: 0, 2: 0.05, 3: 0.02, 4: 0.10}
    des = []
    for side, fdi in ((1, FDI_E), (-1, FDI_D)):
        prev = mx
        for t in range(1, n_side + 1):
            x = prev + side * wcd * PROP[t]; a, b = sorted((prev, x))
            tp = tpc + ZEN[t] * hcd; bt = tpc + hcd * (1 - CURVA[t]); tp = min(tp, bt - hcd * HR[t] * 0.75)
            des.append((fdi[t], a, b, tp, max(bt, tp + hcd * 0.5))); prev = x
    return des, wcd, hcd, tpc

def _manual(mn):
    d = sorted(mn['divisas']); g, b = float(mn['gengiva']), float(mn['borda'])
    xs = [x + X0 for x in d]; mid_i = int(np.argmin([abs(x - (X0 + X1) / 2) for x in xs])); mx = xs[mid_i]
    teeth = []
    for i in range(len(xs) - 1):
        k = i - mid_i                                   # <0: lado direito do paciente (11, 12...), >=0: esquerdo (21, 22...)
        n = -k if k < 0 else k + 1
        if n > 4: continue
        fdi = (FDI_D if k < 0 else FDI_E)[n]
        hh = (b - g) * {1: 1.0, 2: 0.88, 3: 0.95, 4: 0.82}[n]
        teeth.append((fdi, xs[i], xs[i + 1], g + Y0 + (0.04 * (b - g) if n == 2 else 0), g + Y0 + hh))
    if not all(f in [t[0] for t in teeth] for f in ('11', '21', '12', '22')): return dict(ok=False)
    des, wcd, hcd, tpc = _idealiza(teeth, mx)
    return dict(ok=True, dentes=teeth, formas={}, desenho=des, meio=float(mx), largura_central=wcd, altura_central=hcd,
                boca=(float(mx), float(tpc + hcd * 0.5)), extremos=(xs[0], xs[-1]), manual=True)

def conferencia(img, mp, out):
    """Imagem para o Claude conferir o mapeamento: boca ampliada 2x, régua a cada 20 px (coordenadas da região da boca)
    e os contornos detectados (branco = dentes atuais, dourado = novo sorriso)."""
    v = np.clip(img[Y0:Y1, X0:X1], 0, 255).astype(np.uint8).copy(); h, w = v.shape[:2]
    if mp.get('ok'):
        for (fdi, x0, x1, t, b) in mp['dentes']:
            q = contorno(x0 - X0, x1 - X0, t - Y0, b - Y0, fdi[1] == '3')
            cv2.polylines(v, [np.round(q).astype(np.int32)], True, (255, 255, 255), 1, cv2.LINE_AA)
            cv2.putText(v, fdi, (int((x0 + x1) / 2 - X0 - 8), int(t - Y0 - 6)), 0, 0.35, (255, 255, 255), 1, cv2.LINE_AA)
    v = cv2.resize(v, (w * 2, h * 2), interpolation=cv2.INTER_CUBIC)
    for x in range(0, w, 20):
        c = (0, 255, 255) if x % 100 == 0 else (0, 140, 140)
        cv2.line(v, (x * 2, 0), (x * 2, h * 2), c, 1); cv2.putText(v, str(x), (x * 2 + 2, 14), 0, 0.4, c, 1, cv2.LINE_AA) if x % 40 == 0 else None
    for y in range(0, h, 20):
        c = (255, 0, 255) if y % 100 == 0 else (140, 0, 140)
        cv2.line(v, (0, y * 2), (w * 2, y * 2), c, 1); cv2.putText(v, str(y), (2, y * 2 - 2), 0, 0.4, c, 1, cv2.LINE_AA) if y % 40 == 0 else None
    cv2.imwrite(out, cv2.cvtColor(v, cv2.COLOR_RGB2BGR)); return out

# ------------------------------------------------------------------ contorno REAL dente a dente (Segment Anything)
def _reamostra(poly, n=46):
    """mesmo número de pontos do contorno() e começando no canto de cima/esquerda, sentido horário — dá para transformar um no outro."""
    p = np.asarray(poly, np.float32)
    if cv2.contourArea(p) < 0: p = p[::-1]                     # orientação de imagem: área positiva = horário
    x0, y0 = p.min(0); k = int(np.argmin((p[:, 0] - x0) ** 2 * 0.5 + (p[:, 1] - y0) ** 2)); p = np.roll(p, -k, 0)
    seg = np.linalg.norm(np.diff(np.vstack([p, p[:1]]), axis=0), axis=1); cum = np.concatenate([[0], np.cumsum(seg)])
    s = np.linspace(0, cum[-1], n, endpoint=False); q = np.vstack([p, p[:1]])
    return np.stack([np.interp(s, cum, q[:, 0]), np.interp(s, cum, q[:, 1])], 1).astype(np.float32)

def reais(img):
    """Igual ao mapear(), mas com o contorno de verdade de cada dente (IA Segment Anything + malha do rosto).
    Devolve dict(ok, dentes, formas, desenho, meio, ...) ou dict(ok=False) — aí use mapear()."""
    try:
        import ia
        u8 = np.clip(img, 0, 255).astype(np.uint8); ms = ia.dentes_sam(u8); M = ia.malha(u8)
    except Exception as e:
        return dict(ok=False, erro=str(e))
    if M is None or len(ms) < 4: return dict(ok=False)
    Pm = M[0]; mx = float(np.mean([Pm[0, 0], Pm[13, 0], Pm[164, 0], Pm[2, 0]]))
    polys = []
    for m in ms:
        cs, _ = cv2.findContours(m.astype(np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); c = max(cs, key=cv2.contourArea).reshape(-1, 2).astype(np.float32)
        c = cv2.approxPolyDP(c, 0.8, True).reshape(-1, 2).astype(np.float32); polys.append(c)
    esq = sorted([p for p in polys if p[:, 0].mean() < mx], key=lambda p: -p[:, 0].mean())    # lado direito do paciente: 11, 12, 13...
    dir_ = sorted([p for p in polys if p[:, 0].mean() >= mx], key=lambda p: p[:, 0].mean())  # lado esquerdo: 21, 22, 23...
    teeth, formas = [], {}
    for lado, lista in ((FDI_D, esq), (FDI_E, dir_)):
        for n, p in enumerate(lista[:4], 1):
            f = lado[n]; x0, y0 = p.min(0); x1, y1 = p.max(0)
            teeth.append((f, float(x0), float(x1), float(y0), float(y1))); formas[f] = _reamostra(p)
    if not all(f in formas for f in ('11', '21', '12', '22')): return dict(ok=False)
    des, wcd, hcd, tpc = _idealiza(teeth, mx)
    xs = [t[1] for t in teeth] + [t[2] for t in teeth]
    return dict(ok=True, dentes=teeth, formas=formas, desenho=des, meio=mx, largura_central=wcd, altura_central=hcd,
                boca=(mx, float(tpc + hcd * 0.5)), extremos=(min(xs), max(xs)), real=True)

def conferencia_real(img, mp, out):
    """Conferência do contorno real: boca ampliada com cada dente contornado e numerado."""
    v = np.clip(img, 0, 255).astype(np.uint8).copy()
    for f, q in mp.get('formas', {}).items():
        cv2.polylines(v, [np.round(q * 4).astype(np.int32)], True, (255, 230, 150), 2, cv2.LINE_AA, shift=2)
        cv2.putText(v, f, (int(q[:, 0].mean() - 9), int(q[:, 1].min() - 6)), 0, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
    x0, x1 = mp['extremos']; cx, cy = mp['boca']; w = (x1 - x0) * 1.35
    v = v[int(max(0, cy - w * 0.4)):int(cy + w * 0.4), int(max(0, cx - w / 2)):int(cx + w / 2)]
    v = cv2.resize(v, None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC); cv2.imwrite(out, cv2.cvtColor(v, cv2.COLOR_RGB2BGR)); return out
