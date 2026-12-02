"""AED v0.8 tanda 2: estructura, centralidad y rendimiento medido."""
import argparse, json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
from graficas_difusion import MET, REDES, PS
ROOT=Path(__file__).resolve().parents[1]
def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--referencia',action='store_true'); p.add_argument('--resultados',type=Path,default=ROOT/'results'); p.add_argument('--salida',type=Path,default=ROOT/'results/figuras/tanda2'); a=p.parse_args(); suf='' if a.referencia else '_local'; out=a.salida; out.mkdir(parents=True,exist_ok=True)
    def read(b):return pd.read_csv(a.resultados/f'{b}{suf}.csv')
    def js(b):return json.loads((a.resultados/f'{b}{suf}.json').read_text(encoding='utf-8'))
    def save(fig,name):
        for ext in ['png','svg']:fig.savefig(out/f'{name}.{ext}',bbox_inches='tight',facecolor='white')
        plt.close(fig)
    def figure(title,**kw):
        fig,axs=plt.subplots(1,2,figsize=(11,4.6),layout='constrained',**kw);fig.suptitle(title,fontsize=14,fontweight='bold');return fig,axs
    structs={r:js('estructura_'+r) for r in REDES}; ranks={r:read('ranking_'+r) for r in REDES}; summaries={r:js('resumen_centralidad_'+r) for r in REDES}
    # F06: CCDF, zero degrees explicitly reported (cannot plot zero on log axes).
    fig,axs=figure('F06 · Distribución acumulada complementaria del grado'); structure=[]
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        d=structs[r]; deg=np.array(d['grados_salida']); assert len(deg)==n
        for key,label,color in [('grados_salida','Salida','#0072B2')]+([('grados_entrada','Entrada','#D55E00')] if d['dirigido'] else []):
            v=np.array(d[key]);x=np.unique(v[v>0]); y=np.array([(v>=i).mean() for i in x]); ax.step(x,100*y,where='post',label=f'{label} (cero: {(v==0).sum()})',color=color)
        ax.set(xscale='log',yscale='log',xlabel='Grado d (d ≥ 1)',ylabel='Vértices con grado ≥ d (%)',title=name);ax.legend()
        v=np.sort(deg);top=int(np.ceil(.01*n)); total=v.sum(); gini=2*np.dot(np.arange(1,n+1),v)/(n*total)-(n+1)/n
        structure.append([r,n,d['aristas'],deg.mean(),np.median(deg),deg.max(),int((deg==0).sum()),top,100*v[-top:].sum()/total,gini,100*d['pares_alcanzables']/d['pares_posibles'],d['distancia_media']])
    save(fig,'F06_distribucion_grado')
    pd.DataFrame(structure,columns=['red','vertices','aristas','grado_medio','grado_mediano','grado_maximo','grado_cero','n_top1pct','cuota_grado_top1pct','gini_grado','pares_alcanzables_pct','distancia_media_finita']).to_csv(out/'tabla_estructura.csv',index=False,float_format='%.9f')
    # F07: all possible ordered pairs, not only reachable.
    fig,axs=figure('F07 · Distancias y pares inalcanzables',sharey=True); distances=[]
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        d=structs[r]; total=d['pares_posibles'];h=d['histograma_distancias']; counts=[h[i] if i<len(h) else 0 for i in range(1,9)]+[total-d['pares_alcanzables']]; assert sum(counts)==total
        y=100*np.array(counts)/total; ax.bar(range(9),y,color=['#0072B2']*8+['#D55E00']); ax.set_xticks(range(9),[str(i) for i in range(1,9)]+['Sin camino'],rotation=30);ax.set(title=name,xlabel='Distancia mínima',ylabel='Pares ordenados posibles (%)');ax.set_ylim(0,55)
        distances.extend((r,str(i),c,100*c/total) for i,c in zip(list(range(1,9))+['inalcanzable'],counts))
    save(fig,'F07_distancias_alcanzabilidad');pd.DataFrame(distances,columns=['red','distancia','pares','pct']).to_csv(out/'tabla_distancias.csv',index=False,float_format='%.9f')
    # F08: rangos normalizados, rangos medios para empates.
    fig,axs=figure('F08 · Popularidad frente a intermediación',sharex=True,sharey=True)
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        d=ranks[r];x=100*d.rango_grado_salida/n;y=100*d.rango_intermediacion/n; ax.scatter(x,y,s=8,alpha=.27,color='#0072B2',edgecolors='none',rasterized=False);ax.plot([0,100],[0,100],ls='--',color='#777777',lw=1);ax.set(xlabel='Rango de grado (%; 0 = mejor)',ylabel='Rango de intermediación (%)',title=f"{name} · ρ = {summaries[r]['correlaciones']['grado_salida__intermediacion']:.3f}"); ax.set_xlim(0,100);ax.set_ylim(0,100)
        if r=='facebook':
            row=d[d.id_original==58].iloc[0];xx=100*row.rango_grado_salida/n;yy=100*row.rango_intermediacion/n;ax.scatter(xx,yy,s=44,color='#D55E00',zorder=4);ax.annotate('Usuario 58',(xx,yy),xytext=(-55,27),textcoords='offset points',arrowprops={'arrowstyle':'->','color':'#555555'})
    save(fig,'F08_rangos_centralidad')
    # F09-F11: medians of repeated workload; controls must be invariant per group.
    benches=[]; benefit=[]
    for r in REDES:
        d=read('benchmark_'+r); assert (d.ms>0).all() and (d.operaciones>0).all(); assert not d.duplicated(['rep','p_pct','etapa']).any()
        g=d.groupby(['p_pct','etapa']); assert (g.control.nunique()==1).all(); assert g.size().nunique()==1 and g.ngroups==27
        # Confirmar el trabajo del benchmark contra los resultados ya reproducidos de v0.5.
        sel=read('seleccion_influencia_'+r); raw=read('influencia_'+r)
        pool=len(sel.query('estrategia=="pool"').orden.iloc[0].split(';'))
        assert (d.query('etapa=="pool"').control==pool).all()
        for pr in PS:
            total=int(sel.query('p_pct==@pr and estrategia=="voraz"').cobertura_train_total.iloc[0].split(';')[-1])
            expected=int(raw.query('p_pct==@pr and estrategia=="grado" and k==20').alcance.sum())
            assert (d.query('p_pct==@pr and etapa=="voraz_seleccion"').control==total).all()
            assert (d.query('p_pct==@pr and etapa=="bfs_cascada"').control==expected).all()
        d['ms_por_operacion']=d.ms/d.operaciones; d['red']=r; benches.append(d)
        wide=d.pivot(index='rep',columns=['p_pct','etapa'],values='ms_por_operacion'); summ=read('resumen_influencia_'+r)
        for pr in PS:
            vals={'grado':wide[(0,'grado_y_ranking')], 'diversificada':wide[(0,'diversificar')], 'voraz':wide[(pr,'precalcular_coberturas')]+wide[(pr,'voraz_seleccion')]}
            cold=vals['voraz']+wide[(0,'grado_y_ranking')]+wide[(0,'centralidades')]+wide[(0,'ranking_armonica_intermediacion')]+wide[(0,'diversificar')]+wide[(0,'pool')]+wide[(0,'preparar_arcos')]
            for k,series in vals.items():
                delta=float(summ.query('p_pct==@pr and k==20 and estrategia==@k').delta_grado_pp.iloc[0]);benefit.append([r,pr,k,series.median(),cold.median() if k=='voraz' else series.median(),delta])
    b=pd.concat(benches,ignore_index=True); stats=b.groupby(['red','p_pct','etapa']).ms_por_operacion.agg(n='size',mediana='median',q1=lambda x:x.quantile(.25),q3=lambda x:x.quantile(.75),minimo='min',maximo='max').reset_index();stats.to_csv(out/'tabla_rendimiento.csv',index=False,float_format='%.9f');benef=pd.DataFrame(benefit,columns=['red','p_pct','estrategia','ms_con_candidatos_preparados','ms_desde_grafo_cargado','delta_grado_pp']);benef.to_csv(out/'tabla_coste_beneficio.csv',index=False,float_format='%.9f')
    fig,axs=figure('F09 · Coste de preparar y seleccionar 20 semillas',sharex=True); labels=[('aleatoria',0,'Aleatoria'),('grado_y_ranking',0,'Grado + ranking'),('diversificar',0,'Diversificación'),('centralidades',0,'Centralidades conjuntas'),('ranking_armonica_intermediacion',0,'Ordenar armónica e interm.'),('pool',0,'Preparar candidatos'),('preparar_arcos',0,'Preparar arcos'),('precalcular_coberturas',10,'Coberturas (p=10%)'),('voraz_seleccion',10,'Selección voraz (p=10%)')]
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        a1=[stats.query('red==@r and p_pct==@pr and etapa==@e').iloc[0] for e,pr,l in labels];y=np.array([i.mediana for i in a1]);lo=np.array([i.q1 for i in a1]);hi=np.array([i.q3 for i in a1]);ax.errorbar(y,range(len(y)),xerr=[y-lo,hi-y],fmt='o',color='#0072B2',capsize=3);ax.set_yticks(range(len(y)),[l for e,pr,l in labels]);ax.invert_yaxis();ax.set(xscale='log',xlabel='Mediana (ms por operación; escala log)',title=name)
    save(fig,'F09_coste_etapas')
    fig,axs=figure('F10 · Coste de una realización: generar arcos y recorrerlos')
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        for e,label,c in [('activar_arcos','Sorteo + red activa','#0072B2'),('bfs_cascada','BFS (20 semillas por grado)','#D55E00')]:
            z=stats.query('red==@r and etapa==@e').sort_values('p_pct');y=z.mediana;ax.errorbar(z.p_pct,y,yerr=[y-z.q1,z.q3-y],label=label,color=c,marker='o',capsize=3)
        ax.set(xscale='log',yscale='log',xlabel='Probabilidad por arco (%)',ylabel='ms / realización (log)',title=name);ax.set_xticks(PS,labels=PS);ax.legend()
    save(fig,'F10_coste_cascada')
    fig,axs=figure('F11 · Coste frente a mejora de alcance (p = 10 %, k = 20)',sharex=True,sharey=True)
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        z=benef.query('red==@r and p_pct==10');
        for row in z.itertuples():
            label,c,m=MET[row.estrategia]; ax.scatter(row.ms_desde_grafo_cargado,row.delta_grado_pp,c=c,marker=m,s=65,label=label+' (desde grafo)');
            if row.estrategia=='voraz':
                ax.scatter(row.ms_con_candidatos_preparados,row.delta_grado_pp,facecolors='none',edgecolors=c,marker='o',s=70,label='Voraz (candidatos preparados)');ax.plot([row.ms_con_candidatos_preparados,row.ms_desde_grafo_cargado],[row.delta_grado_pp]*2,ls=':',color=c)
        ax.axhline(0,color='#777777',ls=':');ax.set(xscale='log',xlabel='Mediana del coste de selección (ms, log)',ylabel='Mejora frente al grado (pp)',title=name);ax.legend(fontsize=8,loc='best')
    save(fig,'F11_coste_beneficio');print(f'OK: 6 figuras (SVG y PNG), 4 tablas; {len(b)} mediciones por etapa/repeticion agregadas')
if __name__=='__main__':main()
