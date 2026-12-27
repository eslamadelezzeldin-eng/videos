"""Every number said or shown in the episode, from NilaHome_2024_2026.csv (3 outlier rows removed) -> facts.json"""
import pandas as pd,json
from pathlib import Path
H=Path(__file__).parent; r=pd.read_csv(H/'../../forecasting_practice/NilaHome_2024_2026.csv'); d=r[r.Units_Sold<3000]
m=d.groupby('Month')[['Units_Sold','Gross_Profit_EGP','Cost_EGP','Revenue_EGP']].sum(); y=m[m.index.str.startswith('2026')]
D=d[d.Month=='2026-11-01']; O=d[d.Month=='2026-10-01']; k=lambda q:q.groupby('Category')[['Units_Sold','Gross_Profit_EGP','Cost_EGP']].sum()
n,o=k(D),k(O); uc=(n.Cost_EGP/n.Units_Sold)/(o.Cost_EGP/o.Units_Sold)-1
f=dict(rows=len(r),units=y.Units_Sold.tolist(),profit=(y.Gross_Profit_EGP/1e6).round(2).tolist(),du=round(100*(y.Units_Sold.iloc[10]/y.Units_Sold.iloc[9]-1),1),dp=round(100*(y.Gross_Profit_EGP.iloc[10]/y.Gross_Profit_EGP.iloc[9]-1),1),disc=[round(O.Discount_Pct.mean(),1),round(D.Discount_Pct.mean(),1)],unitcost={a:round(100*b,1) for a,b in uc.items()},cat={c:[int(o.Units_Sold[c]),int(n.Units_Sold[c]),round(o.Gross_Profit_EGP[c]/1e6,1),round(n.Gross_Profit_EGP[c]/1e6,1)] for c in n.index})
assert m.Units_Sold.idxmax()=='2026-11-01' and y.Gross_Profit_EGP.idxmin()=='2026-11-01'
print(json.dumps(f,indent=0)); print(r[r.Units_Sold==4490].T); json.dump(f,open(H/'facts.json','w'))
