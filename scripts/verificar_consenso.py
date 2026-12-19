"""Valida el acuerdo de E2A sin consultar las etiquetas del generador."""
import pandas as pd
from comparar_anotaciones import DATA, comparar

# Decisiones ratificadas por ambos anotadores el 19 de diciembre de 2026.
REGLAS = [
    ('Finding the full range of ', 'availability', 'positive', 'La satisfacción se refiere a la disponibilidad del surtido completo.'),
    ('Our shop includes ', 'general', 'neutral', 'El cliente describe su catálogo de temporada sin indicar existencias del proveedor.'),
    ('If only all my shopping went as well as ', 'general', 'positive', 'El pedido actual sirve como ejemplo de una buena experiencia de compra.'),
    ('How many more forms must I fill in ', 'returns', 'negative', 'La pregunta expresa frustración por los trámites adicionales de devolución.'),
]

def reconstruir():
    stats, diferencias = comparar()
    if stats['pending_rows'] != 16:
        raise ValueError('Cambió el conjunto de discrepancias originales')
    a,b = [pd.read_csv(DATA/f'pln_validacion_anotador_{i}.csv',keep_default_na=False).set_index('text_id',verify_integrity=True) for i in (1,2)]
    final = a[['text','topic','sentiment']].copy()
    final['notes'] = ''
    for col in ('topic','sentiment'):
        final.loc[~a[col].eq(b[col]),col] = ''
    for prefix,tema,tono,motivo in REGLAS:
        ids = diferencias.index[diferencias.text.str.startswith(prefix)]
        if len(ids)!=4 or final.loc[ids,'notes'].ne('').any():
            raise ValueError(prefix)
        for col,valor in [('topic',tema),('sentiment',tono)]:
            if not final.loc[ids,col].isin(['',valor]).all():
                raise ValueError('La regla alteraría una coincidencia original')
            final.loc[ids,col]=valor
        final.loc[ids,'notes']=motivo
    if final[['topic','sentiment']].eq('').any().any() or final.notes.ne('').sum()!=16:
        raise ValueError('Consenso incompleto')
    return final.reset_index()

if __name__=='__main__':
    esperado=reconstruir()
    publicado=pd.read_csv(DATA/'pln_validacion_consenso.csv',keep_default_na=False)
    pd.testing.assert_frame_equal(esperado,publicado)
    corpus=pd.read_csv(DATA/'pln_corpus.csv',usecols=['text_id','text','split'])
    muestra=corpus.loc[corpus.split.eq('evaluation'),['text_id','text']]
    pd.testing.assert_frame_equal(muestra.reset_index(drop=True),publicado[['text_id','text']])
    print('E2A · 200 registros verificados. 184 acuerdos iniciales completos y 16 discrepancias resueltas. Pendientes: 0.')
