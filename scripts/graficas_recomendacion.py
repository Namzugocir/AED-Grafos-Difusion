"""AED v0.8 tanda 3: precisión, exposición del catálogo y cuotas híbridas."""
import argparse, json, hashlib
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from graficas_difusion import REDES, PS
ROOT=Path(__file__).resolve().parents[1]
METHODS={'aleatoria':('Aleatoria','#757575','o'),'popularidad':('Popularidad','#0072B2','s'),'afinidad_binaria':('Afinidad binaria','#D55E00','^'),'afinidad_ponderada':('Afinidad ponderada','#009E73','D')}
KS=[5,10,20]
def gini(x):
    x=np.sort(np.asarray(x,dtype=float));return 2*np.dot(np.arange(1,len(x)+1),x)/(len(x)*x.sum())-(len(x)+1)/len(x)
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--referencia',action='store_true');p.add_argument('--resultados',type=Path,default=ROOT/'results');p.add_argument('--procesados',type=Path,default=ROOT/'data/processed');p.add_argument('--salida',type=Path,default=ROOT/'results/figuras/tanda3');a=p.parse_args();suf='' if a.referencia else '_local';out=a.salida;out.mkdir(parents=True,exist_ok=True)
    def read(b):return pd.read_csv(a.resultados/f'{b}{suf}.csv')
    def save(fig,name):
        for ext in ('svg','png'):fig.savefig(out/f'{name}.{ext}',bbox_inches='tight',facecolor='white')
        plt.close(fig)
    def table(df,name):df.to_csv(out/f'{name}.csv',index=False,float_format='%.9f',lineterminator='\n')
    meta=json.loads((a.resultados/f'kuairec_preprocesado{suf}.json').read_text(encoding='utf-8'));n=meta['videos'];u=meta['usuarios'];d=read('recomendacion');s=read('resumen_recomendacion');users=read('metricas_recomendacion_usuario')
    for name in ['kuairec_train.txt','kuairec_test.txt']:
        path=a.procesados/name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256'][name],f'Hash diferente: {name}'
    train=pd.read_csv(a.procesados/'kuairec_train.txt',sep=' ',skiprows=1,names=['usuario','video','peso']);test=pd.read_csv(a.procesados/'kuairec_test.txt',sep=' ',skiprows=1,names=['usuario','video','relevante_test']); assert len(train)==meta['train_aristas_positivas'] and len(test)==meta['test_pares']
    deg=np.bincount(train.video,minlength=n);assert len(deg)==n
    assert len(d)==u*len(METHODS)*20 and not d.duplicated(['usuario','metodo','video']).any();assert d.groupby(['usuario','metodo']).puesto.apply(lambda x:sorted(x)==list(range(1,21))).all();assert set(d.metodo)==set(METHODS)
    assert np.array_equal(d.popularidad_train.to_numpy(),deg[d.video.to_numpy()]);check=d.merge(test,on=['usuario','video'],how='left',validate='many_to_one');assert (check.relevante==check.relevante_test).all()
    # Deciles by rank, all catalog including zero-degree and unrecommended videos; tie by ascending internal ID.
    order=np.lexsort((np.arange(n),deg));dec=np.empty(n,dtype=int)
    for i,ids in enumerate(np.array_split(order,10),1):dec[ids]=i
    d['decil']=dec[d.video];test['decil']=dec[test.video];op=test.groupby('decil').relevante_test.agg(['size','sum']);
    exposures=[];strata=[];changes=[];lorenz={}
    for k in KS:
        z=d[d.puesto<=k]; ag=z.groupby(['usuario','metodo']).relevante.mean().unstack();assert ag.shape==(u,4)
        old=users[users.k==k].pivot(index='usuario',columns='metodo',values='precision').reindex(index=ag.index,columns=ag.columns);assert np.allclose(old,ag,rtol=0,atol=1e-8)
        for m in METHODS:
            x=z[z.metodo==m];counts=np.bincount(x.video,minlength=n);shares=counts/counts.sum();top=np.sort(counts)[-int(np.ceil(n*.01)):].sum()/counts.sum();entry=s.query('k==@k and metodo==@m').iloc[0];assert abs(entry.precision-x.relevante.mean())<1e-8 and entry.videos_distintos==(counts>0).sum()
            exposures.append(dict(k=k,metodo=m,precision=x.relevante.mean(),recall=entry.recall,ndcg=entry.ndcg,cobertura=(counts>0).mean(),videos_distintos=(counts>0).sum(),gini_exposicion=gini(counts),cuota_top1_exposicion=top,cuota_decil10_train=shares[dec==10].sum(),cuota_deciles1a9_train=shares[dec<10].sum(),videos_deciles1a9_recomendados=(counts[dec<10]>0).sum(),videos_deciles1a9_con_acierto=x.query('decil<10 and relevante==1').video.nunique(),hhi=np.dot(shares,shares),catalogo_efectivo=1/np.dot(shares,shares)))
            if k==10:lorenz[m]=np.r_[0,np.cumsum(np.sort(counts))/counts.sum()]
            for i in range(1,11):
                b=x[x.decil==i]; opp=op.loc[i];vs=deg[dec==i];strata.append(dict(k=k,metodo=m,decil=i,videos=len(vs),grado_min=vs.min(),grado_max=vs.max(),pares_test=int(opp['size']),positivos_test=int(opp['sum']),cuota_oportunidades=opp['size']/len(test),relevancia_test=opp['sum']/opp['size'],recomendaciones=len(b),cuota_recomendaciones=len(b)/len(x),aciertos=int(b.relevante.sum()),precision=b.relevante.mean(),videos_recomendados=b.video.nunique()))
            diff=(ag[m]-ag.popularidad).round(10);changes.append(dict(k=k,metodo=m,usuarios=u,mejora=(diff>0).sum(),igual=(diff==0).sum(),empeora=(diff<0).sum(),delta_precision_pp=100*diff.mean()))
    ex=pd.DataFrame(exposures);st=pd.DataFrame(strata);ch=pd.DataFrame(changes);table(ex,'tabla_concentracion_recomendacion');table(st,'tabla_deciles_popularidad');table(ch,'tabla_precision_pareada');
    fig,ax=plt.subplots(figsize=(8,5.3),layout='constrained');fig.suptitle('F12 · Precisión y cobertura del catálogo',fontweight='bold')
    for m,(label,c,marker) in METHODS.items():
        z=ex[ex.metodo==m];ax.plot(100*z.cobertura,100*z.precision,label=label,color=c,marker=marker); 
        for _,r in z.iterrows():ax.annotate(f'k={int(r.k)}',(100*r.cobertura,100*r.precision),xytext=((-4 if m=='aleatoria' else 5), (8 if r.k==5 else -12 if r.k==10 else -24) if m=='aleatoria' else (-10 if r.k==20 or (m=='afinidad_binaria' and r.k==5) else 6)),textcoords='offset points',fontsize=8,ha='right' if m=='aleatoria' else 'left')
    ax.set(xlabel='Cobertura del catálogo (%)',ylabel='Precisión (%)',xlim=(0,105),ylim=(20,100));ax.legend(loc='center right');save(fig,'F12_precision_cobertura')
    fig,ax=plt.subplots(figsize=(7.4,5.3),layout='constrained');fig.suptitle('F13 · Concentración de recomendaciones (k=10)',fontweight='bold');xx=np.linspace(0,100,n+1);ax.plot(xx,xx,ls='--',color='#999999',label='Igualdad perfecta')
    for m,(label,c,_) in METHODS.items():ax.plot(xx,100*lorenz[m],color=c,label=f'{label} (G={ex.query("k==10 and metodo==@m").gini_exposicion.iloc[0]:.3f})',lw=2)
    ax.set(xlabel='Vídeos acumulados, ordenados por exposición (%)',ylabel='Recomendaciones acumuladas (%)',xlim=(0,100),ylim=(0,100));ax.legend(loc='upper left');save(fig,'F13_lorenz_exposicion')
    fig,axs=plt.subplots(1,2,figsize=(11,4.6),layout='constrained');fig.suptitle('F14 · Exposición por popularidad previa (k=10)',fontweight='bold');base=st.query('k==10 and metodo=="aleatoria"');axs[0].plot(base.decil,100*base.cuota_oportunidades,label='Pares de prueba',color='#888888',ls='--');
    for m,(label,c,mark) in METHODS.items():
        z=st.query('k==10 and metodo==@m');axs[0].plot(z.decil,100*z.cuota_recomendaciones,label=label,color=c,marker=mark,ms=4)
    axs[1].plot(base.decil,100*base.relevancia_test,color='#333333',marker='o',label='Relevancia observada en prueba');axs[0].set(ylabel='Cuota de posiciones (%)',title='Distribución de recomendaciones');axs[1].set(ylabel='Pares positivos de prueba (%)',title='Relevancia base por decil',ylim=(0,100));
    for ax in axs:ax.set(xlabel='Decil de grado de entrenamiento (1 = menor)',xticks=range(1,11));ax.legend(fontsize=8)
    save(fig,'F14_deciles_popularidad')
    fig,ax=plt.subplots(figsize=(8,4.6),layout='constrained');fig.suptitle('F15 · Precisión individual frente a popularidad (k=10)',fontweight='bold');z=ch.query('k==10 and metodo!="popularidad"').set_index('metodo').loc[[m for m in METHODS if m!='popularidad']];left=np.zeros(len(z))
    for field,label,c in [('empeora','Menor precisión','#D55E00'),('igual','Igual','#999999'),('mejora','Mayor precisión','#009E73')]:
        values=100*z[field].to_numpy()/u;ax.barh([METHODS[m][0] for m in z.index],values,left=left,label=label,color=c);left+=values
    ax.set(xlabel='Usuarios (%)',xlim=(0,100));ax.legend(loc='lower center',bbox_to_anchor=(.5,-.32),ncol=3);save(fig,'F15_precision_por_usuario')
    # Recalculate paired quota contrasts from individual cascades; check prior summaries.
    quota=[];ext=[]
    for r,(name,nn) in REDES.items():
        h=read('hibrida_'+r);assert len(h)==16000 and not h.duplicated(['p_pct','rep','origen','politica']).any();assert (h.intentos==h.externos+h.redundantes+h.rechazos).all();prior=read('cuotas_hibrida_'+r)
        for pr in PS:
            zz=h.query('p_pct==@pr and politica in ["cuota_igual","cuota_adaptativa"]');v=zz.pivot(index='rep',columns=['politica','origen'],values='final');assert v.shape==(200,4);b=v['cuota_igual'];c=v['cuota_adaptativa'];gap=100*((c.lider-c.aleatorio)-(b.lider-b.aleatorio))/nn;total=100*((c.lider+c.aleatorio)-(b.lider+b.aleatorio))/nn;row=prior.query('p_pct==@pr and politica=="cuota_adaptativa"').iloc[0];assert abs(row.delta_brecha_pp-gap.mean())<1e-7 and abs(row.delta_suma_pp-total.mean())<1e-7
            for key,vals in [('brecha',gap),('suma',total)]:
                mean=vals.mean();ci=1.96*vals.std(ddof=1)/np.sqrt(len(vals));quota.append(dict(red=r,p_pct=pr,metrica=key,delta_pp=mean,ic95_inf=mean-ci,ic95_sup=mean+ci))
        for (pr,o,pol),z in h[h.politica.isin(['temprana','tardia','repartida','adaptativa_tiempo','diversa_temprana'])].groupby(['p_pct','origen','politica']):
            assert len(z)==200 and (z.intentos==20).all();ext.append(dict(red=r,p_pct=pr,origen=o,politica=pol,intentos=z.intentos.sum(),activacion_pct=100*z.externos.sum()/z.intentos.sum(),redundancia_pct=100*z.redundantes.sum()/z.intentos.sum(),rechazo_pct=100*z.rechazos.sum()/z.intentos.sum()))
    q=pd.DataFrame(quota);e=pd.DataFrame(ext);table(q,'tabla_efecto_cuotas');table(e,'tabla_eficiencia_exposiciones');
    fig,axs=plt.subplots(1,2,figsize=(10.7,4.8),layout='constrained');fig.suptitle('F16 · Efecto del reparto adaptativo frente al igualitario',fontweight='bold');
    for ax,(key,title) in zip(axs,[('brecha','Cambio de brecha líder − aleatorio'),('suma','Cambio de suma de alcances')]):
        for r,(name,_) in REDES.items():
            z=q.query('red==@r and metrica==@key');ax.errorbar(z.p_pct,z.delta_pp,yerr=[z.delta_pp-z.ic95_inf,z.ic95_sup-z.delta_pp],label=name,marker='o',capsize=3)
        ax.axhline(0,color='#777777',ls='--');ax.set(xscale='log',title=title,xlabel='Probabilidad por arco (%)',ylabel='Diferencia (pp)');ax.set_xticks(PS,[str(x) for x in PS]);ax.legend()
    save(fig,'F16_efecto_cuotas')
    fig,axs=plt.subplots(1,2,figsize=(11,4.8),layout='constrained',sharey=True);fig.suptitle('F17 · Destino de exposiciones externas (p=10%)',fontweight='bold');pols=['temprana','repartida','tardia'];labels=['Temprana','Repartida','Tardía']
    for ax,(r,(name,_)) in zip(axs,REDES.items()):
        z=e.query('red==@r and p_pct==10 and politica in @pols').set_index(['origen','politica']).loc[[(o,p) for o in ['aleatorio','lider'] for p in pols]];bottom=np.zeros(len(z));xx=np.arange(len(z))
        for key,label,c in [('activacion_pct','Activación externa','#009E73'),('rechazo_pct','Rechazo susceptible','#999999'),('redundancia_pct','Ya informado','#D55E00')]:
            ax.bar(xx,z[key],bottom=bottom,label=label,color=c);bottom+=z[key].to_numpy()
        ax.set_xticks(xx,labels*2,rotation=35,ha='right');ax.set(title=name,ylabel='Exposiciones (%)',ylim=(0,110));ax.axvline(2.5,color='#aaaaaa',ls=':');ax.text(1,103,'Origen aleatorio',ha='center',fontsize=9);ax.text(4,103,'Origen líder',ha='center',fontsize=9)
    axs[1].legend(loc='upper center',bbox_to_anchor=(.5,-.27),ncol=3,fontsize=8);save(fig,'F17_eficiencia_exposicion');print('OK: 6 figuras (SVG y PNG), 5 tablas; 112880 recomendaciones y 32000 cascadas verificadas')
if __name__=='__main__':main()
