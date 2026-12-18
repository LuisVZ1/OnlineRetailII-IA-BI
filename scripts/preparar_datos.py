"""Genera insumos analíticos. No modifica E1. Datos de cliente solo en entorno de ejecución.
Uso: python scripts/preparar_datos.py --out salida_local [--e1-zip archivo.zip]
Sin --e1-zip descarga UCI y reproduce la proyección analítica de plata E1.
"""
from pathlib import Path
import argparse, hashlib, json, shutil, zipfile
import numpy as np
import pandas as pd
from urllib.request import urlopen
URL='https://archive.ics.uci.edu/static/public/502/online+retail+ii.zip'
SHA='bcbe73b35f5b7babf197fb0cb983a11f5d9ff929078d4aa53d171b1f2df2e980'
COLS=['Invoice','StockCode','Description','Quantity','InvoiceDate','Price','Customer ID','Country']
KEEP=['Invoice','StockCode','Quantity','InvoiceDate','Price','Customer ID','Country','row_id','cancel_flag','transaction_type','amount','reversion_exacta','eligible_retention']
SEED=20261217

def sha_file(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024**2),b''): h.update(b)
    return h.hexdigest()

def load_e1(path):
    with zipfile.ZipFile(path) as z:
        member=next(n for n in z.namelist() if n.endswith('/online_retail_II_plata.csv'))
        with z.open(member) as f:
            d=pd.read_csv(f,usecols=KEEP,dtype={'Invoice':str,'StockCode':str,'Customer ID':str},parse_dates=['InvoiceDate'])
    assert len(d)==1044848 and d.row_id.is_unique
    return d

def download_uci(cache):
    cache.mkdir(parents=True,exist_ok=True); xlsx=cache/'online_retail_II.xlsx'
    if not xlsx.exists():
        p=cache/'uci.zip'; tmp=p.with_suffix('.part')
        with urlopen(URL,timeout=180) as r, tmp.open('wb') as f:
            shutil.copyfileobj(r,f)
        tmp.replace(p)
        with zipfile.ZipFile(p) as z:
            with z.open(next(n for n in z.namelist() if n.lower().endswith('.xlsx'))) as src,xlsx.open('wb') as dst: shutil.copyfileobj(src,dst)
    assert sha_file(xlsx)==SHA,'Fuente UCI distinta de E1'
    return xlsx

def match_reversals(x):
    """Misma regla limitada a las 100 mayores compras del prefijo, como E1.
    x debe contener exclusivamente información disponible al corte.
    """
    keys=['Customer ID','StockCode','Price','Quantity']
    buys=x.loc[x.transaction_type.eq('compra') & x['Customer ID'].notna(),['row_id','InvoiceDate','amount']+keys]
    rev=x.loc[x.cancel_flag & x.Quantity.lt(0) & x['Customer ID'].notna(),['row_id','InvoiceDate']+keys].copy()
    rev['Quantity']=-rev.Quantity
    top=buys.nlargest(100,'amount'); sk=top[keys].drop_duplicates()
    pairs=buys.merge(sk,on=keys).merge(rev.merge(sk,on=keys),on=keys,suffixes=('_compra','_reversion'))
    pairs=pairs.loc[pairs.InvoiceDate_reversion.ge(pairs.InvoiceDate_compra)]
    unique=~pairs.row_id_compra.duplicated(False)&~pairs.row_id_reversion.duplicated(False)
    return set(pairs.loc[unique & pairs.row_id_compra.isin(top.row_id),'row_id_compra'])

