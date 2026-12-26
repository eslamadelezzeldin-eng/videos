"""Made-up but realistic retail company: monthly sales by branch, category and channel, Jan 2019 - Nov 2026."""
import csv,json,datetime as dt,numpy as np
from scipy.optimize import minimize
rng=np.random.default_rng(2026); M=95; ym=[(2019+i//12,i%12+1) for i in range(M)]
BR=[('Nasr City','Cairo',1.5,0),('Heliopolis','Cairo',1.15,0),('Maadi','Cairo',1.2,0),('Mohandessin','Giza',1.25,0),('6th of October','Giza',.95,0),('Smouha','Alexandria',1.1,0),('Mansoura','Delta',.85,0),('Tanta','Delta',.8,0),('Assiut','Upper Egypt',.6,0),('Hurghada','Red Sea',.5,26),('New Cairo','Cairo',1.1,44),('Aswan','Upper Egypt',.45,65)]
#   category: units/month, price 2019, cost share, seasonal amplitude, peak month, White Friday, Ramadan, online share, growth
CA=[('Air Conditioners',95,8200,.80,.85,7,.10,-.10,.10,.0045),('Refrigerators',85,7600,.81,.35,6,.15,.10,.10,.0025),('Washing Machines',90,6100,.80,.10,9,.18,.08,.12,.0028),('Televisions',130,5200,.84,.08,12,.45,.30,.22,.0030),('Mobile Phones',420,4300,.90,.07,12,.60,.10,.38,.0062),('Laptops',110,9800,.89,.28,9,.50,-.08,.34,.0055),('Water Heaters',60,2400,.76,.70,1,.12,-.05,.09,.0022),('Kitchen Appliances',310,950,.70,.06,5,.30,.55,.26,.0048)]
RAM=[(2019,5,6),(2020,4,24),(2021,4,13),(2022,4,2),(2023,3,23),(2024,3,11),(2025,3,1),(2026,2,18),(2027,2,8)]
rd={}
for r in RAM:
    for k in range(30): d=dt.date(*r)+dt.timedelta(k); rd[d.year,d.month]=rd.get((d.year,d.month),0)+1
ram=np.array([rd.get(k,0) for k in ym]); T0=np.array([14,15.5,19,23,27.5,30,31,31,28.5,25,20,15.5]); anom=rng.normal(0,1.4,M); disc=np.clip(6+rng.normal(0,2.6,M)+np.array([6*(m==11) for _,m in ym]),1,18); mk=np.clip(rng.normal(1,.27,M),.45,1.7)+np.array([.5*(m==11) for _,m in ym]); rain=np.array([max(0,round(rng.normal({12:5,1:6,2:5,3:3,11:3}.get(m,.3),1.3))) for _,m in ym])
infl=np.cumprod(1+np.array([.006 if y<2022 else .022 if y<2025 else .010 for y,_ in ym])); cov={15:.55,16:.35,17:.45,18:.75}; lev=np.cumsum(rng.normal(0,.008,M)); lev-=np.linspace(0,lev[-1],M)
rows=[]
for i,(y,m) in enumerate(ym):
    for b,(bn,rg,sz,op) in enumerate(BR):
        if i<op: continue
        ramp=min(1,.45+.09*(i-op)) if op else 1; tp=T0[m-1]+{'Aswan':6,'Assiut':3,'Hurghada':2,'Smouha':-2}.get(bn,0)+anom[i]+rng.normal(0,.3)
        for cn,u,p,cs,am,pk,wf,rm,on,g in CA:
            base=u*sz*np.exp(g*i+lev[i])*(1+am*np.cos(2*np.pi*(m-pk)/12))*(1+wf*(m==11))*(1+rm*ram[i]/30)*(1+.022*(disc[i]-6))*(1+.16*(mk[i]-1))*ramp
            if cn=='Air Conditioners': base*=1+.075*anom[i]
            if cn=='Water Heaters': base*=1-.06*anom[i]
            shr=on*(1+.008*i)
            for ch in('Store','Online'):
                f=(1-shr if ch=='Store' else shr)*(cov.get(i,1) if ch=='Store' else (1.9 if i in cov else 1)); q=max(0,int(round(base*f*np.exp(rng.normal(0,.07)))))
                if (y,m,bn,cn,ch)==(2023,8,'Nasr City','Laptops','Store'): q+=6500   # one-off tender
                pr=p*infl[i]*rng.normal(1,.012); d=round(float(np.clip(disc[i]+rng.normal(0,.6),0,25)),1); rev=q*pr*(1-d/100); cost=q*pr*cs*.985; mkt=.012*u*sz*p*infl[i]*mk[i]*(.5 if ch=='Online' else .5)*rng.normal(1,.04)
                rows.append([dt.date(y,m,1),rg,bn,cn,ch,q,round(pr),d,round(rev),round(cost),round(rev-cost),round(mkt),int(rng.binomial(q,.02)),round(tp,1),int(ram[i]),int(m==11),int(rain[i])])
H=['Month','Region','Branch','Category','Channel','Units_Sold','List_Price_EGP','Discount_Pct','Revenue_EGP','Cost_EGP','Gross_Profit_EGP','Marketing_EGP','Units_Returned','Avg_Temp_C','Ramadan_Days','White_Friday','Rainy_Days']
with open('NilaHome_Sales.csv','w',newline='') as f: w=csv.writer(f); w.writerow(H); w.writerows([[r[0].isoformat()]+r[1:] for r in rows])
ix=np.array([(r[0].year-2019)*12+r[0].month-1 for r in rows]); col=lambda n:np.array([r[H.index(n)] for r in rows],float); U=col('Units_Sold')
tot=lambda v,k=None:np.bincount(ix if k is None else ix[k],v if k is None else v[k],M); avg=lambda n:tot(col(n))/tot(np.ones(len(rows)))
def run(p,y):
    a,g,d=p; n=len(y); k=36; X=np.c_[np.ones(k),np.arange(k),np.array([[1.*(i%12==j)-(i%12==11) for j in range(11)] for i in range(k)])]; b=np.linalg.lstsq(X,y[:k],rcond=None)[0]; L=b[0]-b[1]; Tn=b[1]; s=list(np.r_[b[2:],-b[2:].sum()]); f=np.empty(n)
    for i in range(n): f[i]=L+Tn+s[i%12]; e=y[i]-f[i]; L+=Tn+a*e; Tn+=a*g*e; s[i%12]+=d*(1-a)*e
    return y-f,f,L,Tn,s
def fit(y,X=None,h=12):
    n=len(y)
    def reg(p): e=run(p,y)[0]; E=np.c_[tuple(run(p,x)[0] for x in X.T)]; return e,E,np.linalg.lstsq(E,e,rcond=None)[0]
    def go(p):
        if X is None: return (run(p,y)[0]**2).sum()
        e,E,b=reg(p); return ((e-E@b)**2).sum()
    r=min((minimize(go,s,bounds=[(.001,.95),(.001,.3),(.001,.6)],method='L-BFGS-B') for s in([.3,.02,.05],[.7,.01,.1])),key=lambda r:r.fun); p=r.x; b=t=None; z=y; k=3
    if X is not None: e,E,b=reg(p); s2=((e-E@b)**2).sum()/(n-3-len(b)); t=b/np.sqrt(np.diag(np.linalg.inv(E.T@E))*s2); z=y-X@b; k+=len(b)
    e,f,L,Tn,s=run(p,z); a,g,d=p; sig=np.sqrt((e**2).sum()/(n-k)); psi=[a*(1+j*g)+(d*(1-a) if j%12==0 else 0) for j in range(1,12)]
    return dict(fc=np.array([L+(j+1)*Tn+s[(n+j)%12] for j in range(h)]),sd=np.array([sig*np.sqrt(1+sum(q*q for q in psi[:j])) for j in range(h)]),rmse=np.sqrt((e**2).mean()),b=b,t=t)
if __name__=='__main__':
    y=tot(U); bulk=(U>5000); yc=tot(np.where(bulk,0,U)); S=24; out={}   # S: Jan 2021
    sh=lambda n,r:print(n,'rmse',round(r['rmse']),'next Jul',r['fc'][7].round(),'+-',(1.96*r['sd'][7]).round(),'12m',r['fc'].sum().round(),'t',None if r['t'] is None else r['t'].round(1))
    A=fit(y); sh('raw',A); B=fit(y[S:]); sh('2021+',B); C=fit(yc[S:]); sh('no tender',C)
    F=['Ramadan_Days','Discount_Pct','Avg_Temp_C','Rainy_Days']; X=np.c_[tuple(avg(n) for n in F)+(tot(col('Marketing_EGP'))/1e6,)]; nm=np.array([X[S:][np.arange(M-S)%12==k].mean(0) for k in range(12)]); D=fit(yc[S:],X[S:]); sh('all factors',D)
    # next 12 months of the factors: Ramadan is known, the others at their usual month value (marketing: last 12 months)
    fut=np.array([nm[(M-S+j)%12] for j in range(12)]); fut[:,0]=[rd.get((2026+(11+j)//12,(11+j)%12+1),0) for j in range(12)]; fut[:,4]=X[-12:,4]; D['fc']=D['fc']+fut@D['b']; sh('factors, future set',D); print(dict(zip(F+['Marketing_M'],D['b'].round(1))),'Ramadan future',fut[:,0])
    tr,te=yc[S:-12],yc[-12:]; W=fit(tr); q=lambda f:(np.sqrt(((te-f)**2).mean()),np.abs(te/f-1).mean()*0+np.abs((te-f)/te).mean()*100); acc={'Naive':q(np.full(12,tr[-1])),'Seasonal naive':q(tr[-12:]),'Mean':q(np.full(12,tr.mean())),'Winters':q(W['fc'])}; print({k:(round(v[0]),round(v[1],1)) for k,v in acc.items()})
    cat={}
    for c in CA: k=np.array([r[3]==c[0] for r in rows]); v=np.where(bulk,0,U); z=tot(v,k)[S:]; r=fit(z); cat[c[0]]=(z[-12:].sum(),r['fc'].sum(),int(np.argmax(r['fc'])),r['fc'].max()); print(c[0],[round(float(q)) for q in cat[c[0]]])
    rev=tot(np.where(bulk,0,col('Revenue_EGP')))/1e6; R=fit(rev[S:]); sh('revenue M',R)
    print(len(rows),y.round().astype(int).tolist()); st=lambda r:{k:(None if v is None else np.asarray(v).tolist()) for k,v in r.items()}
    json.dump(dict(n=len(rows),raw=st(A),cut=st(B),clean=st(C),fac=st(D),names=F+['Marketing_EGP'],acc={k:[float(x) for x in v] for k,v in acc.items()},cat={k:[float(x) for x in v] for k,v in cat.items()},rev=st(R),last12=float(yc[-12:].sum())),open('answers.json','w'))
