"""Genera datos sintéticos y escenarios, sin atribuirlos a clientes reales."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
SEED=20261217
rng=np.random.default_rng(SEED)
# Familias separadas por split; etiquetas de intención NO equivalen a anotaciones humanas.
# Los ejemplos son originales, en inglés, contextualizados en un minorista de regalos y hogar.
PRODUCTS=['ceramic mugs','glass ornaments','candle holders','gift bags','decorative tins','picture frames','heart-shaped decorations','storage boxes','paper lanterns','ribbons','tea towels','small toys','vintage-style signs','Christmas decorations','kitchen accessories','flower pots','notebooks','party supplies','wall hooks','gift wrap']
# Cada bloque contiene tres familias (entrenamiento, evaluación, aplicación), cada una con tres variantes.
T={
'quality':[
['The {p} arrived chipped; I cannot sell them.','Several {p} are poorly finished, unlike the pictures.','I expected better quality from these {p}.'],
['Lovely finish on the {p}; they look even better in person.','The {p} feel sturdy and well made.','Very pleased with the condition of the {p}.'],
['What material are the {p} made from?','Could you confirm the dimensions of the {p}?','Are these {p} suitable for everyday use?']],
'billing':[
['The invoice charges me for {n} extra {p}.','My bill for the {p} does not match what I ordered.','I seem to have paid twice for the {p}.'],
['The invoice for the {p} was accurate and clear.','Thanks for sorting the billing on my {p} order.','The charge for the {p} was exactly as agreed.'],
['Please send me the invoice for the {p}.','Does the total for the {p} include postage?','Could you explain the line on my bill for the {p}?']],
'delivery':[
['Still waiting for the {p}; I needed them this week.','The parcel with the {p} arrived too late for my display.','The tracking for my {p} has not moved.'],
['The {p} arrived ahead of schedule.','Quick delivery of the {p}, which was a relief.','The parcel of {p} reached me on time.'],
['When should I expect the {p} to arrive?','Is there tracking for the parcel of {p}?','Can the {p} be delivered to my shop?']],
'returns':[
['My refund for the returned {p} is still outstanding.','I sent back the {p} but have heard nothing.','The return process for the {p} is frustrating.'],
['My refund for the {p} was processed promptly.','Returning the {p} was surprisingly easy.','Thank you for arranging the replacement of the {p}.'],
['How do I return the {p} if they are unsuitable?','What is the return window for the {p}?','Can I exchange the {p} for a different design?']],
'availability':[
['The {p} were listed as available but my order was cancelled.','I cannot get enough {p} for my shop; this is disappointing.','The {p} are out of stock again.'],
['Glad the {p} were back in stock when I needed them.','Excellent selection of {p} available this time.','I was able to get all the {p} I wanted.'],
['Will the {p} be back in stock soon?','How many {p} are currently available?','Can I reserve {n} of the {p}?']],
'price':[
['The price of the {p} has gone up too much.','These {p} are not worth what I paid.','The quoted price for the {p} seems excessive.'],
['Good value for the {p} at this price.','The {p} were reasonably priced for my shop.','Very happy with the price of the {p}.'],
['What is the unit price for {n} {p}?','Do you offer a bulk price for the {p}?','Could you quote me for the {p}?']],
'service':[
['Nobody has answered my question about the {p}.','I have chased the enquiry about the {p} several times.','The reply about the {p} was not helpful.'],
['The team was helpful when I asked about the {p}.','Thanks for answering my question about the {p}.','Excellent assistance with my order of {p}.'],
['Who should I contact about the {p}?','Could someone advise me on the {p}?','I would like help choosing the {p}.']],
'general':[
['This experience buying {p} has put me off ordering again.','I am disappointed with my overall order of {p}.','My purchase of the {p} was not what I hoped for.'],
['I would happily order these {p} again.','A lovely experience buying the {p}.','The {p} were a hit with my customers.'],
['I am considering buying the {p} for my shop.','I have not tried the {p} yet.','I am comparing the {p} with other items.']]
}
# Split-specific sentence scaffolds. Evaluation uses distinct style, not merely a renamed template.
# Each semantic pattern can recur across splits; this is a limitation of template-based synthesis.
SCAFFOLDS={
 'train':['{s} I ordered {n} pieces.','{s} Please note this for my next order.','{s} This relates to my recent order.','{s} I bought them for {use}.','{s} I am writing from my small shop.','{s} My order included other gifts too.','{s} I placed the order {time}.','{s} I have ordered similar items before.'],
 'evaluation':['Regarding {use}: {s} I would appreciate a clear response.','A quick note after ordering {time}. {s}','I thought I should mention the following. {s}','For context, this was a mixed order for {use}. {s}','{s} That is the main point of my message, rather than the other items.','A follow-up on a recent order: {s}'],
 'application':['Hello, {s} Best regards.','{s} The other items in the parcel are not the issue.','I am getting in touch about my order from {time}. {s}','My shop carries items for {use}. {s}','{s} I wanted to let you know before placing another order.','{s} Many thanks for reading.','{s} Please reply when convenient.','For our next seasonal display: {s}']}
USES=['a shop display','a seasonal window','a family gift','a market stall','a small boutique','a craft fair','a party','a Christmas display','a gift hamper','a homewares shelf']
TIMES=['last week','earlier this month','a few days ago','before the weekend','on my last order','recently']
SENT=['negative','positive','neutral']
# Additional unseen semantic forms for independent evaluation, including negation and sarcasm.
EVAL={
'quality':[['Not a single one of the {p} was fit for display.','The {p} looked fine online; the broken edges say otherwise.','I would not call these {p} acceptable.'],['I cannot fault the workmanship of the {p}.','No damage at all on the {p}, despite my initial worries.','The finish of the {p} exceeded my expectations.'],['Before I decide, is the finish on the {p} painted or glazed?','Are the {p} washable?','I need to check how the {p} are manufactured.']],
'billing':[['Lovely surprise, another charge for {n} {p} I never ordered.','The paperwork adds up to more than the order confirmation for the {p}.','The amount taken for my {p} is wrong.'],['There was no discrepancy on the statement for the {p}.','The corrected invoice for my {p} is spot on.','I appreciate the transparent breakdown of the bill for the {p}.'],['May I have a VAT breakdown for the {p}?','Which reference should I use when paying for the {p}?','Please clarify the invoice reference for my {p}.']],
'delivery':[['So much for arriving before the weekend; the {p} came after it.','The {p} have yet to turn up although the expected date has passed.','I cannot open my display because the {p} are missing from the shipment.'],['Not late for once: the {p} arrived exactly when promised.','The courier delivered the {p} without any hold-up.','The {p} were here before I needed them, thank you.'],['Is collection possible instead of shipping the {p}?','Could you confirm which carrier will bring the {p}?','I need the estimated dispatch date for the {p}.']],
'returns':[['No sign of the money for the {p} I sent back.','It is hard to get anyone to arrange collection of the unwanted {p}.','I was promised a credit for the {p}; it never materialised.'],['I had no trouble exchanging the {p}.','The credit for my returned {p} came through without chasing.','The replacement {p} were arranged with no fuss.'],['Is a return authorisation required for the {p}?','Do I need to keep the packaging to return the {p}?','Would store credit be an option if I return the {p}?']],
'availability':[['I was told the {p} were in stock, yet none were supplied.','Another cancelled order for {p}; difficult to plan like this.','The stock listing for the {p} seems unreliable.'],['I did not have to wait for the {p} to be replenished this time.','All the {p} on my list were available; much appreciated.','Great to find enough {p} for the whole display.'],['Is a restock planned for the {p}?','Are the {p} available in smaller packs?','May I place a back order for the {p}?']],
'price':[['The {p} cost far more than I had budgeted.','A bargain, apparently, until I saw the price of the {p}.','I cannot justify paying that much for the {p}.'],['I was pleasantly surprised at how little the {p} cost.','The cost of the {p} leaves room in my budget.','The {p} offer fair value without needing a discount.'],['Is there a different rate for trade quantities of {p}?','Please confirm whether the {p} price is per item or per pack.','Has the list price of the {p} changed?']],
'service':[['Very helpful of you to leave my question about the {p} unanswered.','I cannot get a straight answer from the team about the {p}.','The response to my enquiry about the {p} did not resolve anything.'],['I did not have to chase anyone for advice on the {p}.','The agent explained the options for the {p} clearly.','The support I received about the {p} was excellent.'],['Which department handles enquiries about the {p}?','Could I speak to someone familiar with the {p}?','What is the best way to ask about the {p}?']],
'general':[['Not the experience I expected from a purchase of {p}.','I doubt I will buy {p} from you again.','Overall the order of {p} left me dissatisfied.'],['I have no complaints about the whole purchase of {p}.','I would recommend this shopping experience for the {p}.','All in all, buying the {p} went very well.'],['I am collecting information before deciding on the {p}.','I have not formed an opinion on the {p}.','This is my first enquiry about the {p}.']]
}

def corpus():
    rows=[]; used=set(); keys=[(topic,s) for topic in T for s in range(3)]
    for split,total in [('train',1200),('evaluation',200),('application',1600)]:
        counts=np.full(len(keys),total//len(keys));counts[:total%len(keys)]+=1
        for (topic,s),n in zip(keys,counts):
            templates=(EVAL if split=='evaluation' else T)[topic][s]
            for _ in range(n):
                for tries in range(1000):
                    pi=int(rng.integers(len(PRODUCTS)));ti=int(rng.integers(len(templates)));si=int(rng.integers(len(SCAFFOLDS[split])))
                    args={'p':PRODUCTS[pi],'n':int(rng.choice([2,4,6,8,12,24,48])),'use':str(rng.choice(USES)),'time':str(rng.choice(TIMES))}
                    sentence=templates[ti].format(**args); text=SCAFFOLDS[split][si].format(s=sentence,**args)
                    if text not in used:break
                else:raise RuntimeError('No unique text')
                used.add(text);rows.append({'text_id':f'SYN-TXT-{len(rows)+1:05d}','text':text,'topic_generation':topic,'sentiment_generation':SENT[s],'language':'en','split':split,'synthetic_flag':True,'template_family':f'{split}-{topic}-{SENT[s]}-{ti}','generation_version':'template-v1','seed':SEED})
    d=pd.DataFrame(rows);assert len(d)==3000 and d.text.is_unique
    out=ROOT/'datos/sinteticos';d.to_csv(out/'pln_corpus.csv',index=False)
    d.loc[d.split.eq('train')].to_csv(out/'pln_entrenamiento.csv',index=False)
    ev=d.loc[d.split.eq('evaluation'),['text_id','text']].sample(frac=1,random_state=SEED)
    for name in ['anotador_1','anotador_2','consenso']:
        a=ev.copy();a['topic']='';a['sentiment']='';a['notes']='';a.to_csv(out/f'pln_validacion_{name}.csv',index=False)
    d.loc[d.split.eq('application'),['text_id','text','synthetic_flag']].to_csv(out/'pln_aplicacion.csv',index=False)
    print('PLN',d.groupby('split').size().to_dict())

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
    import argparse
    p=argparse.ArgumentParser();p.add_argument('--regenerar-pln',action='store_true');args=p.parse_args()
    if args.regenerar_pln:
        for f in (ROOT/'datos/sinteticos').glob('pln_validacion_*.csv'):
            if pd.read_csv(f)[['topic','sentiment','notes']].notna().any().any():
                raise RuntimeError('Anotaciones humanas existentes: no sobrescribir.')
        corpus();anomalies()
    else:
        # conservar el estado del RNG para reproducir las anomalías de V01 sin modificar anotaciones.
        print('PLN y anomalías V01 conservados; --regenerar-pln regenera corpus y anomalías.')
