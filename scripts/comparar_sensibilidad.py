"""Comprueba los CSV de la tanda 4, normalizando solo los saltos de linea."""
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1] / 'results'
for red in ('facebook','email'):
    for base in ('sensibilidad','horizonte','seleccion_horizonte'):
        ref = (ROOT / f'{base}_{red}.csv').read_text(encoding='utf-8')
        local = (ROOT / f'{base}_{red}_local.csv').read_text(encoding='utf-8')
        if ref != local:
            raise SystemExit(f'ERROR: {base}_{red} difiere de referencia')
    print(f'OK {red}: sensibilidad, horizonte y seleccion coincidentes')
