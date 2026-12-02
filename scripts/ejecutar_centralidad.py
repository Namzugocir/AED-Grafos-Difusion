"""Ejecuta los algoritmos C++ sobre los grafos procesados."""
import os
import subprocess
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if __name__=='__main__':
    exe=ROOT/('aed.exe' if os.name=='nt' else 'aed')
    for dataset,nombre in [('facebook_combined','facebook'),('email-Eu-core','email')]:
        print('Calculando '+nombre+'...',flush=True)
        subprocess.run([str(exe),f'data/processed/{dataset}.txt','--centralidad',f'results/centralidad_{nombre}_local.json'],cwd=ROOT,check=True)
