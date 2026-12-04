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
    PAL = ia.transcrever_fala(VID); json.dump(PAL, open(pal_cache, 'w'), ensure_ascii=False)
if '--palavras' in sys.argv:
    print(json.dumps({'palavras': PAL, 'duracao': inf['dur'], 'arquivo': pal_cache}, ensure_ascii=False)); sys.exit()
norm = lambda s: re.sub(r'[^\wà-ú]', '', s.lower())
for w in PAL:
    for a, b in (cfg.get('correcoes') or {}).items():
        if norm(w['w']) == norm(a): w['w'] = b
T_IN = float(cfg.get('inicio', 0.0)); T_OUT = float(cfg.get('fim', inf['dur'])); DUR = T_OUT - T_IN
EF = cfg.get('efeitos', []); avisos = []
GOLD = (226, 190, 120); CREAM = (244, 236, 220); WHITE = (255, 255, 255)
DEST = {norm(d) for d in cfg.get('destaques', [])}

# ------------------------------------------------------------------ legenda palavra por palavra
F_CAP = fonte('Montserrat', 64, 900); F_DEST = fonte('PlayfairDisplay-Italic', 100, 900); F_IMP = fonte('Anton', 124)
IMP = {norm(d) for d in cfg.get('impacto', [])}
Y_CAP = 1480
F_DISC = fonte('Montserrat', 50, 700); Y_DISC = 1510
PAL_INI = {id(w): w for k, w in enumerate(PAL) if k == 0 or (PAL[k - 1]['w'][-1:] in '.!?')}   # palavra que começa frase
def blocos(pal):
    out, cur = [], []
    for k, w in enumerate(pal):
        esp = lambda x: norm(x['w']) in DEST or norm(x['w']) in IMP
        if cur and (len(cur) >= 3 or w['t0'] - cur[-1]['t1'] > 0.35 or esp(w) or esp(cur[-1]) or cur[-1]['w'][-1:] in '.!?,'):
            out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    return out
BL = [b for b in blocos(PAL) if b[-1]['t1'] > T_IN and b[0]['t0'] < T_OUT]

# ------------------------------------------------------------------ legenda EDITORIAL (legenda_estilo: "editorial")
# Palavra-chave grande em serifada creme (DM Serif Display) + linhas finas em Inter Bold branca (formato A),
# ou uma linha só centralizada (formato B). Cada palavra aparece quando é falada, saindo do desfoque.
ED_STOP = set('a o e é as os um uma uns umas de do da dos das no na nos nas em ao aos à às pra pro pras pros para por pelo pela '
              'que se com sem mas ou nem já só tão muito mais menos bem eu tu ele ela nós eles elas me te lhe nos vos meu minha seu sua '
              'teu tua isso isto esse essa este esta aquele aquela aqui ali lá então quando como onde porque pois foi era é ser ter tem '
              'estou está estava vai vou você vocês gente também ainda até sempre nunca agora assim tipo né'.split())
ED_LIGA = set('a o e as os um uma de do da dos das no na nos nas em ao à pra para por pelo pela que se com sem mas ou meu minha seu sua '
              'eu ela ele me te nos o'.split())                          # palavras que não podem ficar sozinhas no fim do bloco
ED_FORTE = set('sorriso sorrisos autoridade autoestima naturalidade transformação resultado resultados confiança elegante forte madura '
               'identidade essência famosa imagem espelho futuro amei incrível perfeito perfeita lindo linda harmonia harmônica proporção '
               'detalhes precisão evoluir refinar elevar profissional diferente sutil versão objetivo modelo estilo design moda '
               'personalidade segurança emoção felicidade feliz natural beleza'.split())
ED_W, ED_SAFE = 845, (70, 950)
ED_NOMES = {norm(n) for n in cfg.get('nomes_proprios', [])}   # nomes que ficam com letra maiúscula
ED_CREAM = (250, 243, 236)
def _ed_fontes():
    return fonte('DMSerifDisplay-Regular', 158), fonte('Inter', 57, 700), fonte('Inter', 62, 700)
def _ed_limpa(w, ini):
    s = w['w'].strip().strip('.,!?;:…"“”\'()')
    if not s: return ''
    tem_maiuscula_dentro = any(c.isupper() for c in s[1:])                         # WhatsApp, iPhone: nome próprio, mantém
    if s.isupper() and len(s) > 1 and not s.isdigit(): s = s.lower()
    elif not tem_maiuscula_dentro and norm(s) not in ED_NOMES: s = s.lower()
    if ini: s = s[0].upper() + s[1:]
    return s
def _ed_nota(s):
    n = norm(s);
    if not n or n in ED_STOP: return 0
    v = max(0, len(n) - 3) + (4 if n in ED_FORTE else 0) + (5 if any(c.isdigit() for c in s) else 0)
    return v
def _ed_trk(ft, s, trk):                                                            # largura com espaçamento entre letras
    return sum(ft.getlength(c) for c in s) + trk * ft.size * max(0, len(s) - 1) if s else 0
def _ed_linha(ft, ws, trk=-0.01):
    esp = ft.getlength(' '); return sum(_ed_trk(ft, s, trk) for s in ws) + esp * max(0, len(ws) - 1)
def ed_blocos(pal):
    """quebra a fala em blocos: até 6 palavras / 2,4 s; termina em ponto, pausa > 0,35 s ou vírgula depois de 3 palavras."""
    ws = [w for w in pal if w['w'].strip(' .,!?…') and w['t1'] > T_IN and w['t0'] < T_OUT]
    out, cur = [], []
    for k, w in enumerate(ws):
        if cur:
            fim = cur[-1]['w'].rstrip()[-1:] in '.!?…' or w['t0'] - cur[-1]['t1'] > 0.35 or len(cur) >= 6 or w['t1'] - cur[0]['t0'] > 2.4 \
                  or (cur[-1]['w'].rstrip()[-1:] == ',' and len(cur) >= 3)
            if fim: out.append(cur); cur = []
        cur.append(w)
    if cur: out.append(cur)
    for k in range(len(out) - 1):                                                 # sem palavra órfã: ligação passa pro bloco seguinte
        while len(out[k]) > 1 and norm(out[k][-1]['w']) in ED_LIGA and out[k][-1]['w'].rstrip()[-1:] not in '.!?,' \
                and out[k + 1][0]['t0'] - out[k][-1]['t1'] < 0.5 and len(out[k + 1]) < 6:
            out[k + 1].insert(0, out[k].pop())
    j = 0
    while j < len(out):                                                           # bloco de 1 palavra junta com o vizinho mais perto
        if len(out[j]) == 1 and len(out) > 1:
            ga = out[j][0]['t0'] - out[j - 1][-1]['t1'] if j > 0 else 9
            gb = out[j + 1][0]['t0'] - out[j][0]['t1'] if j + 1 < len(out) else 9
            if j > 0 and ga <= gb and len(out[j - 1]) < 7 and ga < 0.8: out[j - 1] += out.pop(j); continue
            if j + 1 < len(out) and gb < 0.8 and len(out[j + 1]) < 7: out[j + 1] = out.pop(j) + out[j]; continue
        j += 1
    return out
