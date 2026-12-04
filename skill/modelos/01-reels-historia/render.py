#!/usr/bin/env python3
"""Modelos 1 e 2 — Reels História / Reels História 2.
A história do paciente narrada pelo dentista. O Claude escreve o PLANO (plano.json) a partir da transcrição e este script monta.

Uso:
  python3 render.py plano.json saida.mp4 --palavras    # transcreve a narração (e os vídeos com fala do paciente) e sai
  python3 render.py plano.json saida.mp4               # monta o vídeo

plano.json (todos os tempos em segundos do VÍDEO DA NARRAÇÃO, os mesmos da lista de palavras):
{
 "narracao": "dentista.mov",                 vídeo do dentista contando a história (vertical)
 "trechos": [[3.2, 71.0]],                   partes da narração que entram (as pausas > 0,3 s são cortadas sozinhas)
 "tirar": [[20.1, 23.4]],                    partes para tirar (erro, repetição) — opcional
 "abertura": {"antes": "antes.jpg", "depois": "depois.jpg", "ate": 8.5},   antes|depois do rosto em cima, dentista embaixo
 "visuais": [                                o que aparece na tela em cada momento da fala (o resto = dentista falando)
   {"de": 9.0, "ate": 12.5, "tipo": "cheio", "arquivo": "clinica.mov", "inicio": 2.0, "pb": true},
   {"de": 12.5, "ate": 18.0, "tipo": "dividido", "arquivo": "bastidor.mov", "inicio": 0.5, "pb": true},  vídeo em cima, dentista embaixo
   {"de": 25.0, "ate": 31.0, "tipo": "foto", "arquivo": "antes.jpg"},
   {"de": 40.0, "ate": 46.0, "tipo": "pronto", "arquivo": "planejamento.mp4"}   vídeo já gerado (ex.: modelo 6 / efeito), sem o som dele
 ],
 "fala_paciente": [{"depois_de": 60.2, "arquivo": "paciente.mov", "de": 12.0, "ate": 14.6}],   trecho com a voz do paciente
 "escrita": [{"de": 33.0, "ate": 38.0, "texto": "gente bonita tem", "linha": 0}],            texto escrito à mão
 "luz": [40.0, 55.0],                        vazamento de luz quente nesses momentos
 "efeitos": [ ... ],                         (História 2) mesmos efeitos do pacote: orbita, checklist, texto_atras, lupa, chat, ...
 "recap": {"de": 66.0, "ate": 68.0, "arquivos": ["espelho.mov", "depois.jpg", "planejamento.mp4", "bastidor.mov", "antes.jpg"]},
 "print": {"arquivo": "print_instagram.png", "de": 69.0},   print REAL do Instagram do dentista (no final)
 "destaques": ["naturalidade"], "impacto": ["sofisticado"], "correcoes": {"errado": "certo"},
 "musica": "caminho (opcional, fica baixinha por baixo da fala)"
}
"""
import sys, os, json, re, math
LIB = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'lib'); sys.path.insert(0, LIB)
from vc import *
from vc import _vf
import ia
from PIL import Image, ImageDraw, ImageFilter

cfg = json.load(open(sys.argv[1])); OUT = sys.argv[2]
cfg.setdefault('legenda_estilo', 'discreta')            # legenda pequena e elegante, como o vídeo de referência
base = os.path.dirname(os.path.abspath(sys.argv[1])); Pth = lambda p: p if os.path.isabs(p) else os.path.join(base, p)
NAR = Pth(cfg['narracao']); inf = info(NAR); avisos = []
cache = os.path.splitext(OUT)[0] + '_palavras.json'
if os.path.exists(cache) and '--palavras' not in sys.argv: TR = json.load(open(cache))
else:
    TR = {'narracao': ia.transcrever_fala(NAR)}                 # em pedaços curtos: mostra gaguejos, repetições e "né" com o tempo certo
    for fp in cfg.get('fala_paciente', []): TR[fp['arquivo']] = ia.transcrever_fala(Pth(fp['arquivo']))
    json.dump(TR, open(cache, 'w'), ensure_ascii=False)
if '--palavras' in sys.argv:
    print(json.dumps({'palavras': TR, 'duracao_narracao': inf['dur'], 'arquivo': cache}, ensure_ascii=False)); sys.exit()
