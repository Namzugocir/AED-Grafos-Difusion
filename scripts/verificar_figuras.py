"""Contrasta tablas numéricas que alimentan las figuras. Los tiempos se miden localmente."""
from pathlib import Path
import argparse, tempfile
import pandas as pd
import numpy as np
ROOT=Path(__file__).resolve().parents[1]
REF=ROOT/'results/referencia_figuras'; OUT=ROOT/'results/figuras'
IGNORAR={'tabla_rendimiento.csv':['mediana','q1','q3','minimo','maximo'], 'tabla_coste_beneficio.csv':['ms_con_candidatos_preparados','ms_desde_grafo_cargado']}
def comparar(a,b):
    x,y=pd.read_csv(a),pd.read_csv(b)
    # Los tiempos se comprueban por validez, no por igualdad entre equipos.
    cols=IGNORAR.get(a.name,[])
    for c in cols:
        if c not in y or not np.isfinite(y[c]).all() or not (y[c]>0).all(): raise ValueError(f'{b}: tiempo no válido {c}')
    if a.name=='tabla_rendimiento.csv':
        if not ((y.minimo<=y.q1)&(y.q1<=y.mediana)&(y.mediana<=y.q3)&(y.q3<=y.maximo)).all():raise ValueError('Cuartiles incoherentes')
    pd.testing.assert_frame_equal(x.drop(columns=cols),y.drop(columns=cols),check_exact=False,rtol=1e-8,atol=1e-7)
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--autoprueba',action='store_true');a=ap.parse_args()
    files=sorted(REF.glob('tanda*/tabla*.csv'))
    if len(files)!=16: raise SystemExit(f'Faltan tablas de referencia: {len(files)} / 16')
    for f in files:
        comparar(f,OUT/f.relative_to(REF));print('OK',f.relative_to(REF))
    # Comprueba que se han generado los 26 pares de imágenes; no afirma igualdad visual.
    expected={1:5,2:6,3:6,4:4,5:5}
    for i,n in expected.items():
        p=OUT/f'tanda{i}'
        png={x.stem for x in p.glob('*.png') if x.stat().st_size>0};svg={x.stem for x in p.glob('*.svg') if x.stat().st_size>0}
        ref_names={x.stem for x in (REF/f'tanda{i}').glob('*.png')}
        if png!=svg or png!=ref_names or len(png)!=n:raise SystemExit(f'Figuras ausentes o incorrectas: tanda {i}')
    if a.autoprueba:
        f=REF/'tanda1/tabla_eficiencia_relativa.csv'; orig=OUT/f.relative_to(REF)
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/f.name; d=pd.read_csv(orig);d.loc[0,'factor']+=1;d.to_csv(p,index=False)
            try:comparar(f,p)
            except AssertionError:print('OK control negativo: alteración deliberada del factor detectada')
            else:raise SystemExit('ERROR: el verificador aceptó un dato alterado')
    print('OK 16 tablas; 26 pares SVG/PNG presentes; tiempos no comparados numéricamente')
if __name__=='__main__':main()
