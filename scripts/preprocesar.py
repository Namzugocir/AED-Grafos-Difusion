"""Convierte SNAP en grafos simples; conserva IDs originales mediante un mapa."""
import argparse
import csv
import gzip
from pathlib import Path

def convertir(raw, out, nombre, dirigido):
    vertices, aristas = set(), set()
    with gzip.open(raw / (nombre + '.txt.gz'), 'rt') as f:
        for linea in f:
            if not linea.strip() or linea.lstrip().startswith('#'):
                continue
            u, v = map(int, linea.split())
            vertices.update((u, v))
            if u != v:
                aristas.add((u, v) if dirigido else tuple(sorted((u, v))))
    ids = {v: i for i, v in enumerate(sorted(vertices))}
    with (out / (nombre + '.txt')).open('w', encoding='utf-8', newline='\n') as f:
        f.write(f'{len(ids)} {len(aristas)} {int(dirigido)}\n')
        for u, v in sorted(aristas):
            f.write(f'{ids[u]} {ids[v]}\n')
    with (out / (nombre + '_ids.csv')).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f); w.writerow(['id_original', 'id_grafo']); w.writerows(ids.items())
    print(f'{nombre}: {len(ids)} vertices, {len(aristas)} aristas')

if __name__ == '__main__':
    p = argparse.ArgumentParser(); p.add_argument('--raw', type=Path, default=Path('data/raw')); p.add_argument('--out', type=Path, default=Path('data/processed')); a = p.parse_args(); a.out.mkdir(parents=True, exist_ok=True)
    convertir(a.raw, a.out, 'facebook_combined', False)
    convertir(a.raw, a.out, 'email-Eu-core', True)
