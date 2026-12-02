"""Compara resultados de referencia y locales; tolerancia solo en floats."""
import json
import math
from pathlib import Path

for nombre in ('facebook','email'):
    base = Path('results') / ('estructura_'+nombre)
    a = json.loads(base.with_suffix('.json').read_text(encoding='utf-8'))
    b = json.loads(base.with_name(base.name+'_local').with_suffix('.json').read_text(encoding='utf-8'))
    diferencias = []
    for k in sorted(a.keys() | b.keys()):
        x,y = a.get(k),b.get(k)
        iguales = k in a and k in b and (math.isclose(x,y,rel_tol=1e-12) if isinstance(x,float) and isinstance(y,(int,float)) else x==y)
        if not iguales:
            diferencias.append(k)
    if diferencias:
        raise SystemExit(f'ERROR {nombre}: {diferencias}')
    print(f'OK {nombre}: resultados coincidentes')
