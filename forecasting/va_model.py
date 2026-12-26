"""Hard Visual Analytics example. Builds a made-up daily data set (10 years x 6 branches) and
really computes the monthly forecasts shown in the film (additive Winters + outside factors)."""
import json,csv,datetime as dt,numpy as np
from scipy.optimize import minimize
rng=np.random.default_rng(45)
D0=dt.date(2017,1,1); days=[D0+dt.timedelta(i) for i in range((dt.date(2027,1,1)-D0).days)]; N=len(days)
BR=[('Nasr City','Cairo',1.25,1.0,0),('Maadi','Cairo',1.05,1.0,0),('Stanley','Alexandria',1.1,1.75,-3),('Miami','Alexandria',.8,1.7,-3),('Luxor','Upper Egypt',.55,.55,5),('Aswan','Upper Egypt',.45,.5,6)]
ym=np.array([(d.year-2017)*12+d.month-1 for d in days]); mo=np.array([d.month-1 for d in days]); doy=np.array([d.timetuple().tm_yday for d in days]); wd=np.array([d.weekday() for d in days])
extra=np.random.default_rng(7).normal(0,8,120); norm=np.array([14,15.5,19,23,27.5,30,31,31,28.5,25,20,15.5]); tan_m=rng.normal(0,1.3,120); ads_m=np.clip(8+rng.normal(0,2.6,120),2,14); mat_m=rng.integers(0,9,120)
lev=150+1.05*np.arange(120)+np.cumsum(rng.normal(0,1.5,120)); shock=np.zeros(120); shock[38:46]=[-55,-120,-135,-120,-95,-75,-45,-25]
seas=70*np.cos(2*np.pi*(doy-205)/365.25); rows=[]
for b,(nm,rg,sz,am,dtp) in enumerate(BR):
    tmp=norm[mo]+dtp+tan_m[ym]+rng.normal(0,1.6,N); ads=np.clip(np.round((ads_m[ym]*sz/5.2*1000/30.4+rng.normal(0,15,N))/5)*5,0,None).astype(int)
    s=sz*(lev[ym]+extra[ym]+shock[ym]+seas*am+9.0*tan_m[ym]+5.6*(ads_m[ym]-8)+np.where(np.isin(wd,(3,4)),26,-10.4))+rng.normal(0,11,N); s=np.clip(np.round(s),0,None).astype(int)
    for i,d in enumerate(days): rows.append([d,rg,nm,s[i],round(float(tmp[i]),1),int(ads[i]),1 if (d.day<=mat_m[ym[i]]) else 0])
rows.sort(key=lambda r:(r[0],r[2])); 
for r in rows:
    if r[0]==dt.date(2023,2,17) and r[2]=='Maadi': r[3]=14500      # the wedding: one wild day
