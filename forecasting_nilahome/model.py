"""Monthly curves and forecasts for the SAS screens of the NilaHome film -> va.json (same data and same model as forecasting_practice)."""
import json,os,sys,tempfile,numpy as np
from pathlib import Path
HD=Path(__file__).resolve().parent; sys.path.insert(0,str(HD.parent/'forecasting_practice')); os.chdir(tempfile.mkdtemp())
from make_data import *
yr=tot(U); bulk=U>5000; V=np.where(bulk,0,U); yc=tot(V); S=24; R1=lambda v:np.round(np.asarray(v,float)/1000,3).tolist()
F=['Ramadan_Days','Discount_Pct','Avg_Temp_C','Rainy_Days']; X=np.c_[tuple(avg(n) for n in F)+(tot(col('Marketing_EGP'))/1e6,)]
nm=np.array([X[S:][np.arange(M-S)%12==k].mean(0) for k in range(12)]); fut=np.array([nm[(M-S+j)%12] for j in range(12)]); fut[:,0]=[rd.get((2026+(11+j)//12,(11+j)%12+1),0) for j in range(12)]; fut[:,4]=X[-12:,4]
sd1=lambda r,z,x=None:np.sqrt(1)
def full(z,x=None):
    r=fit(z,x); a=make_p(z,x); base=z if x is None else z-x@r['b']; r['fit']=run(a,base)[1]+(0 if x is None else x@r['b']); return r
def make_p(z,x):   # the smoothing weights, found again exactly as fit() does
    def go(p):
        e=run(p,z)[0]
        if x is None: return (e**2).sum()
        E=np.c_[tuple(run(p,q)[0] for q in x.T)]; b=np.linalg.lstsq(E,e,rcond=None)[0]; return ((e-E@b)**2).sum()
    return min((minimize(go,s,bounds=[(.001,.95),(.001,.3),(.001,.6)],method='L-BFGS-B') for s in([.3,.02,.05],[.7,.01,.1])),key=lambda r:r.fun).x
def out(z,r,y0): return dict(y=R1(z),fit=R1(r['fit']),fc=R1(r['fc']),sd=R1(r['sd']),y0=y0)
o=dict(raw=out(yr,full(yr),2019),clean=out(yc[S:],full(yc[S:]),2021)); D=full(yc[S:],X[S:]); D['fc']=D['fc']+fut@D['b']; o['fac']=out(yc[S:],D,2021); o['b']=D['b'].tolist(); o['t']=D['t'].tolist()
CN=col  # names
cat=np.array([r[3] for r in rows]); sgn={}
for c in sorted(set(cat)):
    z=tot(V,cat==c)[S:]; r=full(z); o[c]=out(z,r,2021); sgn[c]=fit(z,X[S:]); print(c,'peak fc month',(11+int(np.argmax(r['fc'])))%12+1,'temp b,t',sgn[c]['b'][2].round(1),sgn[c]['t'][2].round(1),'rain t',sgn[c]['t'][3].round(1))
kz=tot(V,cat=='Kitchen Appliances'); o['kitchen']=R1(kz); o['ram']=X[:,0].tolist(); o['tempt']={c:float(sgn[c]['b'][2]) for c in sgn}
print('kitchen by year', [[int(v) for v in kz[12*k:12*k+12]] for k in range(8)]); print('ramadan',X[:,0].reshape(-1)[:95].tolist())
tr,te=yc[S:-12],yc[-12:]; W=fit(tr); WF=fit(tr,X[S:-12]); ff=WF['fc']+X[-12:]@WF['b']; mp=lambda f:float(np.abs((te-f)/te).mean()*100); o['test']=dict(tr=R1(tr),te=R1(te),sn=R1(tr[-12:]),w=R1(W['fc']),wf=R1(ff),mape=[mp(tr[-12:]),mp(W['fc']),mp(ff)]); print('mape',o['test']['mape'])
rev=tot(col('Revenue_EGP')); gp=tot(col('Gross_Profit_EGP')); o['margin']=(gp/rev*100).round(2).tolist(); print('last14 units',yc[-14:],'margin',(gp/rev*100)[-14:].round(1),'max month',int(np.argmax(yr)),M-1)
o['mk']=X[-12:,4].tolist(); o['fut']=fut.tolist(); print('future disc Jun-Aug',fut[6:9].round(2))
d=[r for r in rows if r[0].year==2026 and r[0].month>8]; o['head']=[[r[0].strftime('%d%b%Y').upper(),r[0].strftime('%b%Y').upper(),r[2],r[3],r[5],r[7],r[13]] for r in d[:60]]
ay=(2023-2019)*12+7; o['tender']=ay; o['aug']=float(yc[ay]/1000); o['n']=len(rows); o['test']['sd']=R1(W['sd']); print('raw max',yr.max(),'aug23',yr[ay],yc[ay]); print('jul',{k:(o[k]['fc'][7],1.96*o[k]['sd'][7]) for k in('raw','clean','fac')})
json.dump(o,open(HD/'va.json','w'))
