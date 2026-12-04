#!/usr/bin/env python3
"""Escolhe uma música da biblioteca VideoClínica IA pela PASTA do tipo de vídeo.

A biblioteca não tem lista fixa de faixas: o script lê o que existir em
musicas/<pasta-do-modelo>/ no GitHub. Jogou um MP3 novo na pasta, ele já entra no sorteio.

Uso:
  python3 musica.py <modelo>                 # ex.: "na batida", "04", "momentos", "efeitos"
  python3 musica.py <modelo> --duracao 18    # só faixas com pelo menos 18 s
  python3 musica.py <modelo> --batidas       # também devolve BPM e tempos das batidas (librosa)
  python3 musica.py --pastas                 # lista as pastas disponíveis

Saída: JSON com o caminho local da faixa escolhida.

Regra: variar sempre. Sorteia entre as faixas da pasta e não repete nenhuma
até ter usado todas (o histórico fica em <cache>/usadas.json).
"""
import json, os, random, subprocess, sys, unicodedata, re, urllib.request

REPO = 'https://github.com/felipereisbr-work/videoscomia'
API = 'https://api.github.com/repos/felipereisbr-work/videoscomia/contents/musicas'
RAW = 'https://raw.githubusercontent.com/felipereisbr-work/videoscomia/main/musicas'
CACHE = os.environ.get('VIDEOCLINICA_CACHE', '/tmp/videoclinica_musicas')
EXT = ('.mp3', '.wav', '.m4a', '.aac', '.ogg', '.flac')

def slug(s):
    s = unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', s).strip('-')

def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, capture_output=True, text=True)

# ---------- acesso ao repositório: git (sparse) e, se falhar, API do GitHub
def repo_dir():
    d = os.path.join(CACHE, 'repo')
    if not os.path.isdir(os.path.join(d, '.git')):
        os.makedirs(CACHE, exist_ok=True)
        r = sh('git', 'clone', '-q', '--depth', '1', '--filter=blob:none', '--sparse', REPO, d)
        if r.returncode: return None
    else:
        sh('git', 'fetch', '-q', '--depth', '1', 'origin', cwd=d); sh('git', 'reset', '-q', '--hard', 'FETCH_HEAD', cwd=d)
    return d

def pastas_git(d):
    r = sh('git', 'ls-tree', '-d', '--name-only', 'HEAD', 'musicas/', cwd=d)
    return [os.path.basename(p) for p in r.stdout.split()]

def arquivos_git(d, pasta):
    sh('git', 'sparse-checkout', 'add', f'musicas/{pasta}', cwd=d)
    p = os.path.join(d, 'musicas', pasta)
    return [os.path.join(p, f) for f in sorted(os.listdir(p)) if f.lower().endswith(EXT)] if os.path.isdir(p) else []

def api(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'videoclinica'}), timeout=30) as r:
        return json.load(r)

def pastas_api():
    return [i['name'] for i in api(API) if i['type'] == 'dir']

def arquivos_api(pasta):
    out = []
    for i in api(f'{API}/{pasta}'):
        if i['type'] == 'file' and i['name'].lower().endswith(EXT):
            dst = os.path.join(CACHE, 'dl', pasta, i['name'])
            out.append((dst, i['download_url']))
    return out

# ---------- escolha da pasta pelo nome do modelo
def resolver(pedido, pastas):
    q = slug(pedido)
    if q.startswith('efeito'): q = 'efeitos'                         # qualquer efeito usa a pasta efeitos
    num = re.search(r'\d+', q)
    if num and not q.startswith('efeitos'): q = num.group()          # "modelo 4", "reels 04" -> "4"
    else: q = re.sub(r'^(modelo|reels)-', '', q)                       # "reels-momentos" -> "momentos"
    EMPRESTA = {'09': ('atendimento', '03-reels-momentos'), '10': ('mosaico', '04-reels-na-batida')}   # modelo novo sem pasta própria ainda
    for n_, (nome, pasta) in EMPRESTA.items():
        if q in (n_, n_.lstrip('0')) or nome in q: q = next((p for p in pastas if p.startswith(n_)), pasta)
    for p in pastas:                                   # "04" ou "04-reels-na-batida"
        if p == q or p.split('-')[0] == q.zfill(2) and q.isdigit(): return p
    hits = [p for p in pastas if q in p]               # "na-batida", "momentos", "efeitos"
    if len(hits) == 1: return hits[0]
    if hits: return min(hits, key=len)
    sys.exit(json.dumps({'erro': f'pasta não encontrada para "{pedido}"', 'pastas': pastas}, ensure_ascii=False))

