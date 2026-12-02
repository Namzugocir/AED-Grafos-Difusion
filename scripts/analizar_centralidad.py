"""Análisis estadístico auxiliar. No calcula centralidades de grafos."""
import argparse
import csv
import itertools
import json
import math
import statistics
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
METRICAS=('grado_salida','armonica_saliente','intermediacion')

def ranking(xs):
    # Redondeo a 12 decimales para evitar empates espurios por redondeo binario.
    return sorted(range(len(xs)),key=lambda u:(-round(xs[u],12),u))

def rangos(xs):
    orden=ranking(xs); resultado=[0.0]*len(xs); i=0
    while i<len(xs):
        j=i+1
        while j<len(xs) and round(xs[orden[j]],12)==round(xs[orden[i]],12): j+=1
        for k in range(i,j): resultado[orden[k]]=(i+1+j)/2
        i=j
    return resultado

def spearman(a,b):
    x,y=rangos(a),rangos(b)
    return statistics.correlation(x,y) if len(x)>1 and len(set(x))>1 and len(set(y))>1 else None

def analizar(nombre,dataset,suf):
    c=json.loads((ROOT/'results'/f'centralidad_{nombre}{suf}.json').read_text(encoding='utf-8'))
    with (ROOT/'data/processed'/f'{dataset}_ids.csv').open(encoding='utf-8',newline='') as f:
        ids={int(r['id_grafo']):int(r['id_original']) for r in csv.DictReader(f)}
    metricas=METRICAS+ (('grado_entrada',) if c['dirigido'] else ())
    ordenes={k:ranking(c[k]) for k in metricas}; ranks={k:rangos(c[k]) for k in metricas}
    resumen={'vertices':c['vertices'],'correlaciones':{},'coincidencias_top':{},'lideres':{},'top10':{}}
    for a,b in itertools.combinations(metricas,2):
        clave=a+'__'+b
        resumen['correlaciones'][clave]=spearman(c[a],c[b])
        resumen['coincidencias_top'][clave]={str(k):len(set(ordenes[a][:k])&set(ordenes[b][:k])) for k in (10,50,100)}
    def fila(u):
        return {'id_grafo':u,'id_original':ids[u],**{k:c[k][u] for k in metricas},'alcanzables_sin_origen':c['alcanzables_sin_origen'][u],**{'rango_'+k:ranks[k][u] for k in metricas}}
    for k,orden in ordenes.items():
        resumen['lideres'][k]=fila(orden[0]); resumen['top10'][k]=[fila(u) for u in orden[:10]]
    with (ROOT/'results'/f'ranking_{nombre}{suf}.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(fila(0))); w.writeheader(); w.writerows(fila(u) for u in ordenes['grado_salida'])
    (ROOT/'results'/f'resumen_centralidad_{nombre}{suf}.json').write_text(json.dumps(resumen,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print(f'{nombre}: rankings y resumen guardados')
    for k,v in resumen['correlaciones'].items(): print(f'  {k}: Spearman {v:.4f}; top10 comun {resumen["coincidencias_top"][k]["10"]}')
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--referencia',action='store_true'); a=p.parse_args()
    for nombre,dataset in [('facebook','facebook_combined'),('email','email-Eu-core')]: analizar(nombre,dataset,'' if a.referencia else '_local')