def ed_layout():
    FB, FS, F1 = _ed_fontes(); res = []; seguidos = 0
    zonas = globals().get('LEG_ZONAS', [])
    inicios = {id(w) for w in PAL_INI.values()}
    def zona(t): return next((z for z in zonas if z['t0'] <= t < z['t1']), None)
    fila = ed_blocos(PAL)
    while fila:
        bl = fila.pop(0); z = zona(bl[0]['t0'])
        txt = [_ed_limpa(w, id(w) in inicios) for w in bl]
        pares = [(w, s) for w, s in zip(bl, txt) if s]
        if not pares: continue
        bl, txt = [p[0] for p in pares], [p[1] for p in pares]
        notas = [_ed_nota(s) for s in txt]; k = int(np.argmax(notas))
        pode_a = (not (z and z.get('so_b'))) and seguidos < 3 and notas[k] >= 7 and len(norm(txt[k])) <= 13 and k <= 3 and len(txt) - k - 1 <= 4
        if pode_a:
            seguidos += 1
            big = txt[k].lower() if k or id(bl[0]) not in inicios else txt[k].lower()
            fb = FB
            while _ed_trk(fb, big, -0.03) > ED_W and fb.size > 90: fb = fonte('DMSerifDisplay-Regular', fb.size - 6)
            antes, depois = txt[:k], txt[k + 1:]
            if antes and id(bl[0]) in inicios: antes[0] = antes[0][0].upper() + antes[0][1:]
            res.append({'tipo': 'A', 'pal': bl, 'k': k, 'antes': antes, 'big': big, 'depois': depois, 'fb': fb, 'z': z})
        else:
            seguidos = 0
            if len(txt) > 5 or _ed_linha(F1, txt) > ED_W:                         # não diminui a letra: divide o bloco
                m = len(bl) // 2; fila.insert(0, bl[m:]); fila.insert(0, bl[:m]); continue
            res.append({'tipo': 'B', 'pal': bl, 'txt': txt, 'z': z})
    for i, b in enumerate(res):                                                   # quanto tempo cada bloco fica na tela
        fim = b['pal'][-1]['t1']; nx = res[i + 1]['pal'][0]['t0'] - 0.03 if i + 1 < len(res) else fim + 0.6
        b['t0'] = b['pal'][0]['t0'] - 0.03; b['t1'] = nx if nx - fim < 0.7 else fim + 0.35
    return res
ED = None; _ED_CACHE = {}
def _ed_palavra_img(s, ft, cor, trk, stroke=0):
    k = (s, ft.path if hasattr(ft, 'path') else id(ft), ft.size, cor, stroke)
    if k in _ED_CACHE: return _ED_CACHE[k]
    w = int(_ed_trk(ft, s, trk)) + 40; h = int(ft.size * 1.45) + 40
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 20
    for c in s:
        d.text((x, 20 + ft.size * 1.05), c, font=ft, fill=cor + (255,), anchor='ls', stroke_width=stroke, stroke_fill=cor + (255,))
        x += ft.getlength(c) + trk * ft.size
    _ED_CACHE[k] = im; return im
def legenda_editorial(f, t, y=None):
    global ED
    if ED is None: ED = ed_layout()
    b = next((b for b in ED if b['t0'] <= t < b['t1'] + 0.12), None)
    if not b: return f
    FB, FS, F1 = _ed_fontes(); z = b['z']; yc = (z or {}).get('y') or y or cfg.get('legenda_y', 1190)
    itens = []                                                                     # (img, x, y_topo, palavra)
    if b['tipo'] == 'A':
        fb = b['fb']; big_w = _ed_trk(fb, b['big'], -0.03)
        la = _ed_linha(FS, b['antes']); ld = _ed_linha(FS, b['depois'])
        x0 = 0; x1 = big_w; xa = 0; xd = big_w - ld                                # linha de cima alinhada à esquerda, de baixo à direita
        L_ = min(xa, xd, 0); R_ = max(xa + la, x1, xd + ld); off = W / 2 - (L_ + R_) / 2
        off = min(max(off, ED_SAFE[0] - L_), ED_SAFE[1] - R_)
        hs, hb = FS.size * 1.15, fb.size * 1.0
        alt = (hs if b['antes'] else 0) + hb + (hs if b['depois'] else 0); ytop = yc - alt / 2
        y_ = ytop; x = off + xa; idx = 0
        for s in b['antes']:
            itens.append((_ed_palavra_img(s, FS, (255, 255, 255), -0.01), x, y_ - 20, b['pal'][idx])); x += _ed_trk(FS, s, -0.01) + FS.getlength(' '); idx += 1
        y_ += hs if b['antes'] else 0
        itens.append((_ed_palavra_img(b['big'], fb, ED_CREAM, -0.03, 2), off, y_ - 20 - fb.size * 0.18, b['pal'][b['k']])); idx = b['k'] + 1
        y_ += hb; x = off + xd
        for s in b['depois']:
            itens.append((_ed_palavra_img(s, FS, (255, 255, 255), -0.01), x, y_ - 20, b['pal'][idx])); x += _ed_trk(FS, s, -0.01) + FS.getlength(' '); idx += 1
    else:
        lw = _ed_linha(F1, b['txt']); x = W / 2 - lw / 2
        for s, w in zip(b['txt'], b['pal']):
            itens.append((_ed_palavra_img(s, F1, (255, 255, 255), -0.01), x, yc - F1.size * 0.6 - 20, w)); x += _ed_trk(F1, s, -0.01) + F1.getlength(' ')
    sai = 1 - P(t, b['t1'], b['t1'] + 0.12)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    for im, x, y_, w in itens:
        u = P(t, w['t0'] - 0.03, w['t0'] - 0.03 + 0.22)
        if u <= 0: continue
        e_ = eio(u); r = 9 * (1 - e_)
        im2 = im.filter(ImageFilter.GaussianBlur(r)) if r > 0.4 else im
        a = e_ * sai
        if a < 1: im2 = im2.copy(); im2.putalpha(im2.split()[3].point(lambda q, a=a: int(q * a)))
        L.alpha_composite(im2, (int(x - 20), int(y_)))
    bb = L.getbbox()
    if not bb: return f
    x0, y0, x1, y1 = max(0, bb[0] - 30), max(0, bb[1] - 30), min(W, bb[2] + 30), min(H, bb[3] + 34)
    reg = L.crop((x0, y0, x1, y1)); sh = Image.new('RGBA', reg.size, (0, 0, 0, 0))
    sh.putalpha(reg.split()[3].point(lambda q: int(q * 0.8))); sh = sh.filter(ImageFilter.GaussianBlur(10))
    S = Image.new('RGBA', (W, H), (0, 0, 0, 0)); S.alpha_composite(sh, (x0, y0 + 4)); S.alpha_composite(L)
    return textos_rgba(f, S)
def manchete(f, t):
    """Manchete opcional no começo (cfg "manchete": {"texto": "...", "ate": 10}): Plus Jakarta Sans ExtraBold preta numa caixa branca."""
    m = cfg.get('manchete')
    if not m or not m.get('texto'): return f
    alvo = m.get('ate', 10.0); cand = [w['t0'] for w in PAL if 8.5 <= w['t0'] <= 10.5]
    fim = min(cand, key=lambda x: abs(x - alvo)) if cand and 'ate' not in m else alvo
    t0 = m.get('de', 0.25)
    if t < t0 or t > fim + 0.3: return f
    ft = fonte('PlusJakartaSans', 64, 800); pal = m['texto'].split(); linhas, cur = [], []
    for p in pal:
        if cur and ft.getlength(' '.join(cur + [p])) > ED_W - 60: linhas.append(' '.join(cur)); cur = []
        cur.append(p)
    linhas.append(' '.join(cur)); y = m.get('y', 330); a = eio(P(t, t0, t0 + 0.3)) * (1 - P(t, fim, fim + 0.25))
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L); lh = 82
    for i, s in enumerate(linhas):
        tw = ft.getlength(s); yy = y + i * lh; dy = 30 * (1 - eio(P(t, t0, t0 + 0.35)))
        d.rectangle((W / 2 - tw / 2 - 26, yy - lh / 2 + dy, W / 2 + tw / 2 + 26, yy + lh / 2 + dy), fill=(255, 255, 255, int(255 * a)))
        d.text((W / 2, yy + dy), s, font=ft, fill=(0, 0, 0, int(255 * a)), anchor='mm')
    return textos_rgba(f, L)

