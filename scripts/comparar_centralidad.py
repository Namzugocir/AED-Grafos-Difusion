"""Compara los resultados completos con tolerancia numérica."""
import json
import math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for nombre in ('facebook','email'):
    a,b=(json.loads((ROOT/'results'/f'centralidad_{nombre}{s}.json').read_text(encoding='utf-8')) for s in ('','_local'))
    if a.keys()!=b.keys(): raise SystemExit('Campos distintos: '+nombre)
    for k,x in a.items():
        y=b[k]
        if k in ('armonica_saliente','intermediacion'):
            ok=len(x)==len(y) and all(math.isclose(i,j,rel_tol=1e-10,abs_tol=1e-12) for i,j in zip(x,y))
        else: ok=x==y
        if not ok: raise SystemExit(f'ERROR {nombre}: {k}')
    print(f'OK {nombre}: centralidades coincidentes')
