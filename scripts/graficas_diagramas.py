"""Diagramas didácticos del proyecto AED. Ejemplos sintéticos, no datos experimentales."""
from pathlib import Path
import argparse
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Circle, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
BLUE='#0072B2'; GREEN='#009E73'; GOLD='#E69F00'; GRAY='#757575'; DARK='#223547'; LIGHT='#EDF3F7'

def panel(w=10,h=4.2):
    fig,ax=plt.subplots(figsize=(w,h)); ax.set(xlim=(0,w),ylim=(0,h),aspect='equal'); ax.axis('off'); return fig,ax

def box(ax,x,y,w,h,txt,fill=LIGHT,edge=BLUE,fs=11):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.03,rounding_size=0.10',facecolor=fill,edgecolor=edge,linewidth=1.3))
    ax.text(x+w/2,y+h/2,txt,ha='center',va='center',fontsize=fs,color=DARK)

def arrow(ax,a,b,c=GRAY,style='-',shrink=0):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=12,color=c,linewidth=1.6,linestyle=style,shrinkA=shrink,shrinkB=shrink))

def node(ax,p,s,col=BLUE,r=.21):
    ax.add_patch(Circle(p,r,facecolor=col,edgecolor='white',linewidth=1.2,zorder=3));ax.text(*p,s,ha='center',va='center',fontsize=10,color='white',weight='bold',zorder=4)

def title(ax,w,h,s): ax.text(.12,h-.15,s,fontsize=15,weight='bold',color=DARK,va='top')
def note(ax,x,y,s,fs=10): ax.text(x,y,s,color=DARK,fontsize=fs,ha='center',va='center')

def pipeline():
    f,a=panel(10,4.0);title(a,10,4,'Flujo de trabajo: datos, algoritmos y resultados')
    box(a,.25,2.4,2.2,.8,'Facebook / Email\nRelaciones sociales');box(a,.25,.95,2.2,.8,'KuaiRec\nUsuario–vídeo')
    box(a,3.0,2.4,2.1,.8,'Python\nPreprocesamiento');box(a,3,.95,2.1,.8,'Python\nDivisión de datos')
    box(a,5.65,2.4,2.0,.8,'C++17\nBFS, centralidad\nDifusión e influencia',fs=10);box(a,5.65,.95,2,.8,'C++17\nGrafo bipartito\nAfinidad')
    box(a,8.2,1.66,1.55,.8,'Python\nAnálisis y figuras',fill='#E7F5EF',edge=GREEN,fs=10)
    for y in (2.8,1.35):
        arrow(a,(2.45,y),(3,y));arrow(a,(5.1,y),(5.65,y));arrow(a,(7.65,y),(8.2,2.06))
    note(a,5,.34,'Dos bloques independientes: no se enlazan identidades de distintos datasets.',10);return f

def bfs():
    f,a=panel(10,4.35);title(a,10,4.35,'Listas de adyacencia y recorrido BFS')
    pos={0:(.8,2.4),1:(2,3.15),2:(2,1.65),3:(3.3,2.4),4:(4.3,1.1),5:(4.3,3.25)}
    ed=[(0,1),(0,2),(1,3),(2,3),(3,4)]
    for u,v in ed:arrow(a,pos[u],pos[v],shrink=17)
    dist=[0,1,1,2,3,-1];cols=[GOLD,BLUE,BLUE,GREEN,'#6850A4',GRAY]
    for u,p in pos.items():node(a,p,str(u),cols[u])
    note(a,2.55,.45,'Origen 0; el vértice 5 es inalcanzable.');a.plot([4.95,4.95],[.5,3.6],color='#C9D2D9')
    note(a,7.45,3.62,'ady[u]   →   vecinos salientes',11)
    for i,adj in enumerate([[1,2],[3],[3],[4],[],[]]):
        y=3.12-i*.40;box(a,5.45,y,.5,.30,str(i),fs=10);arrow(a,(5.95,y+.15),(6.35,y+.15))
        for j,v in enumerate(adj):box(a,6.35+j*.62,y,.49,.30,str(v),fs=10)
        if not adj:note(a,6.61,y+.15,'∅')
    note(a,7.6,.47,'Distancias BFS: [0, 1, 1, 2, 3, −1]',11);return f

