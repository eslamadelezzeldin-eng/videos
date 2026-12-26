"""NilaHome_Data_Table.xlsx: one sheet, one Excel table, made from NilaHome_2024_2026.csv"""
import csv,datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter as CL
from openpyxl.worksheet.table import Table,TableStyleInfo
R=list(csv.reader(open('NilaHome_2024_2026.csv'))); H=R[0]; T={'Month_Name','Region','Branch','Category','Channel'}
wb=Workbook(); s=wb.active; s.title='Sales_Data'; s.append(H)
for q in R[1:]: s.append([dt.date.fromisoformat(x) if h=='Month' else x if h in T else float(x) if '.' in x else int(x) for h,x in zip(H,q)])
f,fb=Font(name='Arial',size=10),Font(name='Arial',size=10,bold=True,color='FFFFFF')
for r in s.iter_rows():
    for h,c in zip(H,r):
        c.font=fb if c.row==1 else f
        if c.row>1 and h not in T: c.number_format='mmm yyyy' if h=='Month' else '0.0' if h in('Discount_Pct','Avg_Temp_C') else '#,##0'
for i,h in enumerate(H,1): s.column_dimensions[CL(i)].width=max(len(h)+5,19 if h=='Category' else 14)
t=Table(displayName='NilaHome_Sales',ref=f'A1:{CL(len(H))}{len(R)}'); t.tableStyleInfo=TableStyleInfo(name='TableStyleMedium2',showRowStripes=True); s.add_table(t); s.freeze_panes='B2'
wb.save('NilaHome_Data_Table.xlsx')
