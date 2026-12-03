#!/usr/bin/env python3
"""Limpar a fala de QUALQUER vídeo com alguém falando — regra básica de todos os modelos e efeitos.

Tira as pausas (> 0,3 s), e o que você mandar tirar: vícios de linguagem ("né", "tipo", "hã", "então" repetido),
gaguejos, recomeços ("clique no perfil aqui do meu... então clique no link"), palavra repetida, frase errada.
Corta sempre no silêncio entre as palavras e deixa o final respirar (~0,8 s).

Uso:
  1) python3 limpar_fala.py video.mov --palavras
       → todas as palavras com o tempo (transcrição em pedaços curtos: mostra gaguejos, "né" e recomeços como são)
         + "suspeitos": vícios, palavras repetidas e recomeços que o script achou sozinho (confira e decida)
  2) python3 limpar_fala.py video.mov saida_limpa.mp4 '{"tirar": [[12.3, 12.9], [40.1, 42.0]], "de": 0, "ate": 60}'
       → gera o vídeo limpo (mesma imagem e som, sem as pausas e sem os trechos tirados)
  3) Use o vídeo LIMPO no modelo/efeito. Depois, o conferente (conferir.py) confere a fala do vídeo final.
"""
import sys, os, json, subprocess, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vc import FF, info
import ia

VID = sys.argv[1]
VICIOS = {'né', 'tipo', 'hã', 'ahn', 'éé', 'hum', 'tá', 'assim'}
norm = lambda w: w.lower().strip('.,!?…"\'')

def suspeitos(ws):
    out = []
    for k, w in enumerate(ws):
        n = norm(w['w'])
        if n in VICIOS: out.append({'t0': w['t0'], 't1': w['t1'], 'palavra': w['w'], 'motivo': 'vício de linguagem (confira se não é parte da frase)'})
        if k and norm(ws[k - 1]['w']) == n and len(n) > 1: out.append({'t0': ws[k - 1]['t0'], 't1': w['t1'], 'palavra': n, 'motivo': 'palavra repetida'})
        if w['w'].endswith('...') or w['w'].endswith('…'): out.append({'t0': w['t0'], 't1': w['t1'], 'palavra': w['w'], 'motivo': 'frase interrompida — provável recomeço logo depois'})
    for k in range(len(ws) - 3):                                       # recomeço: as mesmas 2 palavras voltam logo depois
        a = (norm(ws[k]['w']), norm(ws[k + 1]['w']))
        for j in range(k + 2, min(k + 9, len(ws) - 1)):
            if (norm(ws[j]['w']), norm(ws[j + 1]['w'])) == a and len(a[0] + a[1]) > 4:
                out.append({'t0': ws[k]['t0'], 't1': ws[j]['t0'], 'palavra': ' '.join(a), 'motivo': 'recomeço: tire do primeiro até o segundo começo'}); break
    return out

if '--palavras' in sys.argv:
    ws = ia.transcrever_fala(VID)
    print(json.dumps({'duracao': info(VID)['dur'], 'palavras': [{'t0': round(w['t0'], 2), 't1': round(w['t1'], 2), 'w': w['w']} for w in ws],
                      'suspeitos': suspeitos(ws)}, ensure_ascii=False)); sys.exit()

OUT = sys.argv[2]; cfg = json.loads(sys.argv[3]) if len(sys.argv) > 3 else {}
dur = info(VID)['dur']; ws = ia.transcrever_fala(VID)
de, ate = cfg.get('de', 0.0), cfg.get('ate', dur)
tirar = [[ia.silencio_perto(VID, a, 0.15), ia.silencio_perto(VID, b, 0.15)] for a, b in cfg.get('tirar', [])]
ws = [w for w in ws if de - 0.01 <= w['t0'] and w['t1'] <= ate + 0.01]
if not ws: sys.exit('nenhuma fala entre "de" e "ate"')
pausa = cfg.get('pausa', 0.30); pec = []; cur = [ws[0]['t0'], ws[0]['t1']]
for a, b in zip(ws, ws[1:]):
    if b['t0'] - cur[1] >= pausa: pec.append(cur); cur = [b['t0'], b['t1']]
    else: cur[1] = b['t1']
pec.append(cur)
pec = [[max(0, ia.silencio_perto(VID, s - 0.06, 0.06)), min(dur, ia.silencio_perto(VID, e + 0.10, 0.08))] for s, e in pec]
pec[-1][1] = min(dur - 0.05, pec[-1][1] + cfg.get('respiro_final', 0.8))
for a, b in tirar:
    novo = []
    for s, e in pec:
        if e <= a or s >= b: novo.append([s, e]); continue
        if a - s > 0.06: novo.append([s, a])
        if e - b > 0.06: novo.append([b, e])
    pec = novo
for k in range(len(pec) - 1):
    if pec[k][1] > pec[k + 1][0]: pec[k][1] = pec[k + 1][0]
pec = [p for p in pec if p[1] - p[0] > 0.08]

# monta: cada pedaço vira um arquivo (imagem e som juntos, fade de 12 ms no som pra não estalar) e depois emenda tudo
tmp = tempfile.mkdtemp(); lista = []; n = len(pec)
for i, (s, e) in enumerate(pec):
    fn = os.path.join(tmp, f'p{i:03d}.mp4')
    r = subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-ss', f'{s:.3f}', '-i', VID, '-t', f'{e - s:.3f}',
                        '-af', f'afade=t=in:d=0.012,afade=t=out:st={max(0, e - s - 0.012):.3f}:d=0.012',
                        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', fn],
                       capture_output=True, text=True)
    if r.returncode: sys.exit(f'erro no pedaço {i}: ' + r.stderr[-400:])
    lista.append(f"file '{fn}'")
open(os.path.join(tmp, 'lista.txt'), 'w').write('\n'.join(lista))
r = subprocess.run([FF, '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', os.path.join(tmp, 'lista.txt'), '-c', 'copy', '-movflags', '+faststart', OUT],
                   capture_output=True, text=True)
if r.returncode: sys.exit('erro ao emendar: ' + r.stderr[-400:])
final = ia.transcrever_fala(OUT)
print(json.dumps({'video': OUT, 'antes_s': round(ate - de, 1), 'depois_s': round(info(OUT)['dur'], 1), 'cortes': n - 1,
                  'fala_limpa': ' '.join(w['w'] for w in final), 'suspeitos_que_sobraram': suspeitos(final),
                  'leia': 'Leia a fala_limpa inteira. Sobrou vício, recomeço ou corte estranho? ajuste "tirar" e gere de novo.'}, ensure_ascii=False))
