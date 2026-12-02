"""Comparacion exacta de resultados reproducibles, excluyendo tiempos de pared."""
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'results'
for nombre in ('facebook','email'):
    for pref,ext in [('influencia','csv'),('seleccion_influencia','csv'),('rankings_influencia','txt'),('resumen_influencia','csv')]:
        a=(ROOT/f'{pref}_{nombre}.{ext}').read_text(encoding='utf-8')
        b=(ROOT/f'{pref}_{nombre}_local.{ext}').read_text(encoding='utf-8')
        if a!=b: raise SystemExit(f'DIFERENCIA: {pref}_{nombre}.{ext}')
    print(f'OK {nombre}: seleccion, cascadas y resumen de influencia coincidentes')