norm = lambda s: re.sub(r'[^\wà-ú]', '', s.lower())
for lst in TR.values():
    for w in lst:
        for a, b in (cfg.get('correcoes') or {}).items():
            if norm(w['w']) == norm(a): w['w'] = b
for t_, b in cfg.get('correcoes_tempo', []):          # corrige UMA palavra, a que começa nesse segundo da narração: [[95.0, "no"]]
    w = min(TR['narracao'], key=lambda w: abs(w['t0'] - t_), default=None)
    if w and abs(w['t0'] - t_) < 0.3: w['w'] = b

# ------------------------------------------------------------------ cortes: pedaços da narração sem pausas + fala do paciente
tre = cfg.get('trechos') or [[0, inf['dur']]]
tirar = [[ia.silencio_perto(NAR, a, 0.15), ia.silencio_perto(NAR, b, 0.15)] for a, b in cfg.get('tirar', [])]   # corta no silêncio entre as palavras
dentro = lambda w: any(a - 0.01 <= w['t0'] and w['t1'] <= b + 0.01 for a, b in tre) and not any(a <= (w['t0'] + w['t1']) / 2 <= b for a, b in tirar)
ws = [w for w in TR['narracao'] if dentro(w)]
if not ws: sys.exit('nenhuma palavra dentro dos trechos escolhidos')
pieces = []; cur = [ws[0]['t0'], ws[0]['t1']]
for a, b in zip(ws, ws[1:]):
    if b['t0'] - cur[1] >= 0.30:
        pieces.append(cur); cur = [b['t0'], b['t1']]
    else: cur[1] = b['t1']
pieces.append(cur)
pieces = [['narracao', max(0, s - 0.05), e + 0.10] for s, e in pieces]
for k in range(len(pieces) - 1):
    if pieces[k][2] > pieces[k + 1][1]: pieces[k][2] = pieces[k + 1][1]
if pieces[-1][0] == 'narracao':                       # final respira: ~0,8 s depois da última palavra (nunca termina seco)
    pieces[-1][2] = min(inf['dur'] - 0.05, pieces[-1][2] + cfg.get('respiro_final', 0.8))
for a, b in tirar:                                    # o "tirar" corta o ÁUDIO exatamente ali (não só as palavras inteiras)
    novo = []
    for p_ in pieces:
        if p_[2] <= a or p_[1] >= b: novo.append(p_); continue
        if a - p_[1] > 0.06: novo.append(['narracao', p_[1], a])
        if p_[2] - b > 0.06: novo.append(['narracao', b, p_[2]])
    pieces = novo
for fp in sorted(cfg.get('fala_paciente', []), key=lambda x: -x['depois_de']):
    x = fp['depois_de']
    # corta a narração na pausa entre palavras mais próxima de "depois_de" e encaixa a fala do paciente ali
    fim_pal = [w['t1'] for w in ws]; xb = min(fim_pal, key=lambda v: abs(v - x)); xb_ini = min([w['t0'] for w in ws if w['t0'] >= xb - 0.01] or [xb])
    k = next((i for i, p in enumerate(pieces) if p[0] == 'narracao' and p[1] <= xb <= p[2]), None)
    if k is None: k = max([i for i, p in enumerate(pieces) if p[0] == 'narracao' and p[1] < x] or [len(pieces) - 1])
    elif xb + 0.05 < pieces[k][2]:
        a_, b_ = pieces[k][1], pieces[k][2]; pieces[k] = ['narracao', a_, xb + 0.08]; pieces.insert(k + 1, ['narracao', max(xb + 0.08, xb_ini - 0.05), b_])
    pieces.insert(k + 1, [fp['arquivo'], fp['de'], fp['ate']])
starts = np.cumsum([0] + [p[2] - p[1] for p in pieces]); DUR = float(starts[-1])
def at(t):
    i = int(np.searchsorted(starts, t, 'right') - 1); i = min(max(i, 0), len(pieces) - 1); p = pieces[i]; return i, p[0], p[1] + (t - starts[i])
def out_of(tn):
    """tempo da narração -> tempo do vídeo final (num corte, vai pro começo do próximo pedaço)"""
    for i, p in enumerate(pieces):
        if p[0] != 'narracao': continue
        if tn < p[1]: return float(starts[i])
        if tn <= p[2]: return float(starts[i] + tn - p[1])
    return DUR

