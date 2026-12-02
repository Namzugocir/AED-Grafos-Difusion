"""Validacion independiente opcional con NetworkX; no calcula resultados de entrega."""
import argparse
import json
import math
from pathlib import Path
import random
import subprocess
import tempfile
import os
import networkx as nx
ROOT = Path(__file__).resolve().parents[1]

def comprobar(g,c):
    n=len(g)
    h=nx.harmonic_centrality(g.reverse(copy=False) if g.is_directed() else g)
    b=nx.betweenness_centrality(g,normalized=True,endpoints=False)
    for u in g:
        assert c['grado_entrada'][u]==(g.in_degree(u) if g.is_directed() else g.degree(u))
        assert c['grado_salida'][u]==(g.out_degree(u) if g.is_directed() else g.degree(u))
        assert c['alcanzables_sin_origen'][u]==len(nx.single_source_shortest_path_length(g,u))-1
        assert math.isclose(c['armonica_saliente'][u],h[u]/(n-1) if n>1 else 0,rel_tol=1e-10,abs_tol=1e-12),('armonica',u)
        assert math.isclose(c['intermediacion'][u],b[u],rel_tol=1e-10,abs_tol=1e-12),('intermediacion',u)
    assert c['vertices']==n and c['dirigido']==int(g.is_directed())

def leer(p):
    with p.open() as f:
        n,m,dirigido=map(int,f.readline().split())
        g=nx.DiGraph() if dirigido else nx.Graph(); g.add_nodes_from(range(n)); g.add_edges_from(tuple(map(int,line.split())) for line in f)
    assert len(g)==n and g.number_of_edges()==m
    return g

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--local',action='store_true'); p.add_argument('--solo-pequenos',action='store_true'); args=p.parse_args()
    rng=random.Random(43026); exe=ROOT/('aed.exe' if os.name=='nt' else 'aed')
    with tempfile.TemporaryDirectory() as d:
        pth=Path(d)/'grafo.txt'; out=Path(d)/'resultado.json'; total=0
        for dirigido in (False,True):
            for n in range(12):
                for prob in (.15,.65):
                    edges=[(u,v) for u in range(n) for v in range(n) if u!=v and (dirigido or u<v) and rng.random()<prob]
                    pth.write_text(f'{n} {len(edges)} {int(dirigido)}\n'+''.join(f'{u} {v}\n' for u,v in edges))
                    subprocess.run([str(exe),str(pth),'--centralidad',str(out)],check=True,capture_output=True)
                    comprobar(leer(pth),json.loads(out.read_text())); total+=1
        print(f'OK {total} grafos pequenos aleatorios (NetworkX {nx.__version__})',flush=True)
    if not args.solo_pequenos:
        for dataset,nombre in [('facebook_combined','facebook'),('email-Eu-core','email')]:
            suf='_local' if args.local else ''
            print('Verificando '+nombre+' (puede tardar)...',flush=True)
            comprobar(leer(ROOT/'data/processed'/f'{dataset}.txt'),json.loads((ROOT/'results'/f'centralidad_{nombre}{suf}.json').read_text()))
            print('OK '+nombre+' (NetworkX)',flush=True)
