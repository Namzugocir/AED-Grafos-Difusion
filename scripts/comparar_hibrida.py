"""Comparacion de resultados completos, no de tiempos de pared."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'results'
for nombre in ('facebook','email'):
    for pref in ('hibrida','resumen_hibrida','curvas_hibrida','cuotas_hibrida'):
        a=(ROOT/f'{pref}_{nombre}.csv').read_text(encoding='utf-8')
        b=(ROOT/f'{pref}_{nombre}_local.csv').read_text(encoding='utf-8')
        if a!=b:raise SystemExit(f'DIFERENCIA: {pref}_{nombre}.csv')
    print(f'OK {nombre}: cascadas hibridas, curvas y cuotas coincidentes')