# palavras no tempo final (narração + paciente)
PAL = []
for i, (src, s, e) in enumerate(pieces):
    for w in TR.get(src, []):
        if s - 0.02 <= w['t0'] < e: PAL.append({'w': w['w'], 't0': float(starts[i] + w['t0'] - s), 't1': float(starts[i] + min(w['t1'], e) - s)})
PAL.sort(key=lambda w: w['t0'])

# ------------------------------------------------------------------ efeitos do pacote (mesmo motor dos efeitos 6 a 18)
def conv_ef(e):
    e = dict(e)
    for k in ('t0', 't1', 't_rotulo', 't_texto', 't_boca', 't_rodape'):
        if k in e: e[k] = out_of(e[k])
    if 'itens' in e: e['itens'] = [[x[0], out_of(x[1])] + list(x[2:]) for x in e['itens']]
    if 'mensagens' in e: e['mensagens'] = [[x[0], out_of(x[1])] + list(x[2:]) for x in e['mensagens']]
    if 'tempos' in e: e['tempos'] = [out_of(x) for x in e['tempos']]
    return e
EF = [conv_ef(e) for e in cfg.get('efeitos', [])]
FX = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'efeitos', 'fala', 'render.py')
src_fx = open(FX).read(); src_fx = src_fx[src_fx.index('# ------------------------------------------------------------------ legenda'):src_fx.index('def frame(t):')]
G = dict(globals()); G.update(cfg=cfg, PAL=PAL, EF=EF, VID=NAR, T_IN=0.0, T_OUT=DUR, DUR=DUR, avisos=avisos, Pth=Pth, norm=norm,
                             GOLD=(226, 190, 120), CREAM=(244, 236, 220), WHITE=(255, 255, 255), DEST={norm(d) for d in cfg.get('destaques', [])})
exec(compile(src_fx, FX, 'exec'), G)
legenda, manchete, aplica, frame_antes_mascara, mascara_estavel, REC, colar, textos_rgba = (G[k] for k in
    ('legenda', 'manchete', 'aplica', 'frame_antes_mascara', 'mascara_estavel', 'REC', 'colar', 'textos_rgba'))
GOLD = (226, 190, 120)

# ------------------------------------------------------------------ leitura dos vídeos (por tempo, sem carregar tudo)
class Leitura:
    def __init__(s, path, size=(W, H)): s.path, s.size = path, size; s.p = None; s.nx = None; s.last = None; s.vf = _vf(path, size)
    def get(s, t):
        fi = int(round(t * FPS)); n = s.size[0] * s.size[1] * 3
        if s.p is None or s.nx != fi:
            if s.p is not None and s.nx is not None and 0 < fi - s.nx <= 4:
                while s.nx < fi: s.p.stdout.read(n); s.nx += 1
            else:
                if s.p: s.p.kill()
                vf, _, cx = s.vf
                s.p = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-ss', f'{fi / FPS:.4f}', '-i', s.path, '-filter_complex' if cx else '-vf', vf,
                                        '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, bufsize=n * 2); s.nx = fi
        b = s.p.stdout.read(n); s.nx += 1
        if len(b) == n: s.last = np.frombuffer(b, np.uint8).reshape(s.size[1], s.size[0], 3)
        if s.last is None: s.last = np.zeros((s.size[1], s.size[0], 3), np.uint8)
        return s.last
RD = {}
def vid(path, t):
    if path not in RD:
        while len(RD) >= 3:                              # no máximo 3 vídeos abertos ao mesmo tempo (memória do celular/servidor)
            velho = next(iter(RD)); r_ = RD.pop(velho)
            if r_.p: r_.p.kill(); r_.p.wait()
        RD[path] = Leitura(Pth(path))
    else: RD[path] = RD.pop(path)                        # mais usado por último vai pro fim da fila
    return RD[path].get(t).astype(np.float32)
FOTOS = {}
def foto_cheia(path):
    if path not in FOTOS:
        im = foto(Pth(path)); r = rosto(im)
        if horizontal(im): FOTOS[path] = np.asarray(em_pe(im, W, H), np.float32)
        elif r and r['nota'] >= 3: FOTOS[path] = np.asarray(enquadra(im, r, W, H, 820, 300), np.float32)
        else: FOTOS[path] = np.asarray(ImageOps.fit(im, (W, H), centering=(0.5, 0.45)), np.float32)
    return FOTOS[path]