def _ff():
    import shutil
    f = shutil.which('ffmpeg')
    if f: return f
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

def duracao(path):
    e = sh(_ff(), '-hide_banner', '-i', path).stderr
    m = re.search(r'Duration: (\d+):(\d+):([\d.]+)', e)
    return int(m[1]) * 3600 + int(m[2]) * 60 + float(m[3]) if m else 0.0

def main():
    a = sys.argv[1:]
    d = repo_dir()
    pastas = pastas_git(d) if d else pastas_api()
    if not a or a[0] == '--pastas':
        print(json.dumps({'pastas': pastas}, ensure_ascii=False, indent=1)); return
    pasta = resolver(a[0], pastas)
    minimo = float(a[a.index('--duracao') + 1]) if '--duracao' in a else 25   # faixas muito curtas (13–22 s) não cabem nos modelos

    if d:
        cand = [(p, None) for p in arquivos_git(d, pasta)]
    else:
        cand = arquivos_api(pasta)
    BLOQUEADAS = {('03-reels-momentos', '12-momentos.mp3')}           # têm propaganda/locução (marca d'água falada): nunca usar
    cand = [c for c in cand if (pasta, os.path.basename(c[0])) not in BLOQUEADAS]
    if not cand: sys.exit(json.dumps({'erro': f'pasta musicas/{pasta} está vazia'}, ensure_ascii=False))
    if d and minimo:                                   # só entram na rodada as faixas com a duração mínima
        longas = [c for c in cand if duracao(c[0]) >= minimo]
        if longas: cand = longas

    # variar: sorteia entre as não usadas; quando todas já foram usadas, recomeça a rodada
    hist_p = os.path.join(CACHE, 'usadas.json')
    try: hist = json.load(open(hist_p))
    except Exception: hist = {}
    usadas = set(hist.get(pasta, []))
    ultima = hist.get('_ultima', {}).get(pasta)
    livres = [c for c in cand if os.path.basename(c[0]) not in usadas]
    if not livres:                                     # rodada completa: recomeça, sem repetir a última
        usadas = set(); livres = [c for c in cand if os.path.basename(c[0]) != ultima] or cand
    random.shuffle(livres)

    aviso = None
    for path, url in livres:
        if url and not os.path.exists(path):
            os.makedirs(os.path.dirname(path), exist_ok=True); urllib.request.urlretrieve(url, path)
        dur = duracao(path)
        if dur >= minimo: break
    else:
        path, url = max(livres, key=lambda c: duracao(c[0]) if os.path.exists(c[0]) else 0); dur = duracao(path)
        aviso = f'nenhuma faixa da pasta tem {minimo:g} s; usei a mais longa ({dur:.1f} s) — repetir/emendar a faixa ou encurtar o vídeo'

    usadas.add(os.path.basename(path)); hist[pasta] = sorted(usadas); hist.setdefault('_ultima', {})[pasta] = os.path.basename(path)
    json.dump(hist, open(hist_p, 'w'))
    res = {'pasta': pasta, 'arquivo': os.path.basename(path), 'caminho': path, 'duracao_s': round(dur, 2),
           'faixas_na_pasta': len(cand), 'ja_usadas_nesta_rodada': len(usadas)}
    if aviso: res['aviso'] = aviso

    if '--batidas' in a:
        import numpy as np, librosa
        y, sr = librosa.load(path, sr=22050, mono=True)
        tempo, fr = librosa.beat.beat_track(y=y, sr=sr)
        res['bpm'] = round(float(np.atleast_1d(tempo)[0]), 1)
        res['batidas'] = [round(float(t), 3) for t in librosa.frames_to_time(fr, sr=sr)]
    print(json.dumps(res, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
