"""Tanda 4: análisis pareado de decaimiento, aceptación y horizonte de optimización."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
ROOT = Path(__file__).resolve().parents[1]
REDES = {'facebook': (4039,'Facebook'), 'email': (1005,'Email-Eu-core')}
PS = [5,10,20]
HS = [0,10,3]
QS = [10,50,90]
COLORES = {'temprana':'#009E73','tardia':'#D55E00','organica':'#757575', 'grado':'#0072B2','diversificada':'#E69F00','aleatoria':'#757575','voraz_r3':'#009E73','voraz_final':'#CC79A7'}
NOMBRES = {'grado':'Grado','diversificada':'Diversificada','aleatoria':'Aleatoria','voraz_r3':'Voraz ronda 3','voraz_final':'Voraz final'}

def intervalo(x):
    x=np.asarray(x,dtype=float); m=x.mean(); e=1.96*x.std(ddof=1)/np.sqrt(len(x));return m,m-e,m+e

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--referencia',action='store_true');p.add_argument('--salida',type=Path,default=ROOT/'results/figuras/tanda4');a=p.parse_args();out=a.salida;out.mkdir(parents=True,exist_ok=True);suf='' if a.referencia else '_local'
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False,'figure.dpi':120,'savefig.dpi':300,'svg.fonttype':'none'})
    def save(fig,name):
        for ext in ('svg','png'):fig.savefig(out/f'{name}.{ext}',bbox_inches='tight',facecolor='white')
        plt.close(fig)
    def table(df,name):df.to_csv(out/f'{name}.csv',index=False,float_format='%.9f',lineterminator='\n')
    temporales=[];contrastes=[];horizontes=[];ch=[]
    for red,(n,_) in REDES.items():
        d=pd.read_csv(ROOT/'results'/f'sensibilidad_{red}{suf}.csv');h=pd.read_csv(ROOT/'results'/f'horizonte_{red}{suf}.csv');sel=pd.read_csv(ROOT/'results'/f'seleccion_horizonte_{red}{suf}.csv')
        assert len(d)==12600 and len(h)==9000 and len(sel)==7
        assert not d.duplicated(['p_pct','rep','semivida','q_pct','politica']).any() and not h.duplicated(['p_pct','rep','k','estrategia']).any()
        assert (d.groupby(['p_pct','rep']).size()==21).all() and (h.groupby(['p_pct','rep']).size()==15).all()
        assert (d.groupby(['p_pct','rep']).origen.nunique()==1).all()
        assert (d.ronda3>=1).all() and (d.ronda3<=d.ronda5).all() and (d.ronda5<=d.ronda10).all() and (d.ronda10<=d.alcance).all() and (d.alcance<=n).all()
        assert (h.ronda3>=h.k).all() and (h.ronda3<=h.ronda5).all() and (h.ronda5<=h.alcance).all() and (h.alcance<=n).all()
        assert (d.intentos==np.where(d.politica=='organica',0,20)).all() and ((d.activaciones+d.redundantes)<=d.intentos).all()
        pool=set(map(int,sel.iloc[0].orden.split(';')));assert len(pool)==(101 if red=='facebook' else 78)
        for s in sel.iloc[1:].itertuples():
            v=list(map(int,s.orden.split(';')));assert len(v)==len(set(v))==20 and set(v)<=pool
        for (pr,sem,q),g in d[d.politica!='organica'].groupby(['p_pct','semivida','q_pct']):
            piv=g.pivot(index='rep',columns='politica',values='alcance');dif=piv.temprana-piv.tardia
            assert (dif>=0).all() and (sem!=0 or (dif==0).all())
            m,lo,hi=intervalo(dif*100/n);contrastes.append([red,pr,sem,q,m,lo,hi])
        for (pr,sem,q,pol),g in d.groupby(['p_pct','semivida','q_pct','politica']):
            temporales.append([red,pr,sem,q,pol,*[g[col].mean()*100/n for col in ['alcance','ronda3','ronda5','ronda10']]])
        for (pr,k),g in h.groupby(['p_pct','k']):
            for col in ['ronda3','alcance']:
                piv=g.pivot(index='rep',columns='estrategia',values=col);m,lo,hi=intervalo((piv.voraz_r3-piv.voraz_final)*100/n);ch.append([red,pr,k,col,m,lo,hi])
        for (pr,k,est),g in h.groupby(['p_pct','k','estrategia']):horizontes.append([red,pr,k,est,*[g[col].mean()*100/n for col in ['alcance','ronda3','ronda5']]])
    t=pd.DataFrame(temporales,columns=['red','p_pct','semivida','q_pct','politica','alcance_pct','ronda3_pct','ronda5_pct','ronda10_pct']);c=pd.DataFrame(contrastes,columns=['red','p_pct','semivida','q_pct','ventaja_pp','ic_inf','ic_sup']);h=pd.DataFrame(horizontes,columns=['red','p_pct','k','estrategia','alcance_pct','ronda3_pct','ronda5_pct']);hc=pd.DataFrame(ch,columns=['red','p_pct','k','metrica','diferencia_pp','ic_inf','ic_sup'])
    for df,name in [(t,'tabla_sensibilidad'),(c,'tabla_contraste_temporal'),(h,'tabla_horizonte'),(hc,'tabla_contraste_horizonte')]:table(df,name)
    # F18: final by half-life, p=10 and q=50, paired contrasts in table.
    fig,ax=plt.subplots(1,2,figsize=(10,4.2),sharey=True,layout='constrained');x=np.arange(3)
    for axis,(red,(_,title)) in zip(ax,REDES.items()):
        g=t.query('red==@red and p_pct==10 and q_pct==50')
        for j,pol in enumerate(['temprana','tardia']):axis.bar(x+(j-.5)*.34,g[g.politica==pol].set_index('semivida').loc[HS,'alcance_pct'],.34,label=pol.capitalize(),color=COLORES[pol])
        axis.set(title=title,xticks=x,xticklabels=['Constante','10 rondas','3 rondas'],xlabel='Semivida del interés',ylim=(0,100));axis.grid(axis='y',alpha=.2);axis.legend()
    ax[0].set_ylabel('Alcance final medio (%)');fig.suptitle('Efecto de la pérdida de interés (p inicial = 10 %, q = 50 %)');save(fig,'F18_decaimiento_temporal')
    fig,ax=plt.subplots(1,2,figsize=(10,4.2),sharey=True,layout='constrained')
    for axis,(red,(_,title)) in zip(ax,REDES.items()):
        g=t.query('red==@red and p_pct==10 and semivida==3');org=g[g.politica=='organica'].alcance_pct.iloc[0]
        for pol in ['temprana','tardia']:
            y=g[g.politica==pol].set_index('q_pct').loc[QS,'alcance_pct'];axis.plot([0,*QS],[org,*y],marker='o',label=pol.capitalize(),color=COLORES[pol])
        axis.axhline(org,color=COLORES['organica'],ls='--',label='Orgánica');axis.set(title=title,xlabel='Aceptación externa q (%)',xticks=[0,*QS],ylim=(0,100));axis.grid(alpha=.2);axis.legend()
    ax[0].set_ylabel('Alcance final medio (%)');fig.suptitle('Sensibilidad a la aceptación (p inicial = 10 %, semivida = 3)');save(fig,'F19_aceptacion_externa')
    fig,ax=plt.subplots(1,2,figsize=(10,4.4),sharey=True,layout='constrained')
    for axis,(red,(_,title)) in zip(ax,REDES.items()):
        g=h.query('red==@red and p_pct==10 and k==10').set_index('estrategia').loc[list(NOMBRES)];x=np.arange(len(g));axis.bar(x-.17,g.ronda3_pct,.34,label='Ronda 3',color='#0072B2');axis.bar(x+.17,g.alcance_pct,.34,label='Final',color='#009E73');axis.set(title=title,xticks=x,xticklabels=[NOMBRES[i] for i in g.index],ylim=(0,100));axis.tick_params(axis='x',labelrotation=25);axis.grid(axis='y',alpha=.2);axis.legend()
    ax[0].set_ylabel('Alcance medio (%)');fig.suptitle('Optimizar la rapidez o el alcance final (p = 10 %, k = 10)');save(fig,'F20_objetivo_horizonte')
    fig,ax=plt.subplots(2,3,figsize=(11,6),sharex=True,sharey=True,layout='constrained')
    for i,(red,(_,title)) in enumerate(REDES.items()):
        for j,q in enumerate(QS):
            g=c.query('red==@red and q_pct==@q').pivot(index='semivida',columns='p_pct',values='ventaja_pp').loc[HS,PS];axis=ax[i,j];im=axis.imshow(g,vmin=0,vmax=c.ventaja_pp.max(),cmap='Blues',aspect='auto');axis.set(title=f'{title} · q={q}%',xticks=range(3),xticklabels=PS,yticks=range(3),yticklabels=['Constante','10','3']);
            for yy in range(3):
                for xx in range(3):axis.text(xx,yy,f'{g.iloc[yy,xx]:.1f}',ha='center',va='center',color='white' if g.iloc[yy,xx]>.55*c.ventaja_pp.max() else 'black')
            if i==1:axis.set_xlabel('p inicial (%)')
            if j==0:axis.set_ylabel('Semivida (rondas)')
    fig.colorbar(im,ax=ax,label='Ventaja temprana en alcance final (pp)',shrink=.8);fig.suptitle('Sensibilidad conjunta: momento, decaimiento y aceptación');save(fig,'F21_mapa_sensibilidad')
    print('OK: 4 figuras (SVG y PNG), 4 tablas; 43200 cascadas verificadas')
if __name__=='__main__':main()