# ------------------------------------------------------------------ quadro
BAND = 768
FEATHER = np.clip((np.arange(H)[:, None] - (BAND - 40)) / 80.0, 0, 1)[..., None].astype(np.float32)
R0 = G['rosto_video']()
def narrador(t, ip=None):
    i, src, st = at(t)
    f = vid(cfg['narracao'], st)
    x, y, w, h = R0['box']; z = 1.12 if (ip if ip is not None else i) % 2 == 0 else 1.26     # alterna o enquadramento a cada corte
    cx, cy = x + w / 2, y + h * 0.9
    return cv2.warpAffine(f, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
def dividido(top, t):
    i, src, st = at(t); r = vid(cfg['narracao'], st)
    x, y, w, h = R0['box']; y0 = int(np.clip(y - h * 0.35, 0, H - (H - BAND + 40)))       # dentista: cabeça no topo da metade de baixo
    bottom = np.zeros((H, W, 3), np.float32); bottom[BAND - 40:] = r[y0:y0 + H - BAND + 40]
    T = np.zeros((H, W, 3), np.float32); T[:BAND + 40] = top[:BAND + 40]
    return T * (1 - FEATHER) + bottom * FEATHER
def pb(f):
    g = f[..., 0] * 0.3 + f[..., 1] * 0.59 + f[..., 2] * 0.11; g = np.clip((g - 128) * 1.12 + 128, 0, 255); return np.repeat(g[..., None], 3, 2)
def zoom(img, z, cx=540, cy=960):
    return cv2.warpAffine(img, np.float32([[z, 0, W / 2 - cx * z], [0, z, H / 2 - cy * z]]), (W, H), borderMode=cv2.BORDER_REFLECT)
def leak(f, u):
    if u <= 0 or u >= 1: return f
    a = np.sin(np.pi * u) ** 1.5; yy, xx = np.mgrid[0:H:8, 0:W:8].astype(np.float32); cx = -200 + 1500 * u; cy = 500 + 500 * u
    g = np.exp(-(((xx - cx) / 520) ** 2 + ((yy - cy) / 900) ** 2)); g2 = np.exp(-(((xx - cx + 300) / 260) ** 2 + ((yy - cy - 200) / 500) ** 2))
    L = cv2.resize(g, (W, H))[..., None] * np.array([255, 120, 40], np.float32) + cv2.resize(g2, (W, H))[..., None] * np.array([255, 210, 150], np.float32)
    return 255 - (255 - f) * (1 - np.clip(L * a / 255 * 0.9, 0, 1))

ab = cfg.get('abertura')
if ab:
    def rosto_banda(p):
        im = foto(Pth(p)); r = rosto(im)
        if r is None: return np.asarray(ImageOps.fit(im, (540, BAND + 40), centering=(0.5, 0.4)), np.float32)
        return np.asarray(enquadra(im, r, 540, BAND + 40, 360, 200), np.float32)
    BA = np.concatenate([rosto_banda(ab['antes']), rosto_banda(ab['depois'])], 1); BA[:, 538:542] = np.array(GOLD, np.float32)
    BA = np.concatenate([BA, np.zeros((H - BA.shape[0], W, 3), np.float32)], 0)
VIS = sorted([dict(v, de=out_of(v['de']), ate=out_of(v['ate'])) for v in cfg.get('visuais', [])], key=lambda v: v['de'])
# take nunca congela no fim: se o vídeo acaba antes do tempo da cena, começa mais cedo; se mesmo assim não der, fica um pouco mais lento
vistos = {}
for v in VIS:
    if v['tipo'] in ('cheio', 'dividido', 'pronto') and eh_video(Pth(v['arquivo'])):
        dv = info(Pth(v['arquivo']))['dur'] - 0.2; need = v['ate'] - v['de']; ini = v.get('inicio', 0)
        if ini + need > dv: ini = max(0.0, dv - need)
        v['inicio'] = ini; v['vel'] = min(1.0, max(0.5, (dv - ini) / max(0.1, need)))
        if v['vel'] < 1: avisos.append(f"{v['arquivo']}: take curto para a fala — passou em {v['vel']:.0%} da velocidade (melhor: encurte a cena ou use outro take)")
    k = (v['arquivo'], round(v.get('inicio', 0)))
    if v['arquivo'] in vistos: avisos.append(f"{v['arquivo']} aparece mais de uma vez — regra: não repetir cena no mesmo vídeo")
    vistos[v['arquivo']] = 1
ESC = [dict(e, de=out_of(e['de']), ate=out_of(e['ate'])) for e in cfg.get('escrita', [])]
LUZ = [out_of(x) for x in cfg.get('luz', [])]
RC = cfg.get('recap'); RC = dict(RC, de=out_of(RC['de']), ate=out_of(RC['ate'])) if RC else None
PR = cfg.get('print'); PRT = out_of(PR['de']) if PR else None
if PR:                                                # só o CABEÇALHO do perfil (foto, @, nome, números), num card pequeno — como a referência
    im = foto(Pth(PR['arquivo'])); rc = PR.get('recorte', [0.0, 0.065, 1.0, 0.230])   # frações da imagem: x0, y0, x1, y1
    if len(rc) == 2: rc = [0.0, rc[0], 1.0, rc[1]]
    im = im.crop((int(rc[0] * im.width), int(rc[1] * im.height), int(rc[2] * im.width), int(rc[3] * im.height)))
    sc = PR.get('largura', 600) / im.width; im = im.resize((int(im.width * sc), int(im.height * sc)), Image.LANCZOS)
    L = Image.new('RGBA', (im.width + 60, im.height + 60), (0, 0, 0, 0)); sh = Image.new('L', L.size, 0)
    ImageDraw.Draw(sh).rounded_rectangle((30, 36, 30 + im.width, 36 + im.height), 22, fill=90); L.putalpha(sh.filter(ImageFilter.GaussianBlur(12)))
    m = Image.new('L', im.size, 0); ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), 20, fill=255); L.paste(im, (30, 30), m); PCARD = L
    if '--card' in sys.argv:                          # confere o card antes de gerar
        out_ = os.path.splitext(OUT)[0] + '_card.png'; PCARD.save(out_); print(json.dumps({'card': out_})); sys.exit()
