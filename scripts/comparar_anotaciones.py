"""Comparación previa al consenso, sin usar etiquetas de generación."""
from pathlib import Path
import pandas as pd
import json

DATA = Path(__file__).resolve().parents[1]/'datos/sinteticos'
CLASSES = {'topic': set('quality billing delivery returns availability price service general'.split()),
           'sentiment': set('positive neutral negative'.split())}

def comparar():
    def leer(s):
        df = pd.read_csv(DATA/f'pln_validacion_{s}.csv',keep_default_na=False)
        if len(df)!=200 or df.text_id.eq('').any() or not df.text.is_unique:
            raise ValueError(f'Muestra inválida en {s}')
        return df.set_index('text_id',verify_integrity=True).sort_index()
    base = leer('consenso')[['text']]
    for i in (1,2):
        d = leer(f'anotador_{i}')
        if not d.text.equals(base.text):
            raise ValueError('Identificadores o textos distintos')
        for col,values in CLASSES.items():
            if not d[col].isin(values).all():
                raise ValueError(f'Etiquetas inválidas en {col}')
            base[f'{col}_{i}'] = d[col]
    stats = {}
    for col in CLASSES:
        a,b = base[f'{col}_1'],base[f'{col}_2']
        ok = a.eq(b)
        po = ok.mean()
        pe = a.value_counts(normalize=True).mul(b.value_counts(normalize=True),fill_value=0).sum()
        stats[col] = dict(matches=int(ok.sum()),agreement=float(po),
                          kappa=round(float((po-pe)/(1-pe)),8) if pe<1 else None)
        base[col+'_acuerdo'] = a.where(ok,'')
    pendientes = base.loc[base.topic_acuerdo.eq('') | base.sentiment_acuerdo.eq('')]
    stats.update(n=len(base),pending_rows=len(pendientes))
    return stats,pendientes

if __name__=='__main__':
    import sys
    stats,pendientes = comparar()
    print(json.dumps(stats,indent=2))
    if len(sys.argv)>1:
        pendientes.to_csv(sys.argv[1],encoding='utf-8-sig')
