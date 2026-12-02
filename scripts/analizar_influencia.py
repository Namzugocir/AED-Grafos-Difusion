"""Valida y resume las cascadas; intervalos normales Monte Carlo pareados vs grado."""
import argparse
import csv
import itertools
import math
import statistics as st
from pathlib import Path
from ejecutar_influencia import EVALUACION, ENTRENAMIENTO
ROOT=Path(__file__).resolve().parents[1]
PS=(1,5,10,20,50); KS=(1,5,10,20); ESTR=('aleatoria','grado','armonica','intermediacion','diversificada','voraz')

def exigir(cond,msg):
    if not cond: raise ValueError(msg)

def leer(path):
    with path.open(encoding='utf-8',newline='') as f: return list(csv.DictReader(f))

def ids(s): return tuple(map(int,s.split(';'))) if s else ()

def analizar(nombre,suf):
    base=ROOT/'results'; n={'facebook':4039,'email':1005}[nombre]
    filas=leer(base/f'influencia_{nombre}{suf}.csv')
    seleccion={}
    for r in leer(base/f'seleccion_influencia_{nombre}{suf}.csv'):
        clave=(int(r['p_pct']),r['estrategia']); exigir(clave not in seleccion,'Seleccion repetida'); seleccion[clave]=(ids(r['orden']),ids(r['cobertura_train_total']))
    exigir(set(seleccion)=={(0,s) for s in ('pool','grado','armonica','intermediacion','diversificada')}|{(p,'voraz') for p in PS},'Selecciones inesperadas')
    pool=set(seleccion[0,'pool'][0]); exigir(len(pool)==len(seleccion[0,'pool'][0]),'Pool repetido')
    for (p,s),(orden,cob) in seleccion.items():
        exigir(len(set(orden))==len(orden) and all(0<=v<n for v in orden),'IDs de seleccion invalidos')
        if s!='pool': exigir(len(orden)==20 and set(orden)<=pool,'Orden invalido')
        if s=='voraz':
            ganancias=[b-a for a,b in zip((0,)+cob,cob)]
            exigir(len(cob)==20 and 0<=cob[-1]<=n*ENTRENAMIENTO and all(x>=0 for x in ganancias) and ganancias==sorted(ganancias,reverse=True),'Cobertura voraz invalida')
        else: exigir(not cob,'Cobertura no esperada')
    datos={}
    for r in filas:
        p,rep,k=map(int,(r['p_pct'],r['rep'],r['k'])); s=r['estrategia']; sem=ids(r['semillas']); alcance,r3,rondas,sd=map(int,(r['alcance'],r['ronda3'],r['rondas'],r['suma_distancias']))
        clave=(p,rep,k,s)
        exigir(clave not in datos,'Cascada repetida')
        exigir(p in PS and 0<=rep<EVALUACION and k in KS and s in ESTR,'Configuracion invalida')
        exigir(len(set(sem))==len(sem)==k and all(0<=v<n for v in sem),'Semillas invalidas')
        exigir(k<=r3<=alcance<=n and 0<=rondas<=alcance-k and alcance-k<=sd<=(alcance-k)*rondas,'Cascada incoherente')
        exigir((rondas==0)==(alcance==k) and (rondas>3 or r3==alcance),'Rondas incoherentes')
        if s!='aleatoria': exigir(sem==seleccion[(p if s=='voraz' else 0,s)][0][:k],'Seleccion no coincide')
        datos[clave]=(sem,alcance,r3,rondas,sd)
    exigir(len(datos)==len(PS)*EVALUACION*len(KS)*len(ESTR),'Numero de cascadas incorrecto')
    for p,r,s in itertools.product(PS,range(EVALUACION),ESTR):
        ant=None
        for k in KS:
            act=datos[p,r,k,s]
            if ant: exigir(act[0][:len(ant[0])]==ant[0] and act[1]>=ant[1] and act[2]>=ant[2],'Presupuestos no anidados')
            ant=act
    for r,k,s in itertools.product(range(EVALUACION),KS,ESTR[:-1]):
        ant=None
        for p in PS:
            act=datos[p,r,k,s]
            if ant: exigir(act[0]==ant[0] and act[1]>=ant[1] and act[2]>=ant[2],'Monotonia por p incumplida')
            ant=act
    resumen=[]
    for p,k,s in itertools.product(PS,KS,ESTR):
        d=[datos[p,r,k,s] for r in range(EVALUACION)]; a=[x[1] for x in d]; dif=[x[1]-datos[p,r,k,'grado'][1] for r,x in enumerate(d)]
        media=st.mean(a)*100/n; delta=st.mean(dif)*100/n
        err=1.96*st.stdev(dif)/math.sqrt(EVALUACION)*100/n
        resumen.append(dict(p_pct=p,k=k,estrategia=s,n=EVALUACION,media_pct=media,mediana_pct=st.median(a)*100/n,desv_pct=st.stdev(a)*100/n,ronda3_pct=st.mean(x[2] for x in d)*100/n,sin_retransmision_pct=100*sum(x==k for x in a)/EVALUACION,delta_grado_pp=delta,ic95_inf_pp=delta-err,ic95_sup_pp=delta+err))
    with (base/f'resumen_influencia_{nombre}{suf}.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(resumen[0]));w.writeheader();w.writerows({k:round(v,9) if isinstance(v,float) else v for k,v in x.items()} for x in resumen)
    print(f'OK {nombre}: {len(datos)} cascadas verificadas; resumen guardado')
    for x in resumen:
        if x['p_pct']==5 and x['k']==10: print(f"  {x['estrategia']}: {x['media_pct']:.2f}% (delta vs grado {x['delta_grado_pp']:+.2f} pp)")

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--referencia',action='store_true');a=p.parse_args()
    for nombre in ('facebook','email'): analizar(nombre,'' if a.referencia else '_local')
