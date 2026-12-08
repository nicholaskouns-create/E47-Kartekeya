from pathlib import Path
import numpy as np,json
from sklearn.linear_model import Ridge
out=Path(__file__).parent
source=out/'sunspots.csv'
a=np.genfromtxt(source,delimiter=',',names=True); years=a['YEAR'].astype(int); values=a['SUNACTIVITY']; cut=1948
train=years<=cut; mu=values[train].mean(); sd=values[train].std(); v=(values-mu)/sd
X=np.array([v[i-125:i][::-1] for i in range(125,len(v))]); Y=v[125:]; fit=years[125:]<=cut
reg=Ridge(alpha=1,fit_intercept=False).fit(X[fit],Y[fit]); F=np.zeros((125,125)); F[0]=reg.coef_;F[1:,:-1]=np.eye(124)
A,B,G,D=F[:47,:47],F[:47,47:],F[47:,:47],F[47:,47:]
assert not np.any(np.linalg.matrix_power(D,78))
rows=[]; maxerr=0; comparisons=0
for h in [1,3,6,12]:
    truth=[]; fullpred=[]; mempred=[]; autopred=[]; persist=[]
    powers=[np.eye(78)]
    for k in range(h-1):powers.append(powers[-1]@D)
    for i in range(125,len(v)-h+1):
        if years[i]<=cut: continue
        x=v[i-125:i][::-1].copy(); z=x[47:]; ys=[x[:47].copy()]; full=x.copy(); auto=ys[0].copy()
        for t in range(h):
            full=F@full; auto=A@auto; nxt=A@ys[-1]+B@powers[t]@z
            for j in range(t):nxt+=B@powers[t-1-j]@G@ys[j]
            ys.append(nxt); maxerr=max(maxerr,float(np.max(abs(full[:47]-nxt)))); comparisons+=47
        truth.append(values[i+h-1]); fullpred.append(full[0]*sd+mu); mempred.append(ys[-1][0]*sd+mu); autopred.append(auto[0]*sd+mu); persist.append(values[i-1])
    rmse=lambda p:float(np.sqrt(np.mean((np.array(p)-truth)**2)))
    rows.append(dict(horizon=h,origins=len(truth),full_rmse=rmse(fullpred),memory_rmse=rmse(mempred),autonomous_rmse=rmse(autopred),persistence_rmse=rmse(persist),max_prediction_delta=float(np.max(abs(np.array(fullpred)-mempred)))))
assert maxerr<1e-10
receipt=dict(train_through=cut,test_years=[1949,2008],training_examples=int(fit.sum()),model='fixed ridge alpha=1, no intercept in training-normalized coordinates; 125-lag companion, 47 protected newest lags; exact nilpotence D^78=0',coordinate_comparisons=comparisons,max_normalized_state_error=maxerr,rows=rows,source='historical sunspots, previously archived Statsmodels dataset; held-out retrospective forecasts, not prospective measurements')
(out/'empirical-receipt.json').write_text(json.dumps(receipt,indent=2)+'\n'); print(json.dumps(receipt,indent=2))