def reconstruct(xlsx):
    """Proyección de las columnas necesarias de E1, no reproduce columnas de texto/alertas irrelevantes.
    Verifica multiplicidades de hojas, total de plata, reversiones y clasificación.
    """
    assert sha_file(xlsx)==SHA
    with pd.ExcelFile(xlsx,engine='openpyxl') as xl:
        parts=[]
        for s in xl.sheet_names:
            t=pd.read_excel(xl,sheet_name=s,dtype={'Invoice':str,'StockCode':str});t['source_sheet']=s;parts.append(t)
    raw=pd.concat(parts,ignore_index=True);del parts
    assert len(raw)==1067371
    raw['row_id']=np.arange(len(raw)); day=pd.to_datetime(raw.InvoiceDate).dt.normalize()
    sheets=sorted(raw.source_sheet.unique()); shared=set(day[raw.source_sheet.eq(sheets[0])]) & set(day[raw.source_sheet.eq(sheets[1])])
    cnt=raw.loc[day.isin(shared)].groupby(COLS+['source_sheet'],dropna=False).size().unstack(fill_value=0).reindex(columns=sheets,fill_value=0)
    assert cnt[sheets[0]].eq(cnt[sheets[1]]).all()
    remove=raw.source_sheet.eq(sheets[1])&day.isin(shared);assert int(remove.sum())==22523
    x=raw.loc[~remove].copy();del raw,cnt
    for k in ['Invoice','StockCode','Country']:x[k]=x[k].astype('string').str.strip().replace('',pd.NA)
    for k in ['Quantity','Price','Customer ID']:x[k]=pd.to_numeric(x[k],errors='coerce')
    x['InvoiceDate']=pd.to_datetime(x.InvoiceDate); x['cancel_flag']=x.Invoice.str.upper().str.startswith('C',na=False);x['amount']=x.Quantity*x.Price
    product=x.StockCode.str.fullmatch(r'\d{5}[A-Za-z]*',na=False)
    special=x.StockCode.str.upper().map({'B':'ajuste_deuda','M':'manual','AMAZONFEE':'comision','POST':'envio','DOT':'envio','D':'descuento','C2':'envio'})
    x['transaction_type']='otro_especial';x.loc[product,'transaction_type']='movimiento_mercancia'
    x.loc[product&x.Quantity.gt(0)&x.Price.gt(0)&~x.cancel_flag,'transaction_type']='compra'
    x.loc[product&x.Quantity.lt(0)&x.Price.gt(0),'transaction_type']='devolucion'
    x.loc[product&x.cancel_flag,'transaction_type']='cancelacion';x.loc[special.notna(),'transaction_type']=special[special.notna()]
    x['reversion_exacta']=x.row_id.isin(match_reversals(x));x['eligible_retention']=x.transaction_type.eq('compra')&x['Customer ID'].notna()&~x.reversion_exacta
    ids=sorted(x['Customer ID'].dropna().unique());x['Customer ID']=x['Customer ID'].map({v:f'C{i:06d}' for i,v in enumerate(ids,1)})
    assert len(x)==1044848 and int(x.reversion_exacta.sum())==9
    return x[KEEP].copy()

def eligible_prefix(x,end):
    pref=x.loc[x.InvoiceDate<end+pd.Timedelta(days=1)]
    return pref.loc[pref.transaction_type.eq('compra')&pref['Customer ID'].notna()&~pref.row_id.isin(match_reversals(pref))]

def snapshots(x):
    """Ventanas previas de 180,90,30 días; candidato compró en mes de corte.
    Etiqueta evalúa compras elegibles (regla de reversión recalculada al fin del horizonte).
    No usa flags retrospectivos de E1 como predictores.
    """
    last=x.InvoiceDate.max().normalize(); rows=[]
    for end in pd.date_range('2010-06-30','2011-11-30',freq=pd.offsets.MonthEnd()):
        p=eligible_prefix(x,end); start=end-pd.Timedelta(days=179)
        h=p.loc[p.InvoiceDate.ge(start)].copy();h['day']=h.InvoiceDate.dt.normalize()
        g=h.groupby('Customer ID'); f=g.agg(monetary_180d=('amount','sum'),frequency_180d=('Invoice','nunique'),units_180d=('Quantity','sum'),products_180d=('StockCode','nunique'),purchase_days_180d=('day','nunique'),last_purchase=('day','max'))
        f['recency_days']=(end-f.pop('last_purchase')).dt.days
        f['ticket_180d']=f.monetary_180d/f.frequency_180d
        first=p.groupby('Customer ID').InvoiceDate.min().dt.normalize();f['observed_tenure_days']=(end-first.reindex(f.index)).dt.days
        for n in (30,90):
            w=h.loc[h.day.ge(end-pd.Timedelta(days=n-1))].groupby('Customer ID');f[f'monetary_{n}d']=w.amount.sum().reindex(f.index,fill_value=0);f[f'frequency_{n}d']=w.Invoice.nunique().reindex(f.index,fill_value=0)
        f['monetary_prev90d']=f.monetary_180d-f.monetary_90d;f['frequency_prev90d']=h.loc[h.day.lt(end-pd.Timedelta(days=89))].groupby('Customer ID').Invoice.nunique().reindex(f.index,fill_value=0)
        c=h.sort_values(['InvoiceDate','row_id']).drop_duplicates('Customer ID',keep='last').set_index('Customer ID').Country
        f['country_last']=c.reindex(f.index);f['geo_group']=np.where(f.country_last.eq('United Kingdom'),'UK','Other')
        current=h.loc[h.day.ge(end.replace(day=1))].groupby('Customer ID');f['candidate_month']=f.index.isin(current.size().index);f['gross_current_month']=current.amount.sum().reindex(f.index,fill_value=0)
        r=x.loc[x['Customer ID'].notna()&x.InvoiceDate.ge(start)&x.InvoiceDate.lt(end+pd.Timedelta(days=1))&x.transaction_type.isin(['cancelacion','devolucion'])].groupby('Customer ID')
        f['return_cancel_lines_180d']=r.size().reindex(f.index,fill_value=0);f['return_cancel_abs_gbp_180d']=r.amount.sum().abs().reindex(f.index,fill_value=0)
        horizon=end+pd.Timedelta(days=90); f['cutoff']=end.date().isoformat(); f['label_end']=horizon.date().isoformat()
        if horizon<=last:
            future=eligible_prefix(x,horizon); active=future.loc[future.InvoiceDate.ge(end+pd.Timedelta(days=1)),'Customer ID'].unique()
            f['inactivo_90d']=(~f.index.isin(active)).astype(int)
        else:f['inactivo_90d']=pd.NA
        y,m=end.year,end.month
        split='monitor_only'
        if y==2010 and 6<=m<=11:split='train'
        elif y==2011 and m in (3,4):split='validation'
        elif y==2011 and m==8:split='test'
        elif y==2011 and m==11:split='score_unlabeled'
        f['split']=split;f['provenance']='derived_real';rows.append(f.reset_index().rename(columns={'Customer ID':'customer_key'}))
    df=pd.concat(rows,ignore_index=True);df['inactivo_90d']=df.inactivo_90d.astype('Int64')
    assert not df.duplicated(['customer_key','cutoff']).any()
    for a,b in [('train','validation'),('validation','test')]:assert df.loc[df.split.eq(a),'label_end'].max()<df.loc[df.split.eq(b),'cutoff'].min()
    assert df.loc[df.split.eq('score_unlabeled'),'inactivo_90d'].isna().all()
    return df

