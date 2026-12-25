"""Exponential-smoothing fits (level / level+trend / additive Winters) for the SAS example.
Same model family as PROC ESM model=simple|linear|addwinters. SAS picks its own starting
values, so its numbers can differ a little from these."""
import json, numpy as np
from scipy.optimize import minimize
rng=np.random.default_rng(3)
season=np.array([-34,-30,-16,2,18,36,46,42,20,-6,-28,-50])*0.9
y=np.round(80+1.0*np.arange(36)+np.tile(season,3)+np.cumsum(rng.normal(0,2.6,36))+rng.normal(0,3.0,36)).astype(int)
S=12
def run(p,kind,full=False):
    a=p[0]; g=p[1] if kind=='addwinters' else a; d=p[2] if kind=='addwinters' else 0
    n=len(y); X=np.c_[np.ones(n),np.arange(1,n+1)]
    if kind=='addwinters':
        D=np.zeros((n,11)); 
        for i in range(n):
            if i%12<11: D[i,i%12]=1
            else: D[i,:]=-1
        b=np.linalg.lstsq(np.c_[X,D],y,rcond=None)[0]; L,T=b[0],b[1]; s=list(np.r_[b[2:],-b[2:].sum()])
    elif kind=='linear': b=np.linalg.lstsq(X[:12],y[:12],rcond=None)[0]; L,T=b; s=[0]*12
    else: L,T,s=y[:6].mean(),0,[0]*12
    fit=[]
    for i in range(n):
        T0=0 if kind=='simple' else T
        f=L+T0+s[i%12]; e=y[i]-f; fit.append(f)
        L=L+T0+a*e
        if kind!='simple': T=T0+a*g*e
        if kind=='addwinters': s[i%12]+=d*(1-a)*e
    e=y-np.array(fit)
    return (e,fit,L,T,s) if full else (e**2).sum()
out={'y':y.tolist()}
for k,x0 in (('simple',[.5]),('linear',[.3]),('addwinters',[.2,.1,.2])):
    r=min((minimize(run,np.array(x0)*m,args=(k,),bounds=[(.001,.999)]*len(x0)) for m in(.3,1,1.6)),key=lambda r:r.fun)
    e,fit,L,T,s=run(r.x,k,True); H=12
    rmse=float(np.sqrt((e**2).mean())); a=r.x[0]; g=r.x[1] if len(r.x)>1 else a; d=r.x[2] if len(r.x)>1 else 0
    fc=[L+(0 if k=='simple' else (h+1)*T)+s[h%12] for h in range(H)]
    psi=[a+(0 if k=='simple' else j*a*g)+(d*(1-a) if j%12==0 else 0) for j in range(1,H)]
    sig=np.sqrt((e**2).sum()/(36-len(r.x)))
    sd=[sig*np.sqrt(1+sum(q*q for q in psi[:h])) for h in range(H)]
    out[k]=dict(par=r.x.tolist(),rmse=rmse,fit=[float(v) for v in fit],fc=[float(v) for v in fc],lo=[float(f-1.96*q) for f,q in zip(fc,sd)],hi=[float(f+1.96*q) for f,q in zip(fc,sd)])
    print(k,r.x.round(3),round(rmse,2),np.round(fc).astype(int).tolist(),np.round(out[k]['lo']).astype(int).tolist(),np.round(out[k]['hi']).astype(int).tolist())
# holdout demo: fit on the first 30 months, forecast the 6 hidden ones
full=y; y=full[:30]; r=minimize(run,np.array([.2,.1,.2]),args=('addwinters',),bounds=[(.001,.999)]*3); e,fit,L,T,s=run(r.x,'addwinters',True)
out['hold']=[float(L+(h+1)*T+s[(30+h)%12]) for h in range(6)]; print('holdout',np.round(out['hold']),full[30:]); y=full
print(y.tolist()); json.dump(out,open('model.json','w'))
