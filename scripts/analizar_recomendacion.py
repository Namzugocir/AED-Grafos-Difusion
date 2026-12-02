"""Metricas macro por usuario, catalogo y diferencias pareadas."""
from pathlib import Path
import sys, json, math
import numpy as np
import pandas as pd
root=Path(__file__).resolve().parents[1]/'results'; suffix='' if '--referencia' in sys.argv else '_local'
d=pd.read_csv(root/f'recomendacion{suffix}.csv')
meta=json.loads((root/f'kuairec_preprocesado{suffix}.json').read_text())
methods=['aleatoria','popularidad','afinidad_binaria','afinidad_ponderada']
assert set(d.metodo)==set(methods) and not d.duplicated(['usuario','metodo','video']).any()
assert d.relevante.isin([0,1]).all() and (d.positivos_test<=d.candidatos).all()
assert d.groupby(['usuario','metodo']).size().eq(20).all()
assert d.usuario.nunique()==meta['usuarios'] and len(d)==meta['usuarios']*len(methods)*20
assert d.groupby(['usuario','metodo']).puesto.apply(lambda s: sorted(s)==list(range(1,21))).all()
assert d.groupby('usuario').positivos_test.nunique().eq(1).all()
assert d.groupby('usuario').candidatos.nunique().eq(1).all()
assert d.drop_duplicates('usuario').positivos_test.sum()==meta['test_positivos']
rows=[]; user_rows=[]
for k in [5,10,20]:
    z=d[d.puesto<=k].copy(); z['dcg']=z.relevante/np.log2(z.puesto+1)
    ag=z.groupby(['usuario','metodo']).agg(hits=('relevante','sum'),positivos=('positivos_test','first'),dcg=('dcg','sum'))
    ag['precision']=ag.hits/k; ag['recall']=ag.hits/ag.positivos.replace(0,np.nan)
    ideal=np.cumsum([0]+[1/math.log2(i+1) for i in range(1,k+1)])
    ag['ndcg']=ag.dcg/np.where(ag.positivos>0,ideal[np.minimum(ag.positivos,k)],np.nan)
    ag['hit_rate']=(ag.hits>0).astype(float)
    base=ag.xs('popularidad',level='metodo').precision
    for m in methods:
        a=ag.xs(m,level='metodo'); x=z[z.metodo==m]; delta=a.precision-base
        se=delta.std(ddof=1)/math.sqrt(len(delta)); mean=delta.mean()
        rows.append(dict(k=k,metodo=m,usuarios=len(a),usuarios_con_positivos=int((a.positivos>0).sum()),precision=a.precision.mean(),recall=a.recall.mean(),ndcg=a.ndcg.mean(),hit_rate=a.hit_rate.mean(),videos_distintos=x.video.nunique(),cobertura=x.video.nunique()/meta['videos'],popularidad_media=x.popularidad_train.mean(),delta_precision_pop=mean,ic95_inf=mean-1.96*se,ic95_sup=mean+1.96*se))
        for u,r in a.iterrows(): user_rows.append(dict(k=k,metodo=m,usuario=u,precision=r.precision,recall=r.recall,ndcg=r.ndcg,hit_rate=r.hit_rate))
summary=pd.DataFrame(rows);summary.to_csv(root/f'resumen_recomendacion{suffix}.csv',index=False,float_format='%.9f',lineterminator='\n');pd.DataFrame(user_rows).to_csv(root/f'metricas_recomendacion_usuario{suffix}.csv',index=False,float_format='%.9f',lineterminator='\n')
print(summary[['k','metodo','precision','recall','ndcg','cobertura','popularidad_media']].to_string(index=False,float_format=lambda x:f'{x:.4f}'))
