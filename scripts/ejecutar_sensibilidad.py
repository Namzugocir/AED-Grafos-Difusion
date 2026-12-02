"""Ejecuta los experimentos complementarios de la tanda 4 en C++17."""
import argparse
import os
import subprocess
from pathlib import Path
from ejecutar_difusion import DATASETS
ROOT = Path(__file__).resolve().parents[1]

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--referencia', action='store_true')
    a = p.parse_args()
    suf = '' if a.referencia else '_local'
    exe = ROOT / ('sensibilidad.exe' if os.name == 'nt' else 'sensibilidad')
    for dataset, nombre in DATASETS:
        print(f'{nombre}: sensibilidad y horizonte...', flush=True)
        subprocess.run([str(exe), f'data/processed/{dataset}.txt',
                        f'results/rankings_influencia_{nombre}{suf}.txt',
                        'experiments/umbrales_sensibilidad.txt',
                        f'results/sensibilidad_{nombre}{suf}.csv',
                        f'results/horizonte_{nombre}{suf}.csv',
                        f'results/seleccion_horizonte_{nombre}{suf}.csv'], cwd=ROOT, check=True)

if __name__ == '__main__':
    main()
