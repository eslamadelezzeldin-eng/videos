import sys,os,tempfile,numpy as np,pandas as pd
sys.path.insert(0,'/home/user/videos/forecasting_practice'); os.chdir(tempfile.mkdtemp())
from make_data import fit,run
d=pd.read_csv('/home/user/videos/forecasting_practice/NilaHome_Sales.csv',parse_dates=['Month']); d['P']=d.Gross_Profit_EGP
d=d[d.Units_Sold<=5000]; m=d.groupby('Month').agg(P=('P','sum'),R=('Revenue_EGP','sum'),U=('Units_Sold','sum'),disc=('Discount_Pct','mean'),mk=('Marketing_EGP','sum'),T=('Avg_Temp_C','mean'),ram=('Ramadan_Days','mean')); m['P']/=1e6; m['mk']/=1e6
print(m.groupby(m.index.year)[['P','R']].sum().round(1)); print((m.P).round(1).tolist()); print(m.disc.round(1).tolist())
print(d.P.describe().round(0), d.P.quantile([.1,.9]))
print('disc by cat sum',d.groupby('Category').Discount_Pct.agg(['sum','mean']).round(1)); print('margin by disc bin',d.groupby(pd.cut(d.Discount_Pct,[-1,4,7,10,15,30])).apply(lambda g:round(g.P.sum()/g.Revenue_EGP.sum()*100,1)))
q=d[d.Month>='2021-01-01']; mm=m[m.index>='2021-01-01']; y=mm.P.values
def show(n,r): print(n,'t',None if r['t'] is None else r['t'].round(1),'b',None if r['b'] is None else r['b'].round(3),'rmse',round(r['rmse'],2),'fc',r['fc'].round(1),'+-',(1.96*r['sd']).round(1))
show('plain',fit(y))
for c in(['disc'],['disc','mk'],['disc','mk','ram'],['disc','mk','ram','T']): X=mm[c].values.astype(float); r=fit(y,X); show(c,r)
print('=====')
X=mm[['disc']].values.astype(float); r=fit(y,X); nm=np.array([X[np.arange(len(y))%12==k].mean() for k in range(12)]); fu=np.array([nm[(len(y)+j)%12] for j in range(12)]); b=r['b'][0]; pl=fit(y)
f=r['fc']+b*fu; L=['Dec','Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov']
for j in range(12): print(L[j],'plain',pl['fc'][j].round(1),'+-',(1.96*pl['sd'][j]).round(1),'disc',fu[j].round(1),'fac',f[j].round(1),'+-',(1.96*r['sd'][j]).round(1),'zero',r['fc'][j].round(1),'-3pt',(f[j]-3*b).round(1))
print('b',b,'sum plain',pl['fc'].sum(),'fac',f.sum(),'zero',r['fc'].sum(),'last12',y[-12:].sum(),'avg disc',fu.mean(),'mean fac',f.mean(),'zero mean',r['fc'].mean())
print('t with units ctrl'); 
from scipy.optimize import minimize
def holt(z,h):
    def go(p,out=False):
        a,g=p; l,t=z[0],z[1]-z[0]; e=[]
        for v in z[1:]: q=l+t; er=v-q; e.append(er); l=q+a*er; t+=a*g*er
        return (e,l,t) if out else sum(k*k for k in e)
    p=min((minimize(go,s,bounds=[(.001,.999)]*2) for s in([.5,.2],[.9,.1],[.9,.9])),key=lambda r:r.fun).x; e,l,t=go(p,True); s=np.sqrt(sum(k*k for k in e)/(len(e)-2)); a,g=p
    return p,np.array([l+(i+1)*t for i in range(h)]),np.array([s*np.sqrt(1+sum((a*(1+j*g))**2 for j in range(1,i+1))) for i in range(h)])
Y=m.groupby(m.index.year).P.sum().values
for n,z in(('8y',Y),('7y full',Y[:-1])): p,fc,sd=holt(z,6); print(n,p.round(2),fc.round(0),(1.96*sd).round(0))
Q=m.groupby(pd.PeriodIndex(m.index,freq='Q')).P.sum(); print('quarters',len(Q),Q.round(0).tolist())
from sklearn.tree import DecisionTreeRegressor
Z=d.copy(); num=['Units_Sold','List_Price_EGP','Discount_Pct','Revenue_EGP','Cost_EGP','Marketing_EGP','Units_Returned','Avg_Temp_C','Ramadan_Days','White_Friday','Rainy_Days']; A=Z[num].copy()
for c in('Region','Branch','Category','Channel'): A[c]=Z[c].map(Z.groupby(c).P.mean())
for drop in([],['Cost_EGP'],['Cost_EGP','Revenue_EGP']):
    B=A.drop(columns=drop); t=DecisionTreeRegressor(max_depth=7,min_samples_leaf=40,random_state=0).fit(B,Z.P); im=pd.Series(t.feature_importances_,B.columns).sort_values(ascending=False); print(drop,(im/im.iloc[0]).head(6).round(3).to_dict(),'R2',round(t.score(B,Z.P),2))
one={c:DecisionTreeRegressor(max_depth=5,min_samples_leaf=40).fit(A[[c]],Z.P).score(A[[c]],Z.P) for c in A}; print('one at a time',{k:round(v,3) for k,v in sorted(one.items(),key=lambda q:-q[1])})
s=d[(d.P<0)]; print('loss rows',len(s),'high-disc loss share',{k:round((d[d.Discount_Pct>k].P<0).mean(),2) for k in(5,8,10,12,15)}); print('outlier rows',d.P.min(),d.P.max())
g=d.groupby(d.Month.dt.month).Discount_Pct.agg(['sum','mean']); print('disc by calendar month',g.round(1).to_dict('index')); print('min profit month each year',{k:(v.P.idxmin().month) for k,v in m.groupby(m.index.year)}); print('jul 99%',2.576*pl['sd'][7]); print('mean P by calendar month',m[m.index>='2021'].P.groupby(m[m.index>='2021'].index.month).mean().round(1).to_dict())