def weekly(x):
    # Variante observable al momento: compras positivas identificadas, sin exclusión retrospectiva.
    start=pd.Timestamp('2010-01-04'); end=pd.Timestamp('2011-11-27')
    p=x.loc[x.transaction_type.eq('compra')&x['Customer ID'].notna()&x.InvoiceDate.ge(start)&x.InvoiceDate.lt(end+pd.Timedelta(days=1))].copy()
    p['week_start']=p.InvoiceDate.dt.to_period('W-SUN').dt.start_time
    g=p.groupby('week_start');k=g.agg(gross_identified_gbp=('amount','sum'),active_customers=('Customer ID','nunique'))
    k['customer_invoices']=p[['week_start','Customer ID','Invoice']].drop_duplicates().groupby('week_start').size()
    k['retrospective_E1_gbp']=p.loc[p.eligible_retention].groupby('week_start').amount.sum();k['retrospective_E1_gbp']=k.retrospective_E1_gbp.fillna(0)
    k=k.reindex(pd.date_range(start,end,freq='W-MON'),fill_value=0).rename_axis('week_start').reset_index()
    k['frequency']=k.customer_invoices/k.active_customers.replace(0,np.nan);k['ticket_gbp']=k.gross_identified_gbp/k.customer_invoices.replace(0,np.nan)
    assert np.allclose(k.gross_identified_gbp,(k.active_customers*k.frequency*k.ticket_gbp).fillna(0))
    k['provenance']='derived_real';return k

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',default='salida_local');p.add_argument('--e1-zip');p.add_argument('--xlsx');args=p.parse_args();out=Path(args.out);out.mkdir(parents=True,exist_ok=True)
    x=load_e1(args.e1_zip) if args.e1_zip else reconstruct(Path(args.xlsx) if args.xlsx else download_uci(out/'cache'))
    print('Plata analítica:',len(x),'reversiones:',int(x.reversion_exacta.sum()),flush=True)
    k=weekly(x);k.to_csv(out/'kpi_semanal.csv',index=False)
    df=snapshots(x);df.to_csv(out/'clientes_snapshot.csv',index=False)
    rfm=df.loc[df.cutoff.eq('2011-11-30'),['customer_key','cutoff','recency_days','frequency_180d','monetary_180d','ticket_180d','country_last','geo_group','candidate_month','provenance']];rfm.to_csv(out/'clientes_rfm.csv',index=False)
    scores=df.loc[df.split.eq('score_unlabeled') & df.candidate_month].drop(columns=['inactivo_90d']);scores.to_csv(out/'candidatos_prescripcion.csv',index=False)
    stats=df.loc[df.candidate_month].groupby(['split','cutoff']).agg(candidatos=('customer_key','size'),etiquetas=('inactivo_90d','count'),inactivos=('inactivo_90d','sum'),tasa_inactividad=('inactivo_90d','mean')).reset_index();stats.loc[stats.etiquetas.eq(0),'inactivos']=pd.NA;stats.to_csv(out/'resumen_cohortes.csv',index=False)
    report={'plata_rows':len(x),'retrospective_reversals':int(x.reversion_exacta.sum()),'snapshot_rows':len(df),'rfm_rows':len(rfm),'candidates_scoring':len(scores),'weeks':len(k),'last_source_date':str(x.InvoiceDate.max()),'source_sha256':SHA,'target':'inactividad, no abandono definitivo','source_mode':'E1 ZIP' if args.e1_zip else 'UCI reproducida','checks':['unique customer-cutoff','complete horizons','purged chronological splits','KPI identity','unlabeled scoring']}
    (out/'validacion_datos.json').write_text(json.dumps(report,indent=2,ensure_ascii=False));print(report,flush=True)
if __name__=='__main__':main()