def cascade():
    f,a=panel(10,4.3);title(a,10,4.3,'Cascada independiente y exposiciones externas')
    p={0:(.9,1.9),1:(2.6,2.75),2:(2.6,1.05),3:(4.3,2.75),4:(4.3,1.05),5:(6,1.9)}
    for u,v in [(0,1),(1,3),(4,5)]:arrow(a,p[u],p[v],BLUE,shrink=18)
    for u,v in [(0,2),(1,4),(3,5)]:arrow(a,p[u],p[v],GRAY,'--',18)
    for u,xy in p.items():node(a,xy,str(u),GOLD if u==0 else GREEN if u==4 else BLUE if u in [1,3,5] else GRAY)
    box(a,3.55,3.35,1.5,.42,'Recomendador',fill='#E7F5EF',edge=GREEN,fs=10)
    arrow(a,(5.05,3.56),(6.6,3.56),GREEN,'--');arrow(a,(6.6,3.56),(6.6,.65),GREEN,'--');arrow(a,(6.6,.65),(4.3,.65),GREEN,'--');arrow(a,(4.3,.65),(4.3,.83),GREEN,'--')
    a.plot([6.9,6.9],[.6,3.2],color='#C9D2D9')
    for i,(txt,c,sty) in enumerate([('Transmisión activa (p)',BLUE,'-'),('Arco no activo',GRAY,'--'),('Exposición externa (q)',GREEN,'--')]):
        y=2.95-i*.52;arrow(a,(7.15,y),(7.7,y),c,sty);a.text(7.85,y,txt,va='center',fontsize=9,color=DARK)
    a.text(7.15,1.15,'Orden en cada ronda:\n1. Propagación orgánica\n2. Exposiciones externas\n3. Nuevo frente',va='center',fontsize=10,color=DARK,linespacing=1.5)
    note(a,5,.22,'Ejemplo sintético: el vértice 4 se activa por recomendación y puede alcanzar al 5.');return f

def greedy():
    f,a=panel(10,3.7);title(a,10,3.7,'Maximización voraz de la cobertura marginal')
    note(a,4.95,3.03,'Ejemplo de conjuntos alcanzables en una realización fija',10)
    for i,(label,items) in enumerate([('Semilla A (elegida)',{0,1,2,3}),('Candidato B',{1,2,3,4}),('Candidato C',{4,5,6})]):
        y=2.4-i*.64;a.text(.25,y,label,va='center',fontsize=11,color=DARK)
        for j in range(7):
            c=BLUE if i==0 and j in items else GREEN if i>0 and j in items and j>=4 else '#B6C5CF' if j in items else '#F0F2F4'
            a.add_patch(FancyBboxPatch((3.45+j*.54,y-.19),.44,.38,boxstyle='round,pad=0.015',facecolor=c,edgecolor='white'));a.text(3.67+j*.54,y,str(j),ha="center",va="center",fontsize=10,color="white" if c in [BLUE,GREEN] else DARK)
        a.text(7.45,y,['Cobertura: 4','Ganancia: +1','Ganancia: +3'][i],va='center',fontsize=11,color=DARK,weight='bold' if i==2 else 'normal')
    note(a,5,.38,'Se elige C: aporta más vértices aún no cubiertos. En el proyecto se suman ganancias sobre 64 escenarios.');return f

def bipartite():
    f,a=panel(10,4.0);title(a,10,4,'Recomendación por caminos de longitud tres')
    u=[(1,2.85),(1,1.8),(1,.75)];v=[(4.0,2.85),(4.0,1.8),(4.0,.75)]
    for i,j in [(0,0),(0,1),(1,0),(1,2),(2,1),(2,2)]:
        c=GREEN if (i,j) in [(0,0),(1,0),(1,2)] else GRAY;a.plot([u[i][0],v[j][0]],[u[i][1],v[j][1]],color=c,lw=2.6 if c==GREEN else 1.3,zorder=1)
    for i,p in enumerate(u):node(a,p,f'U{i+1}',GOLD if i==0 else BLUE,.24)
    for i,p in enumerate(v):box(a,p[0]-.25,p[1]-.20,.5,.40,f'V{i+1}',fill='#E7F5EF',edge=GREEN,fs=10)
    a.plot([5,5],[.45,3.4],color='#C9D2D9');a.text(5.35,2.95,'U1 → V1 → U2 → V3',fontsize=13,weight='bold',color=GREEN)
    a.text(5.35,2.45,'1. Preferencias comunes (V1).\n2. Similitud entre U1 y U2.\n3. V3 se convierte en candidato.\n4. Ranking por puntuación de afinidad.',va='top',fontsize=11,color=DARK,linespacing=1.6)
    note(a,7.35,.55,'El conjunto de evaluación no se usa\npara calcular las puntuaciones.',10);return f

FIGS=[('D01_flujo_proyecto',pipeline),('D02_adyacencia_bfs',bfs),('D03_cascada_hibrida',cascade),('D04_cobertura_marginal',greedy),('D05_grafo_bipartito',bipartite)]
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--salida',type=Path,default=ROOT/'results/figuras/tanda5');a=p.parse_args();a.salida.mkdir(parents=True,exist_ok=True)
    plt.rcParams.update({'font.family':'DejaVu Sans','svg.fonttype':'none','savefig.dpi':300})
    for nombre,crear in FIGS:
        fig=crear()
        for ext in ('svg','png'):fig.savefig(a.salida/f'{nombre}.{ext}',facecolor='white',bbox_inches='tight',pad_inches=.12)
        plt.close(fig)
    print(f'OK: {len(FIGS)} diagramas (SVG y PNG); ejemplos sinteticos, no resultados experimentales')
if __name__=='__main__':main()