with open('Ice_Cream_Sales.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['Date','Region','Branch','Sales','Temperature','Ads','Match_Day']); w.writerows([[r[0].isoformat()]+r[1:] for r in rows])
M=lambda r:(r[0].year-2017)*12+r[0].month-1; m=np.array([M(r) for r in rows]); S=np.array([r[3] for r in rows],float); T=np.array([r[4] for r in rows]); A=np.array([r[5] for r in rows],float); G=np.array([r[6] for r in rows],float); B=np.array([r[2] for r in rows]); RG=np.array([r[1] for r in rows])
tot=lambda v,k=slice(None):np.bincount(m[k],v[k],120)/1000
Y=tot(S); temp=np.bincount(m,T,120)/np.bincount(m,None,120); ads=tot(A); mat=tot(G)*1000/6
def run(p,y,kind='add'):
    a,g,d=p; n=len(y); k=min(n,36); X=np.c_[np.ones(k),np.arange(k),np.array([[1.*(i%12==j)-(i%12==11) for j in range(11)] for i in range(k)])]; b=np.linalg.lstsq(X,y[:k],rcond=None)[0]; L=b[0]-b[1]; Tn=b[1]; s=list(np.r_[b[2:],-b[2:].sum()]); f=np.empty(n)
    for i in range(n):
        f[i]=L+Tn+s[i%12]; e=y[i]-f[i]; L+=Tn+a*e; Tn+=a*g*e; s[i%12]+=d*(1-a)*e
    return y-f,f,L,Tn,s
def fit(y,X=None):
    n=len(y)
    def go(p):
        e=run(p,y)[0]
        if X is None: return (e**2).sum()
        E=np.c_[tuple(run(p,X[:,j])[0] for j in range(X.shape[1]))]; b=np.linalg.lstsq(E,e,rcond=None)[0]; return ((e-E@b)**2).sum()
    r=min((minimize(go,s,bounds=[(.001,.99),(.001,.3),(.001,.6)],method='L-BFGS-B') for s in([.3,.02,.05],[.7,.01,.1])),key=lambda r:r.fun); p=r.x; b=None; z=y; k=3
    if X is not None: e=run(p,y)[0]; E=np.c_[tuple(run(p,X[:,j])[0] for j in range(X.shape[1]))]; b=np.linalg.lstsq(E,e,rcond=None)[0]; se=np.sqrt(np.diag(np.linalg.inv(E.T@E))*((e-E@b)**2).sum()/(n-3-X.shape[1])); z=y-X@b; k+=X.shape[1]
    e,f,L,Tn,s=run(p,z); a,g,d=p; sig=np.sqrt((e**2).sum()/(n-k)); psi=[a*(1+j*g)+(d*(1-a) if j%12==0 else 0) for j in range(1,12)]
    fc=np.array([L+(h+1)*Tn+s[(n+h)%12] for h in range(12)]); sd=np.array([sig*np.sqrt(1+sum(q*q for q in psi[:h])) for h in range(12)])
    if X is not None: f=f+X@b
    return dict(p=p,b=b,t=None if b is None else b/se,fit=f,fc=fc,sd=sd,rmse=float(np.sqrt((e**2).mean())))
show=lambda n,r:print(n,'p',r['p'].round(3),'rmse',round(r['rmse'],2),'jul',r['fc'][6].round(1),(r['fc'][6]-1.96*r['sd'][6]).round(1),(r['fc'][6]+1.96*r['sd'][6]).round(1),'b',None if r['b'] is None else (r['b'].round(2),r['t'].round(1)))
if __name__=='__main__':
    o=dict(y=Y,temp=temp,ads=ads,mat=mat,rows=len(rows)); a=fit(Y); show('all',a); o['all']=a; Q=slice(48,120); c0=fit(Y[Q]); show('2021+',c0); o['cut']=c0; W=S>10000; y2=tot(np.where(W,0,S))[Q]; c=fit(y2); show('no wedding',c); o['clean']=c; o['y2']=y2; S=np.where(W,0,S)
    n12=np.array([temp[Q][np.arange(72)%12==k].mean() for k in range(12)]); X3=np.c_[temp[Q]-n12[np.arange(72)%12],ads[Q]-ads[Q].mean(),mat[Q]-mat[Q].mean()]; f3=fit(y2,X3); show('3 factors',f3); f=fit(y2,X3[:,:2]); show('2 factors',f); o['fac']=f; o['tn']=n12; o['adm']=ads[Q].mean()
    hot=f['fc'].copy(); hot[5:8]+=3*f['b'][0]; o['hot']=hot; o['x3']=f3['t']; o['adsmax']=ads[Q].max(); print('ads max',ads[Q].max().round(1),'aug temp',n12[5:8].round(1))
    for goal in(64,65,66,67): print('goal',goal,'ads from',ads[Q].mean().round(1),'to',(ads[Q].mean()+(goal-f['fc'][6])/f['b'][1]).round(1))
    for rg in('Cairo','Alexandria','Upper Egypt'): k=RG==rg; yy=np.bincount(m[k],S[k],120)[Q]/1000; r=fit(yy); show(rg,r); o[rg]=dict(y=yy,fit=r['fit'],fc=r['fc'],sd=r['sd'])
    day=np.array([(r[0]-D0).days for r in rows]); raw=np.array([r[3] for r in rows],float); o['daily']=np.bincount(day,raw,N)/1000; k=B=='Maadi'; o['maadi']=np.array([r[3] for r in rows if r[2]=='Maadi' and r[0].year==2023]); o['head']=[[r[0].isoformat()]+r[1:] for r in rows[-400:]]
    print(len(rows),'rows','hot jul',hot[6].round(1),'monthly',Y.round(0).astype(int).tolist())
    json.dump(o,open('va.json','w'),default=lambda v:v.item() if isinstance(v,np.integer) else np.round(v,3).tolist())
