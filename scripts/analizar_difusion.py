"""Estadistica descriptiva de las cascadas calculadas por C++; no simula grafos."""
import argparse
import csv
import json
import statistics as st
from collections import defaultdict
from pathlib import Path
from ejecutar_difusion import DATASETS, REPETICIONES, SEMILLA
ROOT = Path(__file__).resolve().parents[1]
PROBS = (1,5,10,20,50)

def cargar(ruta):
    with ruta.open(encoding='utf-8', newline='') as f:
        return [{**{k:int(r[k]) for k in ('p_pct','rep','origen','alcance','rondas','suma_distancias')},
                 'modelo':r['modelo'],'estrategia':r['estrategia'],'curva':list(map(int,r['curva'].split(';')))} for r in csv.DictReader(f)]

def analizar(nombre, suf):
    filas = cargar(ROOT/'results'/f'difusion_{nombre}{suf}.csv')
    n = json.loads((ROOT/'results'/f'centralidad_{nombre}{suf}.json').read_text(encoding='utf-8'))['vertices']
    grupos = defaultdict(list); indices = {}
    for r in filas:
        k=(r['modelo'],r['estrategia'],r['p_pct']); grupos[k].append(r)
        idr=(*k,r['rep']); assert idr not in indices; indices[idr]=r
        c=r['curva']; assert c[0]==1 and c[-1]==r['alcance']<=n and len(c)==r['rondas']+1
        assert all(b>a for a,b in zip(c,c[1:])) and r['suma_distancias']==sum(i*(c[i]-c[i-1]) for i in range(1,len(c)))
    modelos={'original','proyeccion'} if nombre=='email' else {'original'}
    estrategias={'aleatorio','top10_grado','top10_armonica','top10_intermediacion','lider_grado'}
    if nombre=='facebook': estrategias|={'caso58','control_grado58'}
    assert set(grupos)=={(m,e,p) for m in modelos for e in estrategias for p in PROBS}
    for m in modelos:
        for e in estrategias:
            for i in range(REPETICIONES):
                rs=[indices[m,e,p,i] for p in PROBS]
                assert len({r['origen'] for r in rs})==1
                assert all(a['alcance']<=b['alcance'] for a,b in zip(rs,rs[1:]))
                for a,b in zip(rs,rs[1:]):
                    assert all(a['curva'][min(t,a['rondas'])]<=b['curva'][min(t,b['rondas'])] for t in range(max(a['rondas'],b['rondas'])+1))
    if nombre=='email':
        for e in estrategias:
            for p in PROBS:
                for i in range(REPETICIONES):
                    a,b=indices['original',e,p,i],indices['proyeccion',e,p,i]
                    assert a['origen']==b['origen'] and a['alcance']<=b['alcance']
    resumen=[]; curvas=[]
    for (m,e,p),rs in sorted(grupos.items()):
        assert len(rs)==REPETICIONES and {r['rep'] for r in rs}==set(range(REPETICIONES))
        alc=[r['alcance'] for r in rs]
        final={'modelo':m,'estrategia':e,'p_pct':p,'repeticiones':len(rs),
               'alcance_medio':st.mean(alc),'alcance_mediana':st.median(alc),'alcance_sd':st.stdev(alc),
               'alcance_pct':100*st.mean(alc)/n,'sin_retransmision_pct':100*sum(x==1 for x in alc)/len(rs),
               'rondas_medias':st.mean(r['rondas'] for r in rs),
               'alcance_t3_pct':100*st.mean(r['curva'][min(3,r['rondas'])] for r in rs)/n}
        if m=='proyeccion':
            dif=[r['alcance']-indices['original',e,p,r['rep']]['alcance'] for r in rs]
            final['ganancia_vs_original_pp']=100*st.mean(dif)/n
        resumen.append(final)
        for t in range(max(r['rondas'] for r in rs)+1):
            curvas.append({'modelo':m,'estrategia':e,'p_pct':p,'ronda':t,'alcance_medio_pct':100*st.mean(r['curva'][min(t,r['rondas'])] for r in rs)/n})
    for base, datos in [('resumen_difusion',resumen),('curvas_difusion',curvas)]:
        ruta=ROOT/'results'/f'{base}_{nombre}{suf}.csv'
        campos=list(dict.fromkeys(k for r in datos for k in r))
        with ruta.open('w',encoding='utf-8',newline='') as f:
            w=csv.DictWriter(f,fieldnames=campos); w.writeheader(); w.writerows(datos)
    print(f'{nombre}: {len(filas)} cascadas verificadas; resumen y curvas guardados')
    for r in resumen:
        if r['p_pct']==5 and r['modelo']=='original': print(f"  {r['estrategia']}: {r['alcance_pct']:.2f}% (p=5%)")

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--referencia',action='store_true'); a=p.parse_args()
    for _,nombre in DATASETS: analizar(nombre,'' if a.referencia else '_local')
