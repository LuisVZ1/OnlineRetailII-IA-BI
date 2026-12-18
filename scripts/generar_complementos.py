"""Generación reproducible de textos V03 y escenarios independientes."""
from pathlib import Path
import argparse
import random
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'datos/sinteticos'
SEED = 20261218
PRODUCTS = """ceramic mugs|glass ornaments|wooden trays|picture frames|storage boxes|flower pots|candle holders|tea towels|gift bags|decorative tins|notebooks|paper lanterns|coasters|cushion covers|table runners|pencil cases|jewellery boxes|vases|greeting cards|placemats|key rings|wall clocks|aprons|teapots|serving bowls|coffee cups|scented candles|bookmarks|fridge magnets|shopping bags|napkins|lunch boxes""".split('|')
# Each row contains 4 training, 2 evaluation and 4 application patterns.
def corpus():
    for f in OUT.glob('pln_validacion_*.csv'):
        if pd.read_csv(f)[['topic','sentiment','notes']].notna().any().any():
            raise RuntimeError('Hay anotaciones. No se sobrescriben.')
    lines = Path(__file__).with_name('patrones_pln.txt').read_text(encoding='utf8').splitlines()
    assert len(lines)==32
    rand = random.Random(SEED)
    rows, seen = [], set()
    for i in range(0,32,4):
        topic = lines[i]
        for j, tone in enumerate(['negative','positive','neutral']):
            patterns = lines[i+j+1].split('|')
            assert len(patterns)==10
            for k, pattern in enumerate(patterns):
                assert pattern.count('@')==1 and pattern.lower() not in seen
                seen.add(pattern.lower())
                split = 'train' if k<4 else 'evaluation' if k<6 else 'application'
                size = {'train':1200,'evaluation':200,'application':1600}[split]
                n = size//24 + (i//4*3+j < size%24)
                families = list({'train':range(4),'evaluation':range(4,6),'application':range(6,10)}[split])
                count = n//len(families)+(families.index(k)<n%len(families))
                for product in rand.sample(PRODUCTS,count):
                    rows.append([pattern.replace('@',product),topic,tone,'en',split,True,
                                 f'F{i//4*30+j*10+k+1:03d}','template-v3',SEED])
    rand.shuffle(rows)
    d=pd.DataFrame(rows,columns='text topic_generation sentiment_generation language split synthetic_flag template_family generation_version seed'.split())
    d.insert(0,'text_id',[f'T3-{x:08X}' for x in rand.sample(range(2**31-1),len(rows))])
    assert d.text.is_unique and d.text_id.is_unique and len(d)==3000
    assert d.groupby('template_family').split.nunique().max()==1
    assert d.split.value_counts().to_dict()==dict(train=1200,evaluation=200,application=1600)
    d.to_csv(OUT/'pln_corpus.csv',index=False)
    d[d.split=='train'].to_csv(OUT/'pln_entrenamiento.csv',index=False)
    ev=d.loc[d.split=='evaluation',['text_id','text']].assign(topic='',sentiment='',notes='')
    for name in ('anotador_1','anotador_2','consenso'):
        ev.to_csv(OUT/f'pln_validacion_{name}.csv',index=False)
    d.loc[d.split=='application',['text_id','text','synthetic_flag']].to_csv(OUT/'pln_aplicacion.csv',index=False)

# PCG64 snapshot immediately before the original anomaly simulation.
rng=np.random.default_rng(20261217)
rng.bit_generator.state={'bit_generator':'PCG64','state':{'state':245482377983268204158146378647072267118,'inc':121950055938374774243281695843871738193},'has_uint32':0,'uinteger':1427749809}

def anomalies():
    base=pd.read_csv(ROOT/'datos/agregados/kpi_semanal.csv');assert len(base)==99
    # Training first 51 weeks, validation next 24, test last 24. No simulated events in train.
    rows=[];events=[]
    for rep in range(1,11):
        a=base[['week_start','gross_identified_gbp']].copy();a['scenario_id']=f'ANOM-{rep:02d}';a['split']=np.select([a.index<51,a.index<75],['train','validation'],default='test');a['simulated_gbp']=a.gross_identified_gbp;a['injected']=0;a['event_id']='';a['factor']=1.
        for split in ['validation','test']:
            candidates=a.index[(a.split==split)&(a.gross_identified_gbp>0)].tolist();used=set()
            for j,(typ,length) in enumerate([('spike',1),('drop',1),('persistent_spike',2),('persistent_drop',2)]):
                opts=[i for i in candidates if all(i+k in candidates and i+k not in used for k in range(-1,length+1))]
                if not opts:raise ValueError('No valid injection slot')
                i=int(rng.choice(opts));idx=list(range(i,i+length));used.update(range(i-1,i+length+1))
                fac=float(rng.uniform(1.4,2.1) if 'spike' in typ else rng.uniform(.35,.65));eid=f'{rep:02d}-{split}-{j+1}'
                a.loc[idx,'simulated_gbp']=a.loc[idx,'gross_identified_gbp']*fac;a.loc[idx,'injected']=1;a.loc[idx,'event_id']=eid;a.loc[idx,'factor']=fac
                events.append({'scenario_id':a.scenario_id.iloc[0],'event_id':eid,'split':split,'type':typ,'start_week':a.week_start.iloc[i],'duration_weeks':length,'factor':fac,'provenance':'synthetic_injection'})
        a['provenance']='real_baseline_with_synthetic_injections';rows.append(a)
    out=ROOT/'datos/sinteticos';pd.concat(rows,ignore_index=True).to_csv(out/'anomalias_controladas.csv',index=False);pd.DataFrame(events).to_csv(out/'registro_anomalias.csv',index=False)
    print('Anomalías: 10 escenarios,',len(events),'eventos; base original sin modificar.')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--regenerar-pln',action='store_true')
    parser.add_argument('--regenerar-anomalias',action='store_true')
    args=parser.parse_args()
    if args.regenerar_pln:
        corpus()
    if args.regenerar_anomalias:
        anomalies()
    if not any(vars(args).values()):
        parser.print_help()
