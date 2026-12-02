"""AED v0.8, tanda 1. Figuras y tablas reproducibles de resultados v0.4-v0.7."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, ScalarFormatter

ROOT=Path(__file__).resolve().parents[1]
REDES={'facebook':('Facebook',4039),'email':('Email-Eu-core',1005)}
MET={'aleatoria':('Aleatoria','#757575','o'), 'grado':('Grado','#0072B2','s'), 'armonica':('Cercanía armónica','#56B4E9','^'), 'intermediacion':('Intermediación','#CC79A7','D'), 'diversificada':('Diversificada','#009E73','P'), 'voraz':('Voraz','#D55E00','X')}
POL={'organica':('Orgánica','#757575','o'),'temprana':('Temprana','#0072B2','s'),'tardia':('Tardía','#D55E00','^'),'repartida':('Repartida','#009E73','D')}
PS=[1,5,10,20,50]; KS=[1,5,10,20]
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.22,'axes.axisbelow':True,'figure.dpi':130,'savefig.dpi':300,'svg.fonttype':'none','axes.titleweight':'bold','legend.frameon':False})

def main():
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--referencia',action='store_true'); p.add_argument('--resultados',type=Path,default=ROOT/'results'); p.add_argument('--salida',type=Path,default=ROOT/'results'/'figuras'/'tanda1'); a=p.parse_args()
    suffix='' if a.referencia else '_local'; out=a.salida; out.mkdir(parents=True,exist_ok=True)
    def read(base): return pd.read_csv(a.resultados/f'{base}{suffix}.csv')
    def save(fig,name):
        for ext in ('svg','png'): fig.savefig(out/f'{name}.{ext}',bbox_inches='tight',facecolor='white')
        plt.close(fig)
    def line(ax,x,y,key,mapping=MET,**kwargs):
        label,c,m=mapping[key]; ax.plot(x,y,label=label,color=c,marker=m,markersize=4,linewidth=1.8,**kwargs)
    def legend(fig,ax,n=3):
        h,l=ax.get_legend_handles_labels(); fig.legend(h,l,loc='lower center',ncol=n,bbox_to_anchor=(.5,.005))
    def prob(ax): ax.set_xscale('log'); ax.set_xticks(PS,labels=[str(i) for i in PS]); ax.set_xlabel('Probabilidad por arco (%)')
    def pct(ax): ax.yaxis.set_major_formatter(PercentFormatter(100)); ax.set_ylim(bottom=0)
    raw={r:read('influencia_'+r) for r in REDES}; summ={r:read('resumen_influencia_'+r) for r in REDES}; hybrids={r:read('resumen_hibrida_'+r) for r in REDES}; curves={r:read('curvas_hibrida_'+r) for r in REDES}
    # Paired bootstrap of the ratio of means; resample whole replicate rows, not individual strategies.
    rng=np.random.default_rng(802026); rows=[]; marginal=[]
    for r,(name,n) in REDES.items():
        for (pr,k),g in raw[r].groupby(['p_pct','k']):
            v=g.pivot(index='rep',columns='estrategia',values='alcance').sort_index(); assert v.shape==(200,6) and v.notna().all().all()
            idx=rng.integers(0,len(v),size=(4000,len(v))); base=v['aleatoria'].to_numpy(); bm=base[idx].mean(axis=1)
            for m in MET:
                x=v[m].to_numpy(); ratios=x[idx].mean(axis=1)/bm; lo,hi=np.quantile(ratios,[.025,.975]); rows.append([r,pr,k,m,len(v),x.mean(),base.mean(),100*x.mean()/n,100*base.mean()/n,x.mean()/base.mean(),lo,hi,100*(x.mean()-base.mean())/n])
        for (pr,m),g in raw[r].groupby(['p_pct','estrategia']):
            v=g.pivot(index='rep',columns='k',values='alcance').sort_index(); assert (v.diff(axis=1).iloc[:,1:]>=0).all().all()
            for k0,k1 in zip(KS,KS[1:]):
                diff=(v[k1]-v[k0])/(k1-k0); marginal.append([r,pr,m,k0,k1,diff.mean(),100*diff.mean()/n])
    ratios=pd.DataFrame(rows,columns=['red','p_pct','k','estrategia','n','alcance_medio','azar_medio','alcance_pct','azar_pct','factor','ic95_inf','ic95_sup','delta_azar_pp'])
    ratios.to_csv(out/'tabla_eficiencia_relativa.csv',index=False,float_format='%.9f')
    marg=pd.DataFrame(marginal,columns=['red','p_pct','estrategia','k_desde','k_hasta','usuarios_adicionales_por_semilla','pp_por_semilla']); marg.to_csv(out/'tabla_rendimiento_marginal.csv',index=False,float_format='%.9f')
    # F01: all seed budgets, relative gain against random. Consistent log y scale across networks.
    fig,axs=plt.subplots(2,4,figsize=(14,7),sharey=True); fig.subplots_adjust(bottom=.15,top=.88,wspace=.18,hspace=.38)
    for i,(r,(name,n)) in enumerate(REDES.items()):
        for j,k in enumerate(KS):
            ax=axs[i,j]; d=ratios.query('red==@r and k==@k');
            for m in MET:
                g=d[d.estrategia==m].sort_values('p_pct'); line(ax,g.p_pct,g.factor,m)
            ax.set_title(f'{name} · k={k}',fontsize=10); prob(ax); ax.set_yscale('log'); ax.set_yticks([.8,1,2,4,8,12],labels=['0,8','1','2','4','8','12']); ax.set_ylim(.75,13); ax.axhline(1,color='#757575',ls=':',lw=1)
            if j==0: ax.set_ylabel('Factor frente al azar (×)')
    fig.suptitle('F01 · Ventaja relativa de seleccionar semillas estratégicamente',fontsize=15,fontweight='bold'); legend(fig,axs[0,0],6); save(fig,'F01_eficiencia_relativa')
    # F02: absolute low-p; factor is presented separately.
    fig,axs=plt.subplots(2,2,figsize=(11,7),sharex=True); fig.subplots_adjust(bottom=.17,top=.89,hspace=.37,wspace=.25)
    for i,(r,(name,n)) in enumerate(REDES.items()):
        for j,pr in enumerate([1,5]):
            ax=axs[i,j]; d=summ[r].query('p_pct==@pr');
            for m in MET:
                g=d[d.estrategia==m].sort_values('k'); line(ax,g.k,g.media_pct,m)
            ax.set_title(f'{name} · p={pr}%'); ax.set_xticks(KS); ax.set_xlabel('Semillas iniciales'); ax.set_ylabel('Alcance medio'); pct(ax)
    fig.suptitle('F02 · Alcance absoluto con baja probabilidad de transmisión',fontsize=15,fontweight='bold'); legend(fig,axs[0,0],6); save(fig,'F02_alcance_baja_transmision')
    # F03: marginal gain normalized per extra seed, p=10%; note unequal budget intervals.
    fig,axs=plt.subplots(1,2,figsize=(11,4.7)); fig.subplots_adjust(bottom=.24,top=.83,wspace=.28)
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        d=marg.query('red==@r and p_pct==10');
        for m in MET:
            g=d[d.estrategia==m].sort_values('k_desde'); line(ax,range(3),g.usuarios_adicionales_por_semilla,m)
        ax.set_xticks(range(3),['1 → 5','5 → 10','10 → 20']); ax.set_xlabel('Aumento de presupuesto'); ax.set_ylabel('Usuarios adicionales / semilla'); ax.set_title(name); ax.set_ylim(bottom=0)
    fig.suptitle('F03 · Rendimiento marginal de las semillas (p = 10 %)',fontsize=14,fontweight='bold'); legend(fig,axs[0],3); save(fig,'F03_rendimiento_marginal')
    # F04: complete hybrid curves including the saturation region. Extend at final value if stopped earlier.
    fig,axs=plt.subplots(1,2,figsize=(11,4.7),sharey=True); fig.subplots_adjust(bottom=.20,top=.83,wspace=.18)
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        d=curves[r].query('p_pct==10 and origen=="aleatorio"');
        for m in POL:
            g=d[d.politica==m].set_index('ronda').alcance_pct.sort_index(); g=g.reindex(range(21)).ffill(); assert g.notna().all(); line(ax,g.index,g,m,POL,markevery=2)
        ax.axvline(5,color='#555555',ls=':',lw=1); ax.set_title(name); ax.set_xlabel('Rondas de propagación'); ax.set_xticks([0,5,10,15,20]); ax.set_ylim(0,100); pct(ax)
    axs[0].set_ylabel('Alcance acumulado'); fig.suptitle('F04 · El momento de recomendar modifica la velocidad (p = 10 %)',fontsize=14,fontweight='bold'); legend(fig,axs[0],4); save(fig,'F04_velocidad_hibrida')
    # F05: paired finite-horizon differences; direct computation from per-cascade curves.
    horizons=[3,5,10,20]; hs=[]
    for r,(name,n) in REDES.items():
        d=read('hibrida_'+r).query('origen=="aleatorio" and politica in ["temprana","tardia"]');
        for pr,g in d.groupby('p_pct'):
            for h in horizons+['final']:
                def at(s):
                    c=[int(x) for x in s.split(';')]; return c[-1] if h=='final' else c[min(h,len(c)-1)]
                q=g.assign(alc=g.curva.map(at)).pivot(index='rep',columns='politica',values='alc'); assert q.shape==(200,2); delta=100*(q.temprana-q.tardia)/n; assert (delta>=0).all(); mean=delta.mean(); e=1.96*delta.std(ddof=1)/np.sqrt(len(delta)); hs.append([r,pr,str(h),mean,mean-e,mean+e])
    hh=pd.DataFrame(hs,columns=['red','p_pct','horizonte','delta_pp','ic95_inf_pp','ic95_sup_pp']); hh.to_csv(out/'tabla_horizonte_temporal.csv',index=False,float_format='%.9f'); assert (hh.query('horizonte=="final"').delta_pp==0).all()
    fig,axs=plt.subplots(1,2,figsize=(11,4.7),sharey=True); fig.subplots_adjust(bottom=.21,top=.84,wspace=.18)
    colors=['#757575','#0072B2','#009E73','#D55E00','#CC79A7']; markers=['o','s','^','D','P']; order=['3','5','10','20','final']
    for ax,(r,(name,n)) in zip(axs,REDES.items()):
        for pr,c,m in zip(PS,colors,markers):
            g=hh.query('red==@r and p_pct==@pr').set_index('horizonte').loc[order]; y=g.delta_pp; ax.errorbar(range(5),y,yerr=[y-g.ic95_inf_pp,g.ic95_sup_pp-y],color=c,marker=m,capsize=2,label=f'p={pr}%',lw=1.6)
        ax.set_xticks(range(5),order); ax.set_title(name); ax.set_xlabel('Horizonte de evaluación (rondas)'); ax.axhline(0,color='#777777',ls=':')
    axs[0].set_ylabel('Ventaja temprana frente a tardía (pp)'); fig.suptitle('F05 · Ventaja con horizonte limitado y desaparición al final',fontsize=14,fontweight='bold'); legend(fig,axs[0],5); save(fig,'F05_horizonte_temporal')
    print(f'OK: 5 figuras (SVG y PNG), 3 tablas, {len(ratios)} comparaciones de eficiencia, {len(marg)} rendimientos marginales, {len(hh)} horizontes')
if __name__=='__main__': main()
