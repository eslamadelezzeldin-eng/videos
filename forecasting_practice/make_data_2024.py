"""NilaHome teaching data, Jan 2024 - Dec 2026: regular trend and seasons, November sale, one outlier a year. -> NilaHome_2024_2026.csv + answers_2024.json"""
import csv,json,datetime as dt,numpy as np
from scipy.optimize import minimize
rng=np.random.default_rng(11); M=36; ym=[(2024+i//12,i%12+1) for i in range(M)]; MN='Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
BR=[('Nasr City','Cairo',1.5),('Heliopolis','Cairo',1.15),('Maadi','Cairo',1.2),('New Cairo','Cairo',1.1),('Mohandessin','Giza',1.25),('6th of October','Giza',.95),('Smouha','Alexandria',1.1),('Mansoura','Delta',.85),('Tanta','Delta',.8),('Assiut','Upper Egypt',.6),('Aswan','Upper Egypt',.45),('Hurghada','Red Sea',.5)]
#   category: units/month, price Jan 2024, cost share, seasonal amplitude, peak month, White Friday, Ramadan, online share
CA=[('Air Conditioners',120,24000,.77,.80,7,.05,-.05,.12),('Refrigerators',100,21000,.78,.30,7,.10,.05,.12),('Washing Machines',105,17000,.78,.08,8,.12,.05,.15),('Televisions',160,14500,.80,.05,12,.30,.12,.27),('Mobile Phones',470,12500,.83,.04,12,.35,.05,.42),('Laptops',140,27000,.82,.22,9,.30,-.05,.38),('Water Heaters',75,6500,.75,.60,1,.08,0,.11),('Kitchen Appliances',380,2700,.70,.04,6,.20,.45,.32)]
rd={}
for r in [(2024,3,11),(2025,3,1),(2026,2,18),(2027,2,8)]:
    for k in range(30): d=dt.date(*r)+dt.timedelta(k); rd[d.year,d.month]=rd.get((d.year,d.month),0)+1
ram=np.array([rd.get(k,0) for k in ym]); T0=[14,15.5,18.5,23,27,30,31.5,31.3,29,25.5,20.5,15.8]; anom=rng.normal(0,.9,M)
# discount: about 5% in a usual month, one extra promotion a year in a different month, big sale every November
disc=5+rng.normal(0,.9,M); PROMO={(2024,5):10,(2025,8):10.5,(2026,1):10}; NOV={2024:15,2025:15.5,2026:16}
for i,k in enumerate(ym): disc[i]=PROMO.get(k,NOV[k[0]] if k[1]==11 else disc[i])
mk=np.clip(rng.normal(1,.16,M),.7,1.35)+np.array([.4*(m==11) for _,m in ym]); rain=np.array([max(0,round(rng.normal({12:5,1:6,2:5,3:3,11:3}.get(m,.3),1.3))) for _,m in ym]); wob=rng.normal(0,.013,M)
OUT={(2024,8,'Nasr City','Laptops','Store'):('add',6500),(2025,6,'Nasr City','Mobile Phones','Store'):('x10',0),(2026,9,'Hurghada','Air Conditioners','Store'):('add',6800)}
rows=[]; log=[]
for i,(y,m) in enumerate(ym):
    for bn,rg,sz in BR:
        tp=T0[m-1]+{'Aswan':6,'Assiut':3,'Hurghada':2,'Smouha':-2}.get(bn,0)+anom[i]+rng.normal(0,.3)
        for cn,u,p,cs,am,pk,wf,rm,on in CA:
            base=u*sz*(1+.0085*i)*np.exp(wob[i])*(1+am*np.cos(2*np.pi*(m-pk)/12))*(1+wf*(m==11))*(1+rm*ram[i]/30)*(1+.02*(disc[i]-5))*(1+.18*(mk[i]-1))
            base*=1+{'Air Conditioners':.05,'Water Heaters':-.04}.get(cn,0)*anom[i]
            for ch,s in(('Store',1-on),('Online',on)):
                q=max(1,int(round(base*s*np.exp(rng.normal(0,.05))))); o=OUT.get((y,m,bn,cn,ch)); q0=q
                if o: q=q*10 if o[0]=='x10' else q+o[1]; log.append([y,m,bn,cn,ch,q0,q])
                pr=round(p*1.006**i*rng.normal(1,.01)); d=round(float(np.clip(disc[i]+rng.normal(0,.5),0,25)),1); rev=round(q*pr*(1-d/100)); cost=round(q*pr*cs); mkt=.006*u*sz*p*1.006**i*mk[i]*rng.normal(1,.03)
                rows.append([dt.date(y,m,1),f'{m:02d}-{MN[m-1]}',rg,bn,cn,ch,q,pr,d,rev,cost,rev-cost,round(mkt),int(rng.binomial(q,.02)),round(tp,1),int(ram[i]),int(m==11),int(rain[i])])
H=['Month','Month_Name','Region','Branch','Category','Channel','Units_Sold','List_Price_EGP','Discount_Pct','Revenue_EGP','Cost_EGP','Gross_Profit_EGP','Marketing_EGP','Units_Returned','Avg_Temp_C','Ramadan_Days','White_Friday','Rainy_Days']
if __name__=='__main__':
    with open('NilaHome_2024_2026.csv','w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows([[r[0].isoformat()]+r[1:] for r in rows])
ix=np.array([(r[0].year-2024)*12+r[0].month-1 for r in rows]); col=lambda n:np.array([r[H.index(n)] for r in rows],float); U=col('Units_Sold'); bulk=U>3000
tot=lambda v,k=None:np.bincount(ix if k is None else ix[k],v if k is None else v[k],M); avg=lambda n:tot(col(n))/tot(np.ones(len(rows)))
def run(p,y):
    a,g,d=p; n=len(y); X=np.c_[np.ones(n),np.arange(n),np.array([[1.*(i%12==j)-(i%12==11) for j in range(11)] for i in range(n)])]; b=np.linalg.lstsq(X,y,rcond=None)[0]; L=b[0]-b[1]; Tn=b[1]; s=list(np.r_[b[2:],-b[2:].sum()]); f=np.empty(n)
    for i in range(n): f[i]=L+Tn+s[i%12]; e=y[i]-f[i]; L+=Tn+a*e; Tn+=a*g*e; s[i%12]+=d*(1-a)*e
    return y-f,f,L,Tn,s
def fit(y,X=None,h=12):
    n=len(y)
    def reg(p): e=run(p,y)[0]; E=np.c_[tuple(run(p,x)[0] for x in X.T)]; return e,E,np.linalg.lstsq(E,e,rcond=None)[0]
    def go(p):
        if X is None: return (run(p,y)[0]**2).sum()
        e,E,b=reg(p); return ((e-E@b)**2).sum()
    r=min((minimize(go,s,bounds=[(.001,.95),(.001,.3),(.001,.6)],method='L-BFGS-B') for s in([.3,.02,.05],[.7,.01,.1],[.05,.01,.01])),key=lambda r:r.fun); p=r.x; b=t=None; z=y; k=14
    if X is not None: e,E,b=reg(p); s2=((e-E@b)**2).sum()/(n-14-len(b)); t=b/np.sqrt(np.diag(np.linalg.inv(E.T@E))*s2); z=y-X@b; k+=len(b)
    e,f,L,Tn,s=run(p,z); a,g,d=p; sig=np.sqrt((e**2).sum()/(n-k)); psi=[a*(1+j*g)+(d*(1-a) if j%12==0 else 0) for j in range(1,12)]
    return dict(fc=np.array([L+(j+1)*Tn+s[(n+j)%12] for j in range(h)]),sd=np.array([sig*np.sqrt(1+sum(q*q for q in psi[:j])) for j in range(h)]),b=b,t=t)
if __name__=='__main__':
    st=lambda r:{k:(None if v is None else np.asarray(v).tolist()) for k,v in r.items()}; out=dict(n=len(rows),log=log); cl=lambda n:tot(np.where(bulk,0,col(n))); assert bulk.sum()==3
    print('outliers',log,'max normal row',U[~bulk].max())
    for n,k in(('Units_Sold',1e3),('Revenue_EGP',1e6),('Gross_Profit_EGP',1e6)): print(n,(tot(col(n))/k).round(1).tolist()); print('   clean',(cl(n)/k).round(1).tolist())
    print('disc',avg('Discount_Pct').round(1).tolist())
    for n,k in(('Units_Sold',1),('Revenue_EGP',1e6),('Gross_Profit_EGP',1e6)):
        a,b=fit(tot(col(n))/k),fit(cl(n)/k); out[n]=dict(raw=st(a),clean=st(b)); print(n,'raw Jul',a['fc'][6].round(1),'+-',(1.96*a['sd'][6]).round(1),'clean Jul',b['fc'][6].round(1),'+-',(1.96*b['sd'][6]).round(1),'12m',b['fc'].sum().round(1),'last12',(cl(n)[-12:].sum()/k).round(1))
    F=['Discount_Pct','Ramadan_Days','Avg_Temp_C','Rainy_Days']; X=np.c_[tuple(avg(n) for n in F)+(tot(col('Marketing_EGP'))/1e6,)]; y=cl('Units_Sold'); A=fit(y,X); names=F+['Marketing_M']; print('units factors',dict(zip(names,zip(A['b'].round(1),A['t'].round(1)))),'+-',1.96*A['sd'][6]); out['ufac']=st(A); out['names']=names
    p=cl('Gross_Profit_EGP')/1e6; Dp=X[:,:1]; B=fit(p,Dp); fu=np.array([Dp[j::12].mean() for j in range(12)]); fc=B['fc']+B['b'][0]*fu; print('profit|disc b',B['b'],'t',B['t'],'+-',1.96*B['sd'][6],'plain',fc.round(1),'avg',fc.mean(),'zero-disc avg',B['fc'].mean(),'max',B['fc'].max()); out['pfac']=dict(st(B),fu=fu.tolist(),fc2=fc.tolist())
    tr,te=y[:24],y[24:]; W=fit(tr); q=lambda f:float(np.abs((te-f)/te).mean()*100); acc=dict(naive=q(np.full(12,tr[-1])),seasonal=q(tr[-12:]),mean=q(np.full(12,tr.mean())),winters=q(W['fc'])); print(acc); out['acc']=acc
    cat={}
    for c in CA:
        k=np.array([r[4]==c[0] for r in rows])&~bulk; z=tot(U,k); r=fit(z); cat[c[0]]=[int(np.argmax(r['fc'])),float(r['fc'].max())]; print(c[0],z.astype(int).tolist())
    out['cat']=cat; out['last12']=float(y[-12:].sum()); dn=col('Discount_Pct'); nov=np.array([r[0].month==11 for r in rows]); out['novsum'],out['novavg']=float(dn[nov].sum()),float(dn[nov].mean()); print(out['novsum'],out['novavg']); json.dump(out,open('answers_2024.json','w'))
    from statsmodels.tsa.holtwinters import ExponentialSmoothing as ES
    print('statsmodels check: units Jul',ES(y,trend='add',seasonal='add',seasonal_periods=12).fit().forecast(12)[6].round())
    try:
        from sklearn.tree import DecisionTreeRegressor as T; N=['Units_Sold','List_Price_EGP','Discount_Pct','Revenue_EGP','Marketing_EGP','Units_Returned','Avg_Temp_C','Ramadan_Days','Rainy_Days']; P=col('Gross_Profit_EGP'); ci=np.array([[c[0] for c in CA].index(r[4]) for r in rows]); cm=np.array([P[(ci==k)&~bulk].mean() for k in range(8)])[ci]; Z=np.c_[tuple(col(n) for n in N)+(cm,)][~bulk]; g=T(max_depth=7,min_samples_leaf=30,random_state=0).fit(Z,P[~bulk]).feature_importances_; print(sorted(zip((g/g.max()).round(3),N+['Category']),reverse=True)[:6])
    except ImportError: pass
