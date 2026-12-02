"""Contrasta 48 grafos de 0 a 11 vertices con NetworkX; semilla fija."""
import contextlib
import io
import os
import random
import subprocess
import tempfile
from pathlib import Path
from verificar_estructura import verificar

if __name__ == '__main__':
    rng = random.Random(42026)
    exe = Path(__file__).resolve().parents[1] / ('aed.exe' if os.name == 'nt' else 'aed')
    with tempfile.TemporaryDirectory() as t:
        p, q = Path(t)/'g.txt', Path(t)/'r.json'
        for dirigido in (0, 1):
            for n in range(12):
                for prob in (.15, .65):
                    es = [(u,v) for u in range(n) for v in range(n) if u != v and (dirigido or u < v) and rng.random() < prob]
                    p.write_text(f'{n} {len(es)} {dirigido}\n'+''.join(f'{u} {v}\n' for u,v in es), encoding='utf-8')
                    subprocess.run([str(exe), str(p), '--estructura', str(q)], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    with contextlib.redirect_stdout(io.StringIO()):
                        verificar(p, q)
    print('48 grafos pequenos aleatorios: OK')
