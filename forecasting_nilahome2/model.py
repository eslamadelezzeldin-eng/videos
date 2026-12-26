"""Numbers for the SAS screens of the profit film -> va.json (NilaHome_Sales.csv without the one-off tender; millions of EGP)."""
import sys,os,json,tempfile,numpy as np,pandas as pd
from pathlib import Path
from scipy.optimize import minimize
HD=Path(__file__).resolve().parent; PR=HD.parent/'forecasting_practice'; sys.path.insert(0,str(PR)); sys.dont_write_bytecode=True; os.chdir(tempfile.mkdtemp())
from make_data import fit,run
d=pd.read_csv(PR/'NilaHome_Sales.csv',parse_dates=['Month']); n=len(d); allu=d.groupby('Month').Units_Sold.sum(); d=d[d.Units_Sold<=5000]; d['P']=d.Gross_Profit_EGP/1e6
g=d.groupby('Month'); P=g.P.sum(); D=g.Discount_Pct.mean(); Y=P.groupby(P.index.year).sum().values
def weights(z,x=None):
    def go(p):
        e=run(p,z)[0]
        if x is None: return (e**2).sum()
        E=np.c_[tuple(run(p,q)[0] for q in x.T)]; b=np.linalg.lstsq(E,e,rcond=None)[0]; return ((e-E@b)**2).sum()
    return min((minimize(go,s,bounds=[(.001,.95),(.001,.3),(.001,.6)],method='L-BFGS-B') for s in([.3,.02,.05],[.7,.01,.1])),key=lambda r:r.fun).x
y=P[P.index>='2021'].values; X=D[D.index>='2021'].values[:,None]; a=fit(y); a['fit']=run(weights(y),y)[1]; r=fit(y,X); z=y-X@r['b']; r['fit']=run(weights(y,X),z)[1]+X@r['b']; b=float(r['b'][0])
nm=np.array([X[np.arange(71)%12==k].mean() for k in range(12)]); fu=np.array([nm[(71+j)%12] for j in range(12)]); zero=r['fc'].copy(); r['fc']=zero+b*fu
def holt(z,h):
    def go(p,out=0):
        A,G=p; l,t=z[0],z[1]-z[0]; f=[z[0]]; e=[]
        for v in z[1:]: q=l+t; f.append(q); e.append(v-q); l=q+A*(v-q); t+=A*G*(v-q)
        return (np.array(f),e,l,t) if out else sum(k*k for k in e)
    p=min((minimize(go,s,bounds=[(.001,.999)]*2) for s in([.5,.2],[.9,.1],[.9,.9])),key=lambda q:q.fun).x; f,e,l,t=go(p,1); s=np.sqrt(sum(k*k for k in e)/(len(e)-2)); A,G=p
    return f,np.array([l+(i+1)*t for i in range(h)]),np.array([s*np.sqrt(1+sum((A*(1+j*G))**2 for j in range(1,i+1))) for i in range(h)])
f,fc,sd=holt(Y,6); L=lambda v:np.round(np.asarray(v,float),3).tolist(); md=d.groupby(d.Month.dt.month).Discount_Pct
O=lambda y,q,y0:dict(y=L(y),fit=L(q['fit']),fc=L(q['fc']),sd=L(q['sd']),y0=y0)
top={'Revenue_EGP':1.0,'Category':.440,'Discount_Pct':.195,'List_Price_EGP':.045,'Units_Sold':.004}  # model_check.py, decision tree
o=dict(n=n,year=O(Y,dict(fit=f,fc=fc,sd=sd),2019),plain=O(y,a,2021),fac=O(y,r,2021),disc=L(X[:,0]),fu=L(fu),zero=L(zero),b=b,top=top,dsum=L(md.sum()),dmean=L(md.mean()),u26=L(allu['2026']/1000),p26=L(P['2026']),avg=float(d.Gross_Profit_EGP.mean()),lo=float(d.Gross_Profit_EGP.min()),hi=float(d.Gross_Profit_EGP.max()),q=L(d.Gross_Profit_EGP.quantile([.1,.9])),loss=int((d.P<0).sum()),mm=[float(D.min()),float(D.max())])
json.dump(o,open(HD/'va.json','w')); print({k:o[k] for k in('b','u26','p26','avg','lo','hi','q','loss','dsum','fu')}); print('year',Y.round(),fc.round(),(1.96*sd).round()); print('goal: max',zero.round(1),zero.mean())
