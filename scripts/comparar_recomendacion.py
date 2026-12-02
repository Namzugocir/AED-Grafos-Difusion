from pathlib import Path
import json
import pandas as pd
import numpy as np
r=Path(__file__).resolve().parents[1]/'results'
assert json.loads((r/'kuairec_preprocesado.json').read_text())==json.loads((r/'kuairec_preprocesado_local.json').read_text()),'Preprocesamiento diferente'
assert (r/'recomendacion.csv').read_text()==(r/'recomendacion_local.csv').read_text(),'Rankings diferentes'
for n in ['resumen_recomendacion','metricas_recomendacion_usuario']:
    a=pd.read_csv(r/f'{n}.csv'); b=pd.read_csv(r/f'{n}_local.csv');pd.testing.assert_frame_equal(a,b,check_exact=False,rtol=1e-8,atol=1e-8)
print('OK KuaiRec: preprocesamiento, rankings y metricas coincidentes')