FHW = fonte('LaBelleAurore', 72); FRC = fonte('Anton', 110)
ED_ON = cfg.get('legenda_estilo') == 'editorial'
if ED_ON: FHW = fonte('LaBelleAurore', 96)          # com a legenda editorial a escrita fica sozinha na tela: maior
if ED_ON and PR:                                      # legenda editorial: no fim, uma linha só (formato B) logo acima do card do perfil
    G['LEG_ZONAS'] = [{'t0': PRT - 0.2, 't1': DUR + 1, 'so_b': True, 'y': PR.get('y', 1340) - (PCARD.height - 60) / 2 - 62}]
CORTES = sorted({round(v['de'], 2) for v in VIS} | set(LUZ) | ({PRT} if PR else set()))

def visual_em(t):
    for v in VIS:
        if v['de'] <= t < v['ate']: return v
    return None
def frame(t):
    i, src, st = at(t)
    if src != 'narracao':                               # fala do paciente: aparece o próprio vídeo dele
        f = vid(src, st)
    elif ab and t < out_of(ab['ate']):
        f = dividido(BA, t)
    elif RC and RC['de'] <= t < RC['ate']:              # recap: a jornada rebobinando
        n = len(RC['arquivos']); u = (t - RC['de']) / (RC['ate'] - RC['de']); k = min(int(u * n), n - 1); p = RC['arquivos'][k]
        f = vid(p, max(0, 2.0 - (u * n - k) * 2.0)) if eh_video(Pth(p)) else foto_cheia(p)
        f = f * 0.85 + np.array([10, 18, 30], np.float32) * 0.15
        yy = (np.arange(H) * 7 + int(t * 900)) % 23 < 2; f[yy] = f[yy] * 0.6 + 255 * 0.4
        YRC = 700 if ED_ON else 1250                    # legenda editorial fica no meio: o recap sobe
        f = textos(f, [('recap', W / 2 + 60, YRC, FRC, (255, 255, 255), 1, 'mm')])
        for dx in (0, 52):                                   # ícone de rebobinar (dois triângulos)
            x0 = int(W / 2 - 200 + dx); cv2.fillPoly(f, [np.array([[x0, YRC], [x0 + 52, YRC - 38], [x0 + 52, YRC + 38]], np.int32)], (255, 255, 255), cv2.LINE_AA)
    else:
        v = visual_em(t)
        if v is None: f = narrador(t)
        else:
            lt = t - v['de']; tp = v['tipo']
            if tp == 'cheio':
                f = zoom(vid(v['arquivo'], v.get('inicio', 0) + lt * v.get('vel', 1)), 1.0 + 0.05 * clip01(lt / max(0.1, v['ate'] - v['de'])))
            elif tp == 'dividido':
                c = vid(v['arquivo'], v.get('inicio', 0) + lt * v.get('vel', 1)); c = zoom(c, 1.0 + 0.04 * clip01(lt / max(0.1, v['ate'] - v['de'])))
                cy = v.get('centro_y', 960); y0 = int(np.clip(cy - (BAND + 40) / 2, 0, H - BAND - 40)); top = np.zeros((H, W, 3), np.float32); top[:BAND + 40] = c[y0:y0 + BAND + 40]
                f = dividido(pb(top) if v.get('pb') else top, t)
            elif tp == 'foto':
                f = zoom(foto_cheia(v['arquivo']), 1.0 + 0.06 * clip01(lt / max(0.1, v['ate'] - v['de'])), 540, 1100)
            elif tp == 'pronto':
                f = vid(v['arquivo'], v.get('inicio', 0) + lt * v.get('vel', 1))
            else: f = narrador(t)
            if v.get('pb') and tp != 'dividido': f = pb(f)
    for l0 in LUZ: f = leak(f, (t - l0 + 0.25) / 0.9)
    mask = np.zeros((H, W), np.float32)
    if REC is not None and any(e.get('t0', 0) <= t < e.get('t1', DUR) and e['tipo'] in ('texto_atras', 'moldura', 'adesivo', 'lupa', 'orbita') for e in EF):
        G['_mk']['m'] = mascara_estavel(f, G['_mk'].get('m')); mask = G['_mk']['m']
    f = frame_antes_mascara(t, f, mask); f = aplica(f, t, mask)
    esc_ = max([P(t, e['de'], e['de'] + 0.25) * (1 - P(t, e['ate'] - 0.2, e['ate'])) for e in ESC if e['de'] <= t < e['ate']] or [0])
    if esc_ > 0: f = f * (1 - cfg.get('escurecer_escrita', 0.22) * esc_)   # tela escurece um pouco enquanto a mão escreve
    L = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    for e in ESC:
        if e['de'] <= t < e['ate']:
            s = e['texto']; n_ = max(1, int(len(s) * clip01((t - e['de']) / max(0.3, len(s) / 16)))); y = e.get('y', 1040 if ED_ON else 1180) + (118 if ED_ON else 92) * e.get('linha', 0)
            d.text((93, y + 4), s[:n_], font=FHW, fill=(0, 0, 0, 150), anchor='ls', stroke_width=1, stroke_fill=(0, 0, 0, 150)); d.text((90, y), s[:n_], font=FHW, fill=(255, 255, 255, 255), anchor='ls', stroke_width=1, stroke_fill=(255, 255, 255, 255))
    if PR and t >= PRT:
        u = clip01((t - PRT) / 0.4); sc = 0.25 + 0.75 * (1 + 2.7 * (u - 1) ** 3 + 1.7 * (u - 1) ** 2)
        c = PCARD.resize((max(1, int(PCARD.width * sc)), max(1, int(PCARD.height * sc))), Image.LANCZOS)
        if u < 1: c.putalpha(c.split()[3].point(lambda v_: int(v_ * min(1, u * 2.5))))
        L.alpha_composite(c, (int(W / 2 - c.width / 2), int(PR.get('y', 1340) - c.height / 2)))
    f = textos_rgba(f, L)
    if not any(e['de'] <= t < e['ate'] for e in ESC):  # escrita à mão na tela = a legenda para (volta quando a escrita sai)
        f = legenda(f, t)                               # a legenda continua junto do card, como na referência
    f = manchete(f, t)
    return f * clip01(t / 0.12) * clip01((DUR - t) / 0.5)

