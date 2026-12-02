"""Compara cada cascada, candidatos y resumen entre plataformas."""
import csv
from pathlib import Path
from ejecutar_difusion import DATASETS
ROOT=Path(__file__).resolve().parents[1]
def filas(p):
    with p.open(encoding='utf-8',newline='') as f: return list(csv.reader(f))
if __name__=='__main__':
    for _,nombre in DATASETS:
        for base in ('difusion','resumen_difusion','curvas_difusion'):
            a=filas(ROOT/'results'/f'{base}_{nombre}.csv'); b=filas(ROOT/'results'/f'{base}_{nombre}_local.csv')
            if a!=b: raise SystemExit(f'ERROR {nombre}: diferencia en {base}')
        a=(ROOT/'results'/f'candidatos_difusion_{nombre}.txt').read_text().split(); b=(ROOT/'results'/f'candidatos_difusion_{nombre}_local.txt').read_text().split()
        if a!=b: raise SystemExit(f'ERROR {nombre}: candidatos distintos')
        print(f'OK {nombre}: cascadas, candidatos y resumen coincidentes')
