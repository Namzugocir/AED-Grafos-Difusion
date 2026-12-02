"""Prepara candidatos desde centralidades C++ y ejecuta el simulador C++."""
import argparse
import csv
import hashlib
import json
import os
import subprocess
from pathlib import Path
from analizar_centralidad import ranking

ROOT = Path(__file__).resolve().parents[1]
DATASETS = [('facebook_combined', 'facebook'), ('email-Eu-core', 'email')]
REPETICIONES = 200
SEMILLA = 44026

def candidatos(dataset, nombre, suf):
    c = json.loads((ROOT / 'results' / f'centralidad_{nombre}{suf}.json').read_text(encoding='utf-8'))
    ordenes = {k: ranking(c[k]) for k in ('grado_salida', 'armonica_saliente', 'intermediacion')}
    grupos = {'top10_grado': ordenes['grado_salida'][:10],
              'top10_armonica': ordenes['armonica_saliente'][:10],
              'top10_intermediacion': ordenes['intermediacion'][:10],
              'lider_grado': ordenes['grado_salida'][:1]}
    if nombre == 'facebook':
        with (ROOT / 'data/processed' / f'{dataset}_ids.csv').open(encoding='utf-8', newline='') as f:
            ids = {int(r['id_original']): int(r['id_grafo']) for r in csv.DictReader(f)}
        u = ids[58]
        grupo = [v for v, grado in enumerate(c['grado_salida']) if grado == c['grado_salida'][u] and v != u]
        # Muestra fija de 10 controles de igual grado, orden pseudoaleatorio por SHA-256.
        grupo.sort(key=lambda v: hashlib.sha256(f'{SEMILLA}:control:{v}'.encode('ascii')).digest())
        if len(grupo) < 10: raise ValueError('Controles insuficientes')
        grupos['caso58'] = [u]
        grupos['control_grado58'] = grupo[:10]
    return grupos

def main():
    p = argparse.ArgumentParser(); p.add_argument('--referencia', action='store_true'); a = p.parse_args()
    suf = '' if a.referencia else '_local'
    exe = ROOT / ('difusion.exe' if os.name == 'nt' else 'difusion')
    for dataset, nombre in DATASETS:
        grupos = candidatos(dataset, nombre, suf)
        ruta = ROOT / 'results' / f'candidatos_difusion_{nombre}{suf}.txt'
        ruta.write_text(str(len(grupos))+'\n'+''.join(f'{k} {len(v)} '+ ' '.join(map(str,v))+'\n' for k,v in grupos.items()), encoding='utf-8')
        print(f'Simulando {nombre}: {REPETICIONES} realizaciones por probabilidad y estrategia...', flush=True)
        subprocess.run([str(exe), f'data/processed/{dataset}.txt', str(ruta),
                        f'results/difusion_{nombre}{suf}.csv', str(REPETICIONES), str(SEMILLA)], cwd=ROOT, check=True)

if __name__ == '__main__': main()