# ------------------------------------------------------------------ áudio: narração + fala do paciente (mesmo volume) + música baixinha opcional
def audio(path):
    SR = 48000; out = np.zeros(int(DUR * SR) + SR, np.float32); fd = int(0.012 * SR); cache_a = {}
    def wav(src):
        if src not in cache_a:
            raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', Pth(cfg['narracao'] if src == 'narracao' else src), '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
            cache_a[src] = np.frombuffer(raw, np.float32)
        return cache_a[src]
    rms = lambda x: np.sqrt(np.mean(x ** 2) + 1e-12)
    ref = rms(np.concatenate([wav('narracao')[int(s * SR):int(e * SR)] for src, s, e in pieces if src == 'narracao']))
    for i, (src, s, e) in enumerate(pieces):
        seg = wav(src)[int(s * SR):int(e * SR)].copy()
        if src != 'narracao': seg *= ref / max(1e-6, rms(seg)) * 0.95
        r = np.linspace(0, 1, fd); seg[:fd] *= r; seg[-fd:] *= r[::-1]; o = int(starts[i] * SR); out[o:o + len(seg)] += seg
    out *= 0.5 / max(1e-6, np.abs(out).max())
    if cfg.get('musica'):
        raw = subprocess.run([FF, '-nostdin', '-v', 'error', '-i', cfg['musica'], '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout
        mus = np.frombuffer(raw, np.float32).copy(); mus = np.tile(mus, int(len(out) / max(1, len(mus))) + 1)[:len(out)]
        mus *= 0.10 / max(1e-6, rms(mus)) * rms(out[out != 0]) ; out += mus * 0.9
    if cfg.get('som_escrita', True) and ESC:             # um "toc" suave e redondinho quando cada item começa a ser escrito (sobe uma nota por linha)
        n = int(0.16 * SR); tt = np.arange(n) / SR; ref_ = rms(out[out != 0]); NOTAS = [880.0, 987.8, 1174.7, 1318.5]
        for e in ESC:
            o = int(e['de'] * SR)
            if o + n >= len(out): continue
            f0 = NOTAS[min(e.get('linha', 0), 3)]; fase = 2 * np.pi * np.cumsum(f0 * (1 + 0.25 * np.exp(-tt / 0.012))) / SR
            env = np.minimum(1, tt / 0.003) * np.exp(-tt / 0.045)
            tk = (np.sin(fase) + 0.25 * np.sin(2 * fase) + 0.08 * np.sin(3.9 * fase)) * env
            out[o:o + n] += tk.astype(np.float32) * ref_ * 0.55
    out = out[:int(DUR * SR)]; out[-int(0.6 * SR):] *= np.linspace(1, 0, int(0.6 * SR))
    open(path, 'wb').write(np.clip(out, -1, 1).astype(np.float32).tobytes()); return SR

if '--quadros' in sys.argv:                            # confere alguns quadros (tempos do vídeo final) antes de gerar tudo
    ts = [float(x) for x in sys.argv[sys.argv.index('--quadros') + 1].split(',')]; outs = []
    for t_ in ts:
        fn = os.path.splitext(OUT)[0] + f'_q{t_:05.1f}.jpg'; Image.fromarray(np.clip(frame(t_), 0, 255).astype(np.uint8)).save(fn, quality=88); outs.append(fn)
    print(json.dumps({'quadros': outs})); sys.exit()
wav = os.path.splitext(OUT)[0] + '_audio.f32'; SR = audio(wav)
enc = subprocess.Popen([FF, '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                        '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav, '-map', '0:v', '-map', '1:a', '-af', 'loudnorm=I=-14:TP=-1',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', OUT], stdin=subprocess.PIPE)
for k in range(int(DUR * FPS)): enc.stdin.write(np.clip(frame(k / FPS), 0, 255).astype(np.uint8).tobytes())
enc.stdin.close(); enc.wait(); os.remove(wav)
print(json.dumps({'avisos': avisos, 'video': OUT, 'duracao_s': round(DUR, 2), 'cortes': len(pieces), 'folha': folha(OUT, os.path.splitext(OUT)[0] + '_folha.jpg', 18)}, ensure_ascii=False))
