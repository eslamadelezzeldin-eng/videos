"""Every NilaHome number said or shown in episode 2 (3 outlier rows removed) -> facts.json"""
import pandas as pd,json
from pathlib import Path
H=Path(__file__).parent; r=pd.read_csv(H/'../../forecasting_practice/NilaHome_2024_2026.csv'); d=r[r.Units_Sold<3000]
g=lambda c,m:d[(d.Category==c)&(d.Month==m)]
ppu=lambda c,m:g(c,m).Gross_Profit_EGP.sum()/g(c,m).Units_Sold.sum()
a=d[d.Category=='Air Conditioners'].groupby('Month').agg(u=('Units_Sold','sum'),t=('Avg_Temp_C','mean'),disc=('Discount_Pct','mean'),cost=('Cost_EGP','sum')); u=a.u
jan=[int(u[f'{y}-01-01']) for y in (2024,2025,2026)]; dec=[int(u[f'{y}-12-01']) for y in (2024,2025,2026)]
ratio=[jan[1]/dec[0],jan[2]/dec[1]]; est=[round(dec[2]*x) for x in ratio]; uc=a.cost['2026-12-01']/u['2026-12-01']
naive_growth=[round(jan[2]*x) for x in (jan[1]/jan[0],jan[2]/jan[1])]
f=dict(ppu={c:[round(ppu(c,'2026-10-01')),round(ppu(c,'2026-11-01'))] for c in ('Mobile Phones','Kitchen Appliances')},ac=u.tolist(),temp=a.t.round(1).tolist(),jul=int(u['2026-07-01']),dec=dec,jan=jan,drop=round(100*(dec[2]/u['2026-07-01']-1),1),disc=[round(a.disc['2026-07-01'],1),round(a.disc['2026-12-01'],1)],corr=round(a.u.corr(a.t),3),corr_noNov=round(a.u.drop([f'{y}-11-01' for y in (2024,2025,2026)]).corr(a.t.drop([f'{y}-11-01' for y in (2024,2025,2026)])),3),jan27_from_dec=est,jan27_from_growth=naive_growth,unit_cost=round(uc),extra_3000_vs_400_M=round(2600*uc/1e6,1))
json.dump(f,open(H/'facts.json','w')); print(json.dumps(f,indent=0))
