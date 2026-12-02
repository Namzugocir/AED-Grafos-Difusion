"""Comprueba los invariantes y agrega las cascadas y curvas de la v0.7."""
import argparse
import csv
import math
import statistics as st
from collections import defaultdict
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]/'results'
POL={'organica','temprana','tardia','repartida','adaptativa_tiempo','diversa_temprana','cuota_igual','cuota_adaptativa'}

def write(path,header,rows):
    with path.open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,lineterminator='\n');w.writerow(header);w.writerows(rows)

def fmt(x):return f'{x:.8f}'
def ci(x):
    m=st.mean(x); h=1.96*st.stdev(x)/math.sqrt(len(x));return m,m-h,m+h

def analyze(nombre,n,suf):
    groups=defaultdict(list); pairs=defaultdict(dict)
    with (ROOT/f'hibrida_{nombre}{suf}.csv').open(encoding='utf-8',newline='') as f:
        for row in csv.DictReader(f):
            d={k:int(v) for k,v in row.items() if k not in {'origen','politica','curva'}}
            d.update(origen=row['origen'],politica=row['politica'],curva=list(map(int,row['curva'].split(';'))))
            c=d['curva']; assert c[0]==1 and c[-1]==d['final']<=n and all(a<=b for a,b in zip(c,c[1:]))
            assert d['ultima_ronda']==len(c)-1 and d['intentos']==d['externos']+d['rechazos']+d['redundantes']
            d['hasta']=lambda t,c=c:c[min(t,len(c)-1)]
            key=(d['p_pct'],d['rep'],d['origen']); assert d['politica'] not in pairs[key]
            pairs[key][d['politica']]=d;groups[(d['p_pct'],d['origen'],d['politica'])].append(d)
    assert len(pairs)==5*200*2 and len(groups)==5*2*8
    for (p,r,o),a in pairs.items():
        assert set(a)==POL and len({d['semilla'] for d in a.values()})==1
        assert all(d['alcance_previo2']==a['organica']['hasta'](2) for d in a.values())
        assert a['organica']['intentos']==0 and a['cuota_igual']['intentos']==10
        for k in ('temprana','tardia','repartida','adaptativa_tiempo','diversa_temprana'):
            assert a[k]['intentos']==20
            assert a[k]['final']>=a['organica']['final']
        for k in ('tardia','repartida','adaptativa_tiempo'):
            assert a[k]['final']==a['temprana']['final']
            for t in range(max(len(a[k]['curva']),len(a['temprana']['curva']))):assert a['temprana']['hasta'](t)>=a[k]['hasta'](t)
        assert a['cuota_adaptativa']['intentos'] in (5,15)
        assert a['adaptativa_tiempo']['ronda_externa']==(3 if a['organica']['hasta'](2)>=10 else 5)
        if o=='lider':
            b=pairs[(p,r,'aleatorio')];assert a['cuota_adaptativa']['intentos']+b['cuota_adaptativa']['intentos']==20
            win=a['organica']['hasta'](2)>b['organica']['hasta'](2) or (a['organica']['hasta'](2)==b['organica']['hasta'](2) and r%2==0)
            assert a['cuota_adaptativa']['intentos']==(15 if win else 5)
    summary=[];curves=[]
    for (p,o,k),ds in sorted(groups.items()):
        assert len(ds)==200
        base=[pairs[(p,d['rep'],o)]['organica'] for d in ds]
        refpol='cuota_igual' if k=='cuota_adaptativa' else 'tardia' if k=='temprana' else 'organica'
        ref=[pairs[(p,d['rep'],o)][refpol] for d in ds]
        mean=lambda key:st.mean(d[key] for d in ds)
        pct=lambda t:100*st.mean(d['hasta'](t) for d in ds)/n
        delta=[100*(d['final']-b['final'])/n for d,b in zip(ds,base)]
        diff3=[100*(d['hasta'](3)-b['hasta'](3))/n for d,b in zip(ds,ref)]
        diff5=[100*(d['hasta'](5)-b['hasta'](5))/n for d,b in zip(ds,ref)]
        difff=[100*(d['final']-b['final'])/n for d,b in zip(ds,ref)]
        summary.append([p,o,k,len(ds),*[fmt(x) for x in (mean('intentos'),mean('externos'),mean('redundantes'),mean('rechazos'),pct(3),pct(5),pct(10),100*mean('final')/n,mean('ultima_ronda'),st.mean(delta))],refpol,*map(fmt,ci(diff3)),*map(fmt,ci(diff5)),*map(fmt,ci(difff))])
        for t in range(max(len(d['curva']) for d in ds)):
            curves.append([p,o,k,t,fmt(pct(t))])
    write(ROOT/f'resumen_hibrida_{nombre}{suf}.csv',['p_pct','origen','politica','reps','intentos_medios','externos_medios','redundantes_medios','rechazos_medios','r3_pct','r5_pct','r10_pct','final_pct','ultima_ronda_media','ganancia_final_vs_organica_pp','comparador','delta3_pp','delta3_ic_inf','delta3_ic_sup','delta5_pp','delta5_ic_inf','delta5_ic_sup','delta_final_pp','delta_final_ic_inf','delta_final_ic_sup'],summary)
    write(ROOT/f'curvas_hibrida_{nombre}{suf}.csv',['p_pct','origen','politica','ronda','alcance_pct'],curves)
    competition=[]
    for p in (1,5,10,20,50):
        for k in ('cuota_igual','cuota_adaptativa'):
            a=[pairs[(p,r,'lider')][k] for r in range(200)]; b=[pairs[(p,r,'aleatorio')][k] for r in range(200)]
            gap=[100*(x['final']-y['final'])/n for x,y in zip(a,b)]
            delta=[g-100*(pairs[(p,r,'lider')]['cuota_igual']['final']-pairs[(p,r,'aleatorio')]['cuota_igual']['final'])/n for r,g in enumerate(gap)]
            # Suma de alcances por contenido, NO usuarios unicos conjuntos.
            total=[100*(x['final']+y['final'])/n for x,y in zip(a,b)]
            totaldelta=[t-100*(pairs[(p,r,'lider')]['cuota_igual']['final']+pairs[(p,r,'aleatorio')]['cuota_igual']['final'])/n for r,t in enumerate(total)]
            competition.append([p,k,*map(fmt,[st.mean(x['intentos'] for x in a),st.mean(x['intentos'] for x in b),st.mean(x['intentos']==15 for x in a)*100,st.mean(gap),st.mean(total),*ci(delta),*ci(totaldelta)])])
    write(ROOT/f'cuotas_hibrida_{nombre}{suf}.csv',['p_pct','politica','cuota_lider','cuota_aleatorio','lider_recibe_15_pct','brecha_final_pp','suma_alcances_pct','delta_brecha_pp','delta_brecha_ic_inf','delta_brecha_ic_sup','delta_suma_pp','delta_suma_ic_inf','delta_suma_ic_sup'],competition)
    print(f'OK {nombre}: {len(pairs)*8} cascadas, presupuestos, curvas e invariantes')

def main():
    p=argparse.ArgumentParser();p.add_argument('--referencia',action='store_true');a=p.parse_args();suf='' if a.referencia else '_local'
    for nombre,n in [('facebook',4039),('email',1005)]: analyze(nombre,n,suf)
if __name__=='__main__':main()
