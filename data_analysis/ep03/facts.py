"""Every NilaHome number said in episode 3 (3 outlier rows removed) -> facts.json"""
import pandas as pd,json
from pathlib import Path
H=Path(__file__).parent; r=pd.read_csv(H/'../../forecasting_practice/NilaHome_2024_2026.csv'); d=r[r.Units_Sold<3000]
n=d.Branch.nunique(); ch=(100*d.groupby('Channel').Units_Sold.sum()/d.Units_Sold.sum()).round(1); a=d[d.Category=='Air Conditioners']
f=dict(branches=n,avg_branch_no=(n+1)/2,ac_dec=int(a[a.Month=='2026-12-01'].Units_Sold.sum()),temp_jul=round(float(a[a.Month=='2026-07-01'].Avg_Temp_C.mean()),1),channel=ch.to_dict(),stars_mean=(50*5+50*1)/100)
json.dump(f,open(H/'facts.json','w')); print(f)
