"""Piloto estratificado 100% artificial, contextualizado por agregados de entrenamiento.
No reproduce individuos reales ni prueba el efecto de una intervención comercial."""
from pathlib import Path
import numpy as np
import pandas as pd
ROOT=Path(__file__).resolve().parents[1]
SEED=20261218

def generate():
    rng=np.random.default_rng(SEED)
    a=pd.read_csv(ROOT/'datos/agregados/perfiles_referencia_train.csv')
    h=pd.read_csv(ROOT/'parametros/parametros_retencion_segmentos.csv')
    rows=[]
    for j,r in a.merge(h,on='profile_id',validate='one_to_one').iterrows():
        n=1000; arm=np.repeat([0,1],n//2);rng.shuffle(arm)
        f=np.maximum(1,np.rint(rng.lognormal(np.log(r.frequency_median),.40,n))).astype(int)
        f=np.maximum(f,int(r.frequency_threshold)) if r.high_frequency else np.minimum(f,int(r.frequency_threshold)-1)
        m=rng.lognormal(np.log(r.monetary_90d_median_gbp),.50,n)
        m=np.maximum(m,r.monetary_threshold_gbp) if r.high_monetary else np.minimum(m,r.monetary_threshold_gbp-.01)
        m=np.round(m,2)
        rec=np.clip(np.rint(rng.normal(r.recency_median_days,6,n)),0,30).astype(int)
        b=float(r.historical_retention_rate);base=rng.beta(b*18,(1-b)*18,n)
        tau=np.clip(np.full(n,r.uplift_base),-base,1-base)
        prob=np.clip(base+arm*tau,0,1)
        y=rng.binomial(1,prob)
        rows.append(pd.DataFrame(dict(experiment_id='SYN-PILOT-02',synthetic_customer_id=[f'SYN-AB2-{j*n+i+1:05d}' for i in range(n)],profile_id=r.profile_id,frequency_180d=f,monetary_90d=m,recency_days=rec,treatment=arm,baseline_retention_prob=base,assumed_uplift=tau,simulated_retention_prob=prob,retained_90d_simulated=y,intervention_cost_gbp=arm*r.cost_base_gbp,synthetic_flag=True,seed=SEED)))
    d=pd.concat(rows,ignore_index=True)
    d=d.sample(frac=1,random_state=SEED).reset_index(drop=True)
    d.to_csv(ROOT/'datos/sinteticos/piloto_ab_simulado_v02.csv',index=False)
    # Synthetic descriptive effect by stratum, not a forecast or evidence of actual impact.
    results=[]
    for name,g in [('TOTAL_BALANCEADO',d),*list(d.groupby('profile_id'))]:
        z=g.groupby('treatment').retained_90d_simulated.agg(['size','mean'])
        delta=z.loc[1,'mean']-z.loc[0,'mean']
        se=np.sqrt((z['mean']*(1-z['mean'])/z['size']).sum())
        results.append(dict(profile_id=name,n_control=int(z.loc[0,'size']),n_treatment=int(z.loc[1,'size']),retention_control=z.loc[0,'mean'],retention_treatment=z.loc[1,'mean'],difference_absolute=delta,ci95_low=delta-1.96*se,ci95_high=delta+1.96*se,provenance='synthetic_simulation_not_real_effect'))
    pd.DataFrame(results).to_csv(ROOT/'datos/sinteticos/resumen_piloto_ab_v02.csv',index=False)
    return d

if __name__=='__main__':
    print(generate().groupby(['profile_id','treatment']).retained_90d_simulated.agg(['size','mean']))