def legenda(f, t):
    """Legenda estilo do pacote: a frase aparece inteira, as palavras já faladas em branco e as próximas apagadinhas.
    Palavra em `destaques` = sozinha, dourada, itálica minúscula. Palavra em `impacto` = sozinha, dourada, condensada maiúscula."""
    if not cfg.get('legenda', True): return f
    if cfg.get('legenda_estilo') == 'editorial': return legenda_editorial(f, t)
    bl = next((b for b in BL if b[0]['t0'] - 0.05 <= t < (b[-1]['t1'] + 0.25)), None)
    if not bl: return f
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if cfg.get('legenda_estilo') == 'discreta':          # modelos 1 e 2: legenda pequena, frase normal, sem caixa alta (como a referência)
        txt = ' '.join(w['w'] for w in bl if w['w']).strip()
        if not txt: return f
        txt = txt[0].upper() + txt[1:] if bl[0] is PAL_INI.get(id(bl[0])) else txt
        ft = F_DISC
        while ft.getlength(txt) > W - 160 and ft.size > 30: ft = fonte('Montserrat', ft.size - 2, 700)
        tw = int(ft.getlength(txt)) + 60; th = ft.size * 2 + 20
        sh = Image.new('RGBA', (tw, th), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((tw / 2, th / 2 + 3), txt, font=ft, fill=(0, 0, 0, 170), anchor='mm')
        sh = sh.filter(ImageFilter.GaussianBlur(4)); ImageDraw.Draw(sh).text((tw / 2, th / 2), txt, font=ft, fill=(255, 255, 255, 255), anchor='mm')
        L.alpha_composite(sh, (int(W / 2 - tw / 2), int(Y_DISC - th / 2)))
        return textos_rgba(f, L)
    Y_CAP = 1790 if any(e['tipo'] == 'moldura' and e.get('t0', T_IN) <= t < e.get('t1', T_OUT) for e in EF) else globals()['Y_CAP']
    if len(bl) == 1 and norm(bl[0]['w']) in DEST:
        d.text((W / 2, Y_CAP), bl[0]['w'].strip('.,!?').lower(), font=F_DEST, fill=GOLD + (255,), anchor='mm', stroke_width=4, stroke_fill=(40, 28, 12, 255))
    elif len(bl) == 1 and norm(bl[0]['w']) in IMP:
        d.text((W / 2, Y_CAP), bl[0]['w'].strip('.,!?').upper(), font=F_IMP, fill=GOLD + (255,), anchor='mm', stroke_width=4, stroke_fill=(40, 28, 12, 255))
    else:
        pals = [w['w'].strip(',').upper() for w in bl]; ft = F_CAP
        while ft.getlength(' '.join(pals)) > W - 100 and ft.size > 34: ft = fonte('Montserrat', ft.size - 4, 900)
        x = W / 2 - ft.getlength(' '.join(pals)) / 2
        for w, s_ in zip(bl, pals):
            al = 255 if w['t0'] <= t else 110
            d.text((x, Y_CAP), s_, font=ft, fill=(255, 255, 255, al), anchor='lm', stroke_width=5, stroke_fill=(0, 0, 0, int(al * 0.9)))
            x += ft.getlength(s_ + ' ')
    return textos_rgba(f, L)
def textos_rgba(f, L):
    bb = L.getbbox()                                   # só a área com texto (muito mais rápido que a tela inteira)
    if not bb: return f
    x0, y0, x1, y1 = bb; a = np.asarray(L.crop(bb), np.float32); m = a[..., 3:4] / 255
    f = np.array(f, np.float32, copy=True); f[y0:y1, x0:x1] = f[y0:y1, x0:x1] * (1 - m) + a[..., :3] * m
    return f

# ------------------------------------------------------------------ apoio
PRECISA_MASCARA = any(e['tipo'] in ('texto_atras', 'moldura', 'adesivo', 'lupa', 'orbita') for e in EF)
REC = ia.RecorteVideo() if PRECISA_MASCARA else None          # recorte feito pra vídeo: estável quadro a quadro, pega roupa clara e cabelo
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
    cor = tuple(cor)
    """Palavra gigante atrás da pessoa (a pessoa fica na frente)."""
    if a <= 0: return f
    ft = fonte('Anton', tam); L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    while ft.getlength(texto) > W * 1.02 and tam > 120: tam -= 10; ft = fonte('Anton', tam)
    d.text((W / 2, y), texto, font=ft, fill=cor + (int(235 * a),), anchor='mm')
    if sub: d.text((W / 2, y - tam * 0.62), sub, font=fonte('Montserrat', 34, 800), fill=GOLD + (int(255 * a),), anchor='mm')
    arr = np.asarray(L, np.float32); al = arr[..., 3:4] / 255 * (1 - mask[..., None])
    return f * (1 - al) + arr[..., :3] * al
def checklist_pilulas(f, e, t):
    """Checklist em pílulas (padrão): cada item entra como uma etiqueta branca arredondada, com check preto que se desenha,
    no momento em que é falado — empilhadas do lado, como nos stories."""
    t0, t1 = e['t0'], e['t1']; its = e['itens']; ft = fonte('Poppins-Bold', 40)
    x0, y0, gap = e.get('x', 80), e.get('y', 380 if cfg.get('legenda_estilo') == 'editorial' else 1060), 100; sai = P(t, t1 - 0.35, t1)
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if e.get('titulo'):
        a = ent(t, t0) * (1 - sai); tt = e['titulo']
        d.text((x0 + 4, y0 - 26), tt, font=fonte('Montserrat', 30, 700), fill=(0, 0, 0, int(110 * a)), anchor='ls')
        d.text((x0 + 2, y0 - 28), tt, font=fonte('Montserrat', 30, 700), fill=(255, 255, 255, int(255 * a)), anchor='ls')
    for k, (txt, tk) in enumerate(its):
        if t < tk - 0.02: continue
        u = P(t, tk - 0.02, tk + 0.33); ob = 1 + 2.4 * (u - 1) ** 3 + 1.4 * (u - 1) ** 2      # pulinho de entrada
        so = P(t, t1 - 0.35 + 0.06 * (len(its) - 1 - k), t1)                                  # sai de baixo pra cima
        a = min(1, u * 2.5) * (1 - so); sc = (0.6 + 0.4 * ob) * (1 - 0.15 * so)
        tw = int(ft.getlength(txt)) + 130; ph = 78
        Pl = Image.new('RGBA', (tw + 20, ph + 24), (0, 0, 0, 0)); pd = ImageDraw.Draw(Pl)
        sh = Image.new('RGBA', Pl.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rounded_rectangle((10, 16, 10 + tw, 16 + ph), 39, fill=(0, 0, 0, 90))
        Pl.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)))
        pd.rounded_rectangle((10, 10, 10 + tw, 10 + ph), 39, fill=(255, 255, 255, 240))
        cx, cy = 10 + 43, 10 + ph // 2; pd.ellipse((cx - 27, cy - 27, cx + 27, cy + 27), fill=(20, 20, 20, 255))
        v = P(t, tk + 0.08, tk + 0.38); a1, b1, c1 = (cx - 12, cy + 1), (cx - 3, cy + 10), (cx + 14, cy - 10)
        if v > 0:
            if v < 0.45: pd.line([a1, (a1[0] + (b1[0] - a1[0]) * v / 0.45, a1[1] + (b1[1] - a1[1]) * v / 0.45)], fill=(255, 255, 255, 255), width=6)
            else:
                w_ = (v - 0.45) / 0.55; pd.line([a1, b1, (b1[0] + (c1[0] - b1[0]) * w_, b1[1] + (c1[1] - b1[1]) * w_)], fill=(255, 255, 255, 255), width=6, joint='curve')
        pd.text((10 + 88, cy + 1), txt, font=ft, fill=(20, 20, 20, 255), anchor='lm')
        if sc != 1: Pl = Pl.resize((max(1, int(Pl.width * sc)), max(1, int(Pl.height * sc))), Image.LANCZOS)
        if a < 1: Pl.putalpha(Pl.split()[3].point(lambda q, a=a: int(q * a)))
        dx = int(-40 * (1 - ob))
        L.alpha_composite(Pl, (int(x0 - 10 + dx), int(y0 + gap * k - 10 + (ph + 24) * (1 - sc) / 2)))
    return textos_rgba(f, L)

