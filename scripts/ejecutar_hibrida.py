"""Ejecuta el experimento híbrido C++ con semillas y presupuestos reproducibles."""
import argparse
import os
import subprocess
from pathlib import Path
from ejecutar_difusion import DATASETS
ROOT=Path(__file__).resolve().parents[1]

def main():
    p=argparse.ArgumentParser(); p.add_argument('--referencia',action='store_true'); a=p.parse_args()
    suf='' if a.referencia else '_local'
    exe=ROOT/('hibrida.exe' if os.name=='nt' else 'hibrida')
    for dataset,nombre in DATASETS:
        print(f'{nombre}: simulacion hibrida...',flush=True)
        subprocess.run([str(exe),f'data/processed/{dataset}.txt',f'results/hibrida_{nombre}{suf}.csv','200','66026'],cwd=ROOT,check=True)
if __name__=='__main__':main()
