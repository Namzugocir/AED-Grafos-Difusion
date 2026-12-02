"""Validacion independiente. NetworkX no participa en el calculo C++."""
import argparse
import collections
import json
import math
from pathlib import Path
import networkx as nx


def particion(etiquetas):
    grupos = collections.defaultdict(set)
    for v, c in enumerate(etiquetas):
        grupos[c].add(v)
    return {frozenset(s) for s in grupos.values()}


def verificar(grafo, resultado):
    with grafo.open(encoding='utf-8') as f:
        n, m, dir_ = map(int, f.readline().split())
        g = nx.DiGraph() if dir_ else nx.Graph()
        g.add_nodes_from(range(n))
        g.add_edges_from(tuple(map(int, linea.split())) for linea in f if linea.strip())
    r = json.loads(resultado.read_text(encoding='utf-8'))
    p = g.to_undirected() if dir_ else g
    debiles = {frozenset(c) for c in nx.connected_components(p)}
    fuertes = {frozenset(c) for c in nx.strongly_connected_components(g)} if dir_ else debiles
    hist = collections.Counter()
    for u, ds in nx.all_pairs_shortest_path_length(g):
        hist.update(d for v, d in ds.items() if u != v)
    maxd = max(hist, default=0)
    cantidad = sum(hist.values())
    suma = sum(d*c for d,c in hist.items())
    pares = n*(n-1)
    esperado = {
        'vertices': n, 'aristas': m, 'dirigido': dir_,
        'aristas_proyeccion': p.number_of_edges(),
        'grados_entrada': [g.in_degree(u) if dir_ else g.degree(u) for u in range(n)],
        'grados_salida': [g.out_degree(u) if dir_ else g.degree(u) for u in range(n)],
        'articulaciones_proyeccion': sorted(nx.articulation_points(p)),
        'puentes_proyeccion': sorted([sorted(e) for e in nx.bridges(p)]),
        'pares_posibles': pares, 'pares_alcanzables': cantidad, 'suma_distancias': suma,
        'histograma_distancias': [hist[d] for d in range(maxd+1)] if cantidad else [],
        'distancia_maxima_finita': maxd if cantidad else None,
        'diametro': 0 if n==1 else maxd if pares and cantidad==pares else None,
    }
    for k, v in esperado.items():
        if r[k] != v:
            raise AssertionError(f'{grafo.name}: discrepancia en {k}')
    for k, grupos in [('debiles', debiles), ('fuertes', fuertes)]:
        assert particion(r['componentes_'+k]) == grupos, k
        assert sorted(r['tamanos_'+k]) == sorted(map(len, grupos)), k
    for k, v in [('densidad', nx.density(g) if pares else None),
                 ('reciprocidad', nx.reciprocity(g) if dir_ and m else None),
                 ('distancia_media', suma/cantidad if cantidad else None)]:
        assert (r[k] is None if v is None else math.isclose(r[k],v,rel_tol=1e-12)), k
    print(f'OK NetworkX: {grafo.name} (todas las metricas y particiones)')

if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--processed', type=Path, default=Path('data/processed'))
    p.add_argument('--results', type=Path, default=Path('results'))
    p.add_argument('--local', action='store_true', help='Verifica los JSON generados localmente')
    a = p.parse_args()
    for f, nombre in [('facebook_combined', 'facebook'), ('email-Eu-core','email')]:
        sufijo = '_local' if a.local else ''
        verificar(a.processed/(f+'.txt'), a.results/('estructura_'+nombre+sufijo+'.json'))