def checklist3d(f, e, t):
    """Checklist 3D: cartão de vidro fosco (o fundo aparece desfocado atrás), borda dourada, inclinado em perspectiva,
    flutuando; entra girando; cada item vira (flip) quando é falado, com o check dourado se desenhando e brilhando."""
    t0, t1 = e['t0'], e['t1']; its = e['itens']; CW_, RH = 640, 92; CH_ = 150 + RH * len(its) + 26
    u_in = P(t, t0, t0 + 0.7); u_out = P(t, t1 - 0.35, t1)
    if u_in <= 0 or u_out >= 1: return f
    ob = lambda u: 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2                      # entra passando um pouco e volta
    yaw = 70 * (1 - ob(u_in)) - 13 + 2.0 * math.sin((t - t0) * 1.3) + 25 * eio(u_out)
    pitch = 7 + 1.5 * math.sin((t - t0) * 1.7); flut = 7 * math.sin((t - t0) * 1.9)
    # ---- face do cartão (RGBA)
    C = Image.new('RGBA', (CW_, CH_), (0, 0, 0, 0)); d = ImageDraw.Draw(C)
    d.rounded_rectangle((0, 0, CW_ - 1, CH_ - 1), 34, fill=(22, 19, 16, 120))
    g = Image.new('L', (CW_, CH_), 0); gd = ImageDraw.Draw(g)                         # reflexo de vidro no topo
    for yy in range(70): gd.line((0, yy, CW_, yy), fill=int(46 * (1 - yy / 70)))
    m = Image.new('L', (CW_, CH_), 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, CW_ - 1, CH_ - 1), 34, fill=255)
    C.alpha_composite(Image.merge('RGBA', (Image.new('L', (CW_, CH_), 255),) * 3 + (Image.fromarray(np.minimum(np.asarray(g), np.asarray(m))),)))
    d.rounded_rectangle((1, 1, CW_ - 2, CH_ - 2), 33, outline=(236, 205, 140, 230), width=3)
    d.text((44, 78), e.get('titulo', '').strip() or ' ', font=fonte('PlayfairDisplay-Italic', 52), fill=(255, 255, 255, 255), anchor='ls')
    d.line((46, 104, 46 + 110 * eio(P(t, t0 + 0.3, t0 + 0.9)), 104), fill=(236, 205, 140, 255), width=3)
    for k, (txt, tk) in enumerate(its):
        y0 = 132 + RH * k; ok = t >= tk; fl = eio(P(t, tk - 0.05, tk + 0.35)) if ok else 0
        R = Image.new('RGBA', (CW_ - 40, RH - 10), (0, 0, 0, 0)); rd = ImageDraw.Draw(R)
        rd.rounded_rectangle((0, 0, R.width - 1, R.height - 1), 22, fill=(255, 255, 255, 26 + int(30 * fl)))
        cx, cy, rr = 44, R.height // 2, 24
        if ok:
            rd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(226, 186, 104, 255)); rd.ellipse((cx - rr + 4, cy - rr + 3, cx + rr - 6, cy - 2), fill=(246, 220, 160, 120))
            pts = [(cx - 11, cy + 1), (cx - 3, cy + 9), (cx + 12, cy - 9)]; v = P(t, tk, tk + 0.3)
            if v < 0.45: rd.line([pts[0], (pts[0][0] + (pts[1][0] - pts[0][0]) * v / 0.45, pts[0][1] + (pts[1][1] - pts[0][1]) * v / 0.45)], fill=(30, 24, 16, 255), width=6)
            else:
                w_ = (v - 0.45) / 0.55; rd.line([pts[0], pts[1], (pts[1][0] + (pts[2][0] - pts[1][0]) * w_, pts[1][1] + (pts[2][1] - pts[1][1]) * w_)], fill=(30, 24, 16, 255), width=6, joint='curve')
        else: rd.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), outline=(255, 255, 255, 120), width=3)
        rd.text((cx + 46, cy + 2), txt, font=fonte('Poppins-Bold', 40), fill=(255, 255, 255, 255 if ok else 140), anchor='lm')
        if 0 < fl < 1:                                                                # o item vira (flip) quando é falado
            R = R.resize((R.width, max(2, int(R.height * (0.15 + 0.85 * fl)))), Image.LANCZOS)
        C.alpha_composite(R, (20, int(y0 + (RH - 10 - R.height) / 2)))
        if ok and fl < 1:                                                             # brilho do check
            gl = Image.new('RGBA', (140, 140), (0, 0, 0, 0)); ImageDraw.Draw(gl).ellipse((20, 20, 120, 120), fill=(255, 215, 140, int(150 * (1 - fl))))
            C.alpha_composite(gl.filter(ImageFilter.GaussianBlur(18)), (20 + cx - 70, int(y0 + (RH - 10) / 2 - 70)))
    sx = (t - t0 - 0.15) / 0.9                                                         # faixa de luz passando na entrada
    if 0 < sx < 1:
        sh = Image.new('L', (CW_, CH_), 0); x_ = -200 + (CW_ + 400) * sx
        ImageDraw.Draw(sh).polygon([(x_, 0), (x_ + 90, 0), (x_ - 60, CH_), (x_ - 150, CH_)], fill=70)
        sh = Image.fromarray(np.minimum(np.asarray(sh.filter(ImageFilter.GaussianBlur(14))), np.asarray(m)))
        C.alpha_composite(Image.merge('RGBA', (Image.new('L', (CW_, CH_), 255),) * 3 + (sh,)))
    # ---- perspectiva 3D
    cx_, cy_ = e.get('x', W / 2), e.get('y', 1165) + flut; a, b = math.radians(yaw), math.radians(pitch); Dp = 1500.0; sc = 0.92 + 0.08 * ob(u_in)
    def pj(x, y):
        X, Y = (x - CW_ / 2) * sc, (y - CH_ / 2) * sc
        Xr, Zr = X * math.cos(a), X * math.sin(a); Yr, Zr = Y * math.cos(b) - Zr * math.sin(b), Y * math.sin(b) + Zr * math.cos(b)
        k_ = Dp / (Dp + Zr); return [cx_ + Xr * k_, cy_ + Yr * k_]
    dst = np.float32([pj(0, 0), pj(CW_, 0), pj(CW_, CH_), pj(0, CH_)])
    x0, y0 = np.floor(dst.min(0)).astype(int) - 40; x1, y1 = np.ceil(dst.max(0)).astype(int) + 60
    x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if x1 <= x0 or y1 <= y0: return f
    M_ = cv2.getPerspectiveTransform(np.float32([[0, 0], [CW_, 0], [CW_, CH_], [0, CH_]]), dst - np.float32([x0, y0]))
    face = cv2.warpPerspective(np.asarray(C, np.float32), M_, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    forma = cv2.warpPerspective(np.asarray(m, np.float32) / 255, M_, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR)
    alpha = (1 - eio(u_out)) * min(1, u_in * 3)
    reg = f[y0:y1, x0:x1].astype(np.float32)
    somb = cv2.GaussianBlur(np.roll(forma, (26, 10), (0, 1)), (0, 0), 16)[..., None] * 0.45 * alpha
    reg = reg * (1 - somb)                                                            # sombra embaixo do cartão
    fosco = cv2.GaussianBlur(reg, (0, 0), 16)                                         # vidro fosco: o fundo desfocado atrás
    fm = forma[..., None] * alpha; reg = reg * (1 - fm) + fosco * fm
    fa = face[..., 3:4] / 255 * alpha; reg = reg * (1 - fa) + face[..., :3] * fa
    f = np.array(f, np.float32, copy=True); f[y0:y1, x0:x1] = reg
    return f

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
def boca_video():
    """centro e largura da boca do dentista no quadro (pelos olhos)."""
    r = rosto_video()
    if r.get('nota', 0) >= 3: (ex, ey), d = r['olhos'], r['dist']; return ex, ey + 1.0 * d, 1.05 * d
    x, y, w, h = r['box']; return x + w / 2, y + h * 0.78, w * 0.45
def textura_carimbo(w, h, seed=3):
    rng = np.random.default_rng(seed); n = rng.random((h // 4 + 1, w // 4 + 1)).astype(np.float32)
    n = cv2.resize(n, (w, h), interpolation=cv2.INTER_LINEAR); n = cv2.GaussianBlur(n, (0, 0), 1.2)
    return np.clip((n - 0.18) * 1.8, 0.25, 1.0)                     # falhas de tinta

# pré-carregados
for e in EF:
    if e['tipo'] == 'moldura' and e.get('fundo'):
        e['_le'] = Leitor(Pth(e['fundo']), e.get('fundo_inicio', 0.5)) if eh_video(Pth(e['fundo'])) else None
        if not e['_le']: e['_img'] = np.asarray(ImageOps.fit(foto(Pth(e['fundo'])), (W, H)), np.float32)
    if e['tipo'] == 'adesivo':                       # fundo: prints/fotos empilhados que rolam (como o feed do Instagram)
        fs = e.get('fundo', [])
        if isinstance(fs, str): fs = [fs]
        tiles = []
        for p_ in fs:
            im = foto(Pth(p_)); sc = W / im.width; tiles.append(np.asarray(im.resize((W, max(1, int(im.height * sc)))), np.float32))
        e['_faixa'] = np.concatenate(tiles, 0) if tiles else np.zeros((H, W, 3), np.float32) + 30
    if e['tipo'] == 'lupa' and e.get('foto'): e['_foto'] = np.asarray(foto_quadrada(e['foto'], 420), np.float32)
    if e['tipo'] == 'orbita':                        # cards padronizados: sorriso no centro, mesma escala, foto ruim melhorada
        import rosto as RO
        e['_fotos'] = []
        for p_ in e.get('fotos', [])[:12]:
            try: q = Image.fromarray(RO.card_sorriso(Pth(p_), 220, melhorar=not e.get('vida'), vida=bool(e.get('vida'))))
            except Exception: q = foto_quadrada(p_, 220)
            L = Image.new('RGBA', (240, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
            d.rounded_rectangle((0, 0, 239, 239), 20, fill=(255, 255, 255, 255)); m = Image.new('L', (220, 220), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, 219, 219), 15, fill=255); L.paste(q.convert('RGBA'), (10, 10), m)
            e['_fotos'].append(np.asarray(L, np.float32))
TRK = None                                           # rastreio do rosto e das mãos quadro a quadro (órbita 3D)
if any(e['tipo'] == 'orbita' for e in EF):
    import rosto as RO; TRK = RO.Rastreador()
_tr = {'d': None, 'anc': None, 'mao': None}
def rastreia(f, t):
    d = TRK.quadro(cv2.resize(f.astype(np.uint8), (540, 960)), t * 1000)
    if d['rosto'] is not None: d['rosto'] = d['rosto'] * 2
    d['maos'] = [m * 2 for m in d['maos']]; _tr['d'] = d
    if d['maos']:                                     # palma (ponto 9) da mão mais alta
        _tr['mao'] = min((m[9, :2] for m in d['maos']), key=lambda q: q[1])
def ancora():
    """centro da órbita: logo abaixo do queixo, acompanhando a cabeça (posição, tamanho e inclinação)."""
    d = _tr['d']; P_ = d['rosto'] if d else None
    if P_ is not None:
        fw = float(np.linalg.norm(P_[454, :2] - P_[234, :2])); fh = float(P_[152, 1] - P_[10, 1])
        a = np.array([(P_[234, 0] + P_[454, 0]) / 2, P_[152, 1] + 0.95 * fh, fw, math.atan2(P_[263, 1] - P_[33, 1], P_[263, 0] - P_[33, 0]), P_[13, 1]], np.float32)
    else:
        x, y, w, h = rosto_video()['box']; a = np.array([x + w / 2, y + h * 2.1, w * 0.95, 0.0, y + h * 0.8], np.float32)
    _tr['anc'] = a if _tr['anc'] is None else _tr['anc'] * 0.7 + a * 0.3
    return _tr['anc']
def card3d(f, img, cs, a, brilho=1.0, desf=0.0, alpha=1.0, atras=None):
    """cola o card (RGBA) nos 4 cantos projetados cs (sup-esq, sup-dir, inf-dir, inf-esq)."""
    x0, y0 = np.floor(cs.min(0)).astype(int) - 2; x1, y1 = np.ceil(cs.max(0)).astype(int) + 2
    xa, ya, xb, yb = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
    if xb <= xa or yb <= ya: return f
    h_, w_ = img.shape[:2]; M = cv2.getPerspectiveTransform(np.float32([[0, 0], [w_, 0], [w_, h_], [0, h_]]), (cs - [xa, ya]).astype(np.float32))
    pt = cv2.warpPerspective(img, M, (xb - xa, yb - ya), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
    if desf > 0.4: pt = cv2.GaussianBlur(pt, (0, 0), desf)
    al = pt[..., 3:4] / 255 * alpha
    if atras is not None: al = al * (1 - atras[ya:yb, xa:xb, None])          # a pessoa fica na frente do card
    sh = cv2.GaussianBlur(np.roll(np.roll(al[..., 0], 10, 0), 6, 1), (0, 0), 7)[..., None] * 0.35
    reg = f[ya:yb, xa:xb]; reg = reg * (1 - sh); f[ya:yb, xa:xb] = reg * (1 - al) + pt[..., :3] * brilho * al
    return f

# ------------------------------------------------------------------ efeitos (desenhados por cima do vídeo)
def aplica(f, t, mask):
    for e in EF:
        tp = e['tipo']; t0 = e.get('t0', T_IN); t1 = e.get('t1', T_OUT)
        if tp == 'pb' and t0 <= t < t1:                       # 14 — P&B dramático: contraste alto, sem cor
            g = f.mean(2, keepdims=True); g = np.clip((g - 128) * 1.22 + 122, 0, 255); f = np.repeat(g, 3, 2)
        elif tp == 'texto_atras' and t0 <= t < t1:            # 6 — palavra gigante creme atrás da cabeça
            f = big_behind(f, mask, e['texto'].upper(), ent(t, t0, 0.3) * (1 - P(t, t1 - 0.2, t1)), e.get('y', y_atras()), sub=e.get('subtexto'))
        elif tp == 'carimbo' and t0 <= t < t1:                # 7 — carimbo vermelho com falhas de tinta, bate e assenta
            u = P(t, t0, t0 + 0.14); z = 1.9 - 0.9 * eio(u); a = (0.25 + 0.75 * u) * (1 - P(t, t1 - 0.25, t1)) * (0.88 if u >= 1 else 1)
            ft = fonte('Anton', 124); tw = int(ft.getlength(e['texto'].upper())) + 80; hh = 196
            L = Image.new('RGBA', (tw + 40, hh + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(L); RED = (205, 38, 42, 255)
            d.rounded_rectangle((20, 20, tw + 20, hh + 20), 10, outline=RED, width=9); d.rounded_rectangle((32, 32, tw + 8, hh + 8), 6, outline=RED, width=3)
            d.text((tw / 2 + 20, hh / 2 + 22), e['texto'].upper(), font=ft, fill=RED, anchor='mm')
            arr = np.asarray(L, np.float32).copy(); arr[..., 3] *= textura_carimbo(L.width, L.height); L = Image.fromarray(arr.astype(np.uint8))
            L = L.resize((max(1, int(L.width * z)), max(1, int(L.height * z)))).rotate(e.get('giro', 6), expand=True, resample=Image.BICUBIC)
            f = colar(f, L, W / 2 - L.width / 2, e.get('y', 330) - L.height / 2, a)
        elif tp == 'checklist' and t0 <= t < t1 and e.get('estilo', 'pilulas') == 'pilulas':   # 8 — pílulas (padrão)
            f = checklist_pilulas(f, e, t)
        elif tp == 'checklist' and t0 <= t < t1 and e.get('estilo') == '3d':          # 8 — cartão de vidro 3D
            f = checklist3d(f, e, t)
        elif tp == 'checklist' and t0 <= t < t1:              # 8 — "estilo": "simples": cartão branco, 1º item dourado, demais verdes
            its = e['itens']; a = ent(t, t0) * (1 - P(t, t1 - 0.2, t1)); hh = 120 + 66 * len(its) + (60 if e.get('rodape') else 0)
            L = card(470, hh, r=14); d = ImageDraw.Draw(L)
            d.text((42, 62), e.get('titulo', '').upper(), font=fonte('Anton', 42), fill=(25, 25, 25, 255), anchor='lm')
            for k, (txt, tk) in enumerate(its):
                y = 126 + 66 * k; ok = t >= tk; cor = (214, 170, 70, 255) if k == 0 else (40, 160, 80, 255)
                if ok:
                    d.ellipse((42, y - 16, 74, y + 16), fill=cor); d.line((50, y, 56, y + 7), fill=WHITE + (255,), width=4); d.line((56, y + 7, 67, y - 7), fill=WHITE + (255,), width=4)
                    d.text((90, y + 1), txt.upper(), font=fonte('Montserrat', 30, 800), fill=(cor if k == 0 else (25, 25, 25, 255)), anchor='lm')
                else: d.ellipse((42, y - 16, 74, y + 16), outline=(185, 185, 185, 255), width=2)
            if e.get('rodape') and t >= e.get('t_rodape', t1 - 1): d.text((60, hh - 25), e['rodape'], font=fonte('LaBelleAurore', 36), fill=(60, 60, 60, 255), anchor='lm')
            f = colar(f, L, 40, 140, a)
        elif tp == 'camera_foco' and t0 <= t < t1:            # 9 — câmera: aproxima, cantos, REC, FOCO: SORRISO, colchetes dourados na boca
            mx, my, mw = boca_video(); z = 1 + e.get('zoom', 0.6) * eio(P(t, t0, t0 + 1.4))
            f = cv2.warpAffine(f, np.float32([[z, 0, mx - mx * z], [0, z, my - my * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
            ov = f.copy(); c = (245, 242, 235)
            for (px, py, sx, sy) in ((50, 210, 1, 1), (1030, 210, -1, 1), (50, 1780, 1, -1), (1030, 1780, -1, -1)):
                cv2.line(ov, (px, py), (px + 60 * sx, py), c, 3, cv2.LINE_AA); cv2.line(ov, (px, py), (px, py + 60 * sy), c, 3, cv2.LINE_AA)
            bw, bh = int(mw * 0.95 * z), int(mw * 0.55 * z); L_ = int(bw * 0.28)
            for (px, py, sx, sy) in ((mx - bw, my - bh, 1, 1), (mx + bw, my - bh, -1, 1), (mx - bw, my + bh, 1, -1), (mx + bw, my + bh, -1, -1)):
                px, py = int(px), int(py); cv2.line(ov, (px, py), (px + L_ * sx, py), GOLD, 4, cv2.LINE_AA); cv2.line(ov, (px, py), (px, py + L_ * sy), GOLD, 4, cv2.LINE_AA)
            cv2.circle(ov, (95, 255), 9, (230, 50, 50), -1, cv2.LINE_AA)
            f = f * 0.15 + ov * 0.85
            fmono = fonte('JetBrainsMono', 22, 600)
            f = textos(f, [('REC', 115, 263, fmono, WHITE, 1, 'ls'), (e.get('foco', 'FOCO: SORRISO'), 1010, 263, fmono, WHITE, 1, 'rs')])
            tr = e.get('t_rotulo', t0 + 1.0)
            if e.get('rotulo') and t >= tr:
                ft = fonte('Montserrat', 26, 800); tw = int(ft.getlength(e['rotulo'].upper())) + 40
                L = Image.new('RGBA', (tw, 50), (0, 0, 0, 0)); d = ImageDraw.Draw(L); d.rounded_rectangle((0, 0, tw - 1, 49), 25, fill=GOLD + (255,))
                d.text((tw / 2, 26), e['rotulo'].upper(), font=ft, fill=(20, 20, 20, 255), anchor='mm')
                f = colar(f, L, mx - tw / 2, my + bh + 26, ent(t, tr))
        elif tp == 'manchetes' and t0 <= t < t1:              # 10 — tarjas de manchete caindo em escada
            a = 1 - P(t, t1 - 0.2, t1)
            ESTILOS = [((214, 40, 40, 255), (255, 255, 255, 255)), ((255, 255, 255, 255), (20, 20, 20, 255)),
                       ((22, 22, 22, 255), (255, 255, 255, 255)), (GOLD + (255,), (20, 20, 20, 255))]
            for k, (txt, tk) in enumerate(e['itens']):
                if t < tk: continue
                u = eio(P(t, tk, tk + 0.18)); bg, fg = ESTILOS[k % 4]
                ft = fonte('Anton', 64); tw = int(ft.getlength(txt.upper())) + 50
                L = Image.new('RGBA', (tw + 12, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rectangle((8, 10, tw + 8, 102), fill=(0, 0, 0, 90)); d.rectangle((0, 0, tw, 92), fill=bg)
                d.text((tw / 2, 48), txt.upper(), font=ft, fill=fg, anchor='mm'); L = L.rotate((-4, 3, -2, 4)[k % 4], expand=True, resample=Image.BICUBIC)
                x = (60, 330, 200, 280, 100)[k % 5]; x = max(30, min(x, W - 30 - L.width)); y = 170 + 125 * k - 140 * (1 - u)
                f = colar(f, L, x, y, min(1, u * 1.5) * a)
        elif tp == 'chat' and t0 <= t < t1:                   # 11 — balões de conversa com "agora" embaixo; o último azul à direita
            a = 1 - P(t, t1 - 0.2, t1); y = 170
            for k, m_ in enumerate(e['mensagens']):
                txt, tk = m_[0], m_[1]; eu = len(m_) > 2 and m_[2] == 'eu'
                if t < tk: continue
                u = ent(t, tk, 0.2); ft = fonte('Inter', 42, 500); tw = int(ft.getlength(txt)) + 76
                L = Image.new('RGBA', (tw, 130), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
                d.rounded_rectangle((0, 0, tw - 1, 90), 45, fill=((45, 120, 250, 255) if eu else (255, 255, 255, 252)))
                d.text((tw / 2, 46), txt, font=ft, fill=(255, 255, 255, 255) if eu else (30, 30, 30, 255), anchor='mm')
                d.text((tw - 30 if eu else 30, 112), 'agora', font=fonte('Inter', 22, 500), fill=(255, 255, 255, 210), anchor='rm' if eu else 'lm')
                sc = 0.85 + 0.15 * u; L = L.resize((max(1, int(L.width * sc)), max(1, int(L.height * sc))))
                f = colar(f, L, (W - 50 - L.width) if eu else 50, y, u * a); y += 140
        elif tp == 'barras' and t0 <= t < t1:                 # 12 — cartão escuro centralizado, ✓ verde, barras douradas até 100%
            its = e['itens']; a = ent(t, t0) * (1 - P(t, t1 - 0.2, t1)); hh = 112 + 78 * len(its)
            L = card(620, hh, r=16, fill=(24, 24, 26, 242)); d = ImageDraw.Draw(L)
            d.text((44, 60), e.get('titulo', '').upper(), font=fonte('Anton', 40), fill=WHITE + (255,), anchor='lm')
            d.ellipse((588, 44, 620, 76), fill=(46, 170, 90, 255)); d.line((595, 60, 602, 67), fill=WHITE + (255,), width=4); d.line((602, 67, 613, 53), fill=WHITE + (255,), width=4)
            for k, (txt, tk) in enumerate(its):
                y = 118 + 78 * k; u = eio(P(t, tk, tk + 0.7)); on = u > 0
                d.text((44, y), txt.upper(), font=fonte('Montserrat', 26, 800 if on else 600), fill=(255, 255, 255, 255 if on else 170), anchor='lm')
                d.text((620, y), f'{int(round(100 * u))}%', font=fonte('JetBrainsMono', 24, 600), fill=(255, 255, 255, 230), anchor='rm')
                d.rounded_rectangle((44, y + 22, 620, y + 36), 7, fill=(62, 62, 66, 255))
                if u > 0: d.rounded_rectangle((44, y + 22, 44 + 576 * u, y + 36), 7, fill=GOLD + (255,))
            f = colar(f, L, W / 2 - L.width / 2, 130, a)
        elif tp == 'zoom_seco':                               # 15 — soco de zoom seco na palavra forte
            for tz in e.get('tempos', []):
                if tz <= t < tz + e.get('dur', 1.0):
                    z = e.get('zoom', 1.32); mx, my, _ = boca_video(); cy = my - 120
                    f = cv2.warpAffine(f, np.float32([[z, 0, mx - mx * z], [0, z, cy - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
    return f

def frame_antes_mascara(t, f, mask):
    """efeitos que trocam o fundo / recortam a pessoa (moldura, adesivo) e os que vão atrás/na frente dela (lupa, órbita)."""
    for e in EF:
        tp = e['tipo']; t0 = e.get('t0', T_IN); t1 = e.get('t1', T_OUT)
        if not (t0 <= t < t1): continue
        if tp == 'moldura':                                   # 13 — igual ao aprovado: a dentista vira um polaroid grande; a cabeça sai por cima
            u = eio(P(t, t0 + 0.3, t0 + 0.75))
            if u <= 0: continue
            # fundo: vídeo/foto do paciente nítido em cima, derretendo num desfoque escuro embaixo
            src = np.asarray(e['_le'].next(), np.float32) if e.get('_le') else e['_img']
            blur = cv2.GaussianBlur(src, (0, 0), 35) * 0.42
            big = cv2.resize(src, (900, int(900 * src.shape[0] / src.shape[1])))
            if '_by' not in e:                                   # recorte do fundo centrado no sorriso do paciente (boca inteira)
                rr = rosto(Image.fromarray(np.clip(big, 0, 255).astype(np.uint8)))
                if rr: mx_, my_, mw_ = centro_boca(None, rr) if False else (0, rr['olhos'][1] + 1.0 * rr['dist'], 0)
                e['_by'] = int(np.clip((my_ - 560) if rr else (big.shape[0] - 788) / 2, 0, max(0, big.shape[0] - 788)))
            band = big[e['_by']:e['_by'] + 788]
            if band.shape[0] < 788: band = cv2.resize(src, (900, 788))
            al = np.ones((788, 900), np.float32)
            for k_ in range(60): v = k_ / 60; al[:, k_] *= v; al[:, -1 - k_] *= v; al[-1 - k_, :] *= v
            pat = blur.copy(); pat[0:788, 90:990] = pat[0:788, 90:990] * (1 - al[..., None]) + band[:788] * al[..., None]
            x_, y_, w_, h_ = rosto_video()['box']; TOP = min(H * 0.55, y_ + h_ * 1.18)     # linha da moldura = pescoço
            sc = 1 - 0.32 * u; ang = e.get('giro', -4) * u
            M = cv2.getRotationMatrix2D((540, 1060), ang, sc); M[:, 2] += [0, 40 * u]
            fr = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REFLECT); pm = cv2.warpAffine(mask, M, (W, H))
            top = TOP * u
            win = np.zeros((H, W), np.float32); win[int(top):, :] = 1; wm = cv2.warpAffine(win, M, (W, H))
            inner = np.zeros((H, W), np.float32); inner[int(top) + 22:H - 22, 22:W - 22] = 1; border = cv2.warpAffine(inner, M, (W, H))
            bg = pat * u + f * (1 - u)
            sh = cv2.GaussianBlur(cv2.warpAffine(wm, np.float32([[1, 0, 16], [0, 1, 26]]), (W, H)), (0, 0), 20) * 0.55
            g = bg * (1 - sh[..., None]); g = g * (1 - wm[..., None]) + np.array([248, 246, 240], np.float32) * wm[..., None]
            g = g * (1 - border[..., None]) + fr * border[..., None]
            cut = cv2.transform(np.float32([[[540, top + 30]]]), M)[0, 0, 1]
            ym = np.clip((cut - np.arange(H)) / 30.0 + 1, 0, 1).astype(np.float32)[:, None]
            hm = pm * ym                                            # cabeça (e o que passa da linha) por CIMA da borda
            hsh = cv2.GaussianBlur(cv2.warpAffine(hm, np.float32([[1, 0, 10], [0, 1, 16]]), (W, H)), (0, 0), 14) * 0.45 * (1 - border)
            g = g * (1 - hsh[..., None]); g = g * (1 - hm[..., None]) + fr * hm[..., None]
            f = f * (1 - u) + g * u
            if e.get('texto_baixo'): f = textos(f, [(e['texto_baixo'], W / 2, 1880, fonte('LaBelleAurore', 50), CREAM, u, 'mm')])
            mask = np.zeros((H, W), np.float32)
        elif tp == 'adesivo':                                 # 16 — dentista recortada com contorno branco grosso, feed rolando atrás
            fx = e['_faixa']; vel = e.get('velocidade', 220); off = int((t - t0) * vel) % max(1, fx.shape[0] - H) if fx.shape[0] > H else 0
            bg = fx[off:off + H] if fx.shape[0] >= H else cv2.resize(fx, (W, H))
            if e.get('texto'): bg = big_behind(bg, np.zeros((H, W), np.float32), e['texto'].upper(), ent(t, e.get('t_texto', t0 + 0.8)), e.get('y', y_atras()))
            mb = (mask > 0.5).astype(np.uint8)
            borda = cv2.GaussianBlur(cv2.dilate(mb, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))).astype(np.float32), (0, 0), 1.5)
            sombra = cv2.GaussianBlur(np.roll(np.roll(borda, 14, 0), 8, 1), (0, 0), 12) * 0.45
            f2 = bg * (1 - sombra[..., None]); f2 = f2 * (1 - borda[..., None]) + 255 * borda[..., None]
            f = f2 * (1 - mask[..., None]) + f * mask[..., None]
        elif tp == 'lupa':                                    # 17 — lupa dourada sai da mão, sobe até a boca e aumenta o sorriso
            mx, my, mw = boca_video(); tt = e.get('t_boca', t0 + 1.6)
            u = eio(P(t, t0, tt)); R = int(60 + (175 - 60) * eio(P(t, t0, tt)))
            sx, sy = e.get('inicio_xy', (mx - 330, my + 620)); cx, cy = int(sx + (mx - sx) * u), int(sy + (my - sy) * u)
            if e.get('texto') and t >= e.get('t_texto', tt): f = big_behind(f, mask, e['texto'].upper(), ent(t, e.get('t_texto', tt)), e.get('y', y_atras()), cor=GOLD)
            src = f.copy(); z = 1.0 + 1.0 * u
            M = np.float32([[z, 0, R - cx * z], [0, z, R - cy * z]]); mag = cv2.warpAffine(src, M, (2 * R, 2 * R), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
            if e.get('_foto') is not None and t >= tt: mag = cv2.resize(e['_foto'], (2 * R, 2 * R))
            yy, xx = np.mgrid[-R:R, -R:R]; disk = (np.hypot(xx, yy) < R).astype(np.float32)[..., None]
            xa, ya = cx - R, cy - R
            if xa >= 0 and ya >= 0 and xa + 2 * R <= W and ya + 2 * R <= H:
                f[ya:ya + 2 * R, xa:xa + 2 * R] = f[ya:ya + 2 * R, xa:xa + 2 * R] * (1 - disk) + mag * disk
                cv2.circle(f, (cx, cy), R, GOLD, 6, cv2.LINE_AA); cv2.circle(f, (cx, cy), R + 4, (120, 90, 40), 2, cv2.LINE_AA)
        elif tp == 'orbita':                                  # 18 — órbita 3D: cards dos pacientes giram em volta dela, acompanham a cabeça,
            # saem da mão dela e passam por trás do corpo (nunca na frente da boca)
            if e.get('texto') and t >= e.get('t_texto', t0 + 1.2): f = big_behind(f, mask, e['texto'].upper(), ent(t, e.get('t_texto', t0 + 1.2)), e.get('y', y_atras()), cor=GOLD)
            cx, cy, fw, roll, yboca = ancora(); n = len(e['_fotos'])
            R = float(np.clip(fw * 2.6, 330, 500)); D = R * 3.2; tilt = math.radians(e.get('inclinacao', 13))
            cr_, sr_ = math.cos(roll * 0.6), math.sin(roll * 0.6)
            def proj(X, Y, Z):
                Y2 = Y * math.cos(tilt) - Z * math.sin(tilt); Z2 = Y * math.sin(tilt) + Z * math.cos(tilt); s_ = D / (D + Z2)
                x, y = X * s_, Y2 * s_; return np.array([cx + x * cr_ - y * sr_, cy + x * sr_ + y * cr_]), Z2
            u_in = ent(t, t0, 0.5); vel = e.get('velocidade', 0.8)
            # linha da órbita: pontilhado dourado; parte de trás atrás dela
            atras, frente = f.copy(), f.copy()
            for k in range(0, 96, 2):
                a1, a2 = 2 * math.pi * k / 96, 2 * math.pi * (k + 1) / 96
                p1, z1 = proj(R * math.cos(a1) * u_in, 0, R * math.sin(a1) * u_in); p2, _ = proj(R * math.cos(a2) * u_in, 0, R * math.sin(a2) * u_in)
                cv2.line(atras if z1 > 0 else frente, tuple(map(int, p1)), tuple(map(int, p2)), (240, 205, 130), 5, cv2.LINE_AA)
            f = (f * 0.4 + atras * 0.6) * (1 - mask[..., None]) + f * mask[..., None]
            lim = np.zeros((H, 1, 1), np.float32); lim[int(min(H - 1, yboca + fw * 0.55)):] = 1        # nada da órbita na frente da boca
            f = f * (1 - 0.6 * lim) + frente * 0.6 * lim
            mao = _tr['mao'] if (e.get('da_mao', True) and _tr['mao'] is not None) else None
            cards = []
            for k in range(n):
                ang = 2 * math.pi * k / n - math.pi / 2 + (t - t0) * vel
                X, Z = R * math.cos(ang), R * math.sin(ang)
                tan = np.array([-math.sin(ang), 0, math.cos(ang)]); rv = np.array([1.0, 0, 0]) * 0.6 + tan * 0.4; rv /= np.linalg.norm(rv)
                S = 100.0; cs3 = [np.array([X, 0, Z]) + rv * sx * S + np.array([0, sy * S - S * 0.15, 0]) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                pr = [proj(*c) for c in cs3]; cs = np.array([p for p, _ in pr]); z = float(np.mean([z_ for _, z_ in pr]))
                # entrada: sai da mão (ou do centro) e voa até o lugar; saída: volta
                uk = eio(P(t, t0 + 0.05 * k, t0 + 0.05 * k + 0.7)); uo = eio(P(t, t1 - 0.5, t1 - 0.05)); v = uk * (1 - uo)
                orig = mao if mao is not None else np.array([cx, cy])
                c0 = cs.mean(0); cs = orig + (cs - c0) * (0.25 + 0.75 * v) + (c0 - orig) * v
                dz = (z + R) / (2 * R)
                cards.append((z, cs, dz, k, v))
            for z, cs, dz, k, v in sorted(cards, key=lambda c: -c[0]):
                if v <= 0.01: continue
                img = e['_fotos'][k]; br = 1 - 0.38 * dz; bl = 3.2 * dz if dz > 0.5 else 0
                f = card3d(f, img, cs, 1, br, bl, min(1, v * 1.6), mask if (z > 0 and v > 0.6) else None)   # atrás do corpo: a pessoa na frente
    return f

_mk = {'i': -9, 'm': None}
def mascara_estavel(f, ant):
    """Recorte da pessoa no vídeo (Robust Video Matting, já estável no tempo) + limpeza: só a pessoa, sem buracos."""
    m = np.clip((REC.mascara(f) - 0.08) / 0.84, 0, 1)
    b = (m > 0.5).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(b)
    if n > 1:
        big = st[1:, 4].max(); keep = [i for i in range(1, n) if st[i][4] > 0.03 * big]; m = m * np.isin(lb, keep).astype(np.float32) + m * (m < 0.5)
    return m.astype(np.float32)
def _mascara_antiga(f, ant):
    m = REC.mascara(f.astype(np.uint8), suave=0)
    b = (m > 0.5).astype(np.uint8)
    n, lb, st, _ = cv2.connectedComponentsWithStats(b)
    if n > 1:
        big = st[1:, 4].max(); keep = [i for i in range(1, n) if st[i][4] > 0.03 * big]   # pessoa + mãos/braços soltos
        b = np.isin(lb, keep).astype(np.uint8)
    b = cv2.morphologyEx(b, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (25, 25)))
    cs, _ = cv2.findContours(b, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); b = np.zeros_like(b)
    if cs: cv2.drawContours(b, cs, -1, 1, -1)                                     # preenche buracos
    m = np.minimum(m, b.astype(np.float32)) * 0.5 + b.astype(np.float32) * 0.5
    m = cv2.GaussianBlur(m, (0, 0), 1.5)
    if ant is not None and ant.shape == m.shape: m = 0.55 * m + 0.45 * ant
    return m
def frame(t):
    tv = T_IN + (t - 0)
    f = np.asarray(LE.next(), np.float32)
    precisa = REC is not None and any(e.get('t0', T_IN) <= tv < e.get('t1', T_OUT) and e['tipo'] in
                                                                     ('texto_atras', 'moldura', 'adesivo', 'lupa', 'orbita') for e in EF)
    i = int(round(t * FPS))
    if precisa: _mk['m'] = mascara_estavel(f, _mk.get('m'))
    mask = _mk['m'] if precisa else np.zeros((H, W), np.float32)
    if TRK is not None and any(e['tipo'] == 'orbita' and e.get('t0', T_IN) - 0.5 <= tv < e.get('t1', T_OUT) for e in EF): rastreia(f, t)
    f = frame_antes_mascara(tv, f, mask)
    f = aplica(f, tv, mask)
    f = legenda(f, tv); f = manchete(f, tv)
    return f

# render: áudio original do trecho (a fala), sem música
dur = DUR; enc = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                                   '-ss', f'{T_IN:.3f}', '-t', f'{dur:.3f}', '-i', VID, '-map', '0:v', '-map', '1:a?',
                                   '-af', 'loudnorm=I=-14:TP=-1', '-c:v', 'libx264', '-preset', 'medium', '-crf', '20', '-pix_fmt', 'yuv420p',
                                   '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for i in range(int(round(dur * FPS))):
    enc.stdin.write(np.clip(frame(i / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait()
if TRK is not None: TRK.fechar()
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(dur, 2), 'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg')}, ensure_ascii=False))
