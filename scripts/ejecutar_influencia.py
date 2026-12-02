"""Prepara rankings de v0.3 y ejecuta la seleccion/evaluacion C++ de v0.5."""
import argparse
import json
import os
import subprocess
from pathlib import Path
from analizar_centralidad import ranking
from ejecutar_difusion import DATASETS
ROOT=Path(__file__).resolve().parents[1]
ENTRENAMIENTO=64
EVALUACION=200
SEMILLA=55026

def main():
    p=argparse.ArgumentParser(); p.add_argument('--referencia',action='store_true'); a=p.parse_args()
    suf='' if a.referencia else '_local'
    exe=ROOT/('influencia.exe' if os.name=='nt' else 'influencia')
    for dataset,nombre in DATASETS:
        c=json.loads((ROOT/'results'/f'centralidad_{nombre}{suf}.json').read_text(encoding='utf-8'))
        ruta=ROOT/'results'/f'rankings_influencia_{nombre}{suf}.txt'
        ruta.write_text(''.join(f'{nom} 30 '+ ' '.join(map(str,ranking(c[met])[:30]))+'\n' for nom,met in [('grado','grado_salida'),('armonica','armonica_saliente'),('intermediacion','intermediacion')]),encoding='utf-8')
        print(f'{nombre}: seleccion y evaluacion de influencia...',flush=True)
        subprocess.run([str(exe),f'data/processed/{dataset}.txt',str(ruta),f'results/influencia_{nombre}{suf}.csv',f'results/seleccion_influencia_{nombre}{suf}.csv',f'results/tiempos_influencia_{nombre}{suf}.csv',str(ENTRENAMIENTO),str(EVALUACION),str(SEMILLA)],cwd=ROOT,check=True)
if __name__=='__main__':main()
