"""NilaHome_2024_2026.xlsx: guide, data, monthly totals (formulas + chart), explanation map, dictionary."""
import csv,json,datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.chart import LineChart,Reference
from openpyxl.utils import get_column_letter as CL
A=json.load(open('answers_2024.json')); R=list(csv.reader(open('NilaHome_2024_2026.csv'))); H,D=R[0],R[1:]; N=len(D)+1; U,V,P=A['Units_Sold'],A['Revenue_EGP'],A['Gross_Profit_EGP']; PF=A['pfac']; b=PF['b'][0]; J=6
wb=Workbook(); F=lambda **k:Font(name='Arial',size=k.pop('size',11),**k); HF=PatternFill('solid',fgColor='1F3A5F'); thin=Border(bottom=Side(style='thin',color='D3D9E2')); AR=Alignment(wrap_text=True,vertical='top',horizontal='right',readingOrder=2)
def head(s,r,v):
    for i,x in enumerate(v,1): c=s.cell(r,i,x); c.font=F(bold=True,color='FFFFFF'); c.fill=HF; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
def page(name,title,widths,h,rows,note=None):
    s=wb.create_sheet(name); s.sheet_view.rightToLeft=True; s.sheet_view.showGridLines=False; s['A1']=title; s['A1'].font=F(size=16,bold=True,color='1F3A5F'); s['A1'].alignment=Alignment(horizontal='right',readingOrder=2)
    if note: s['A2']=note; s['A2'].font=F(italic=True,color='B45309'); s['A2'].alignment=Alignment(horizontal='right',readingOrder=2)
    for i,w in enumerate(widths,1): s.column_dimensions[CL(i)].width=w
    r=4; head(s,r,h)
    for q in rows:
        r+=1
        for i,x in enumerate(q,1): c=s.cell(r,i,x); c.font=F(bold=i==1); c.alignment=AR; c.border=thin
        s.row_dimensions[r].height=8+16*max(-(-len(str(x))//max(1,int(widths[i]*.95))) for i,x in enumerate(q))
    s.freeze_panes='A5'; return s
n=lambda v:f'{round(v):,}'; rg=lambda q,j,z=1.96:(q['fc'][j]-z*q['sd'][j],q['fc'][j]+z*q['sd'][j]); w=lambda q,j=J:1.96*q['sd'][j]
wb.remove(wb.active); L=A['log']
page('Start_Here','NilaHome: داتا الشرح 2024 - 2026',[24,100],['البند','التفاصيل'],[
('الشركة','NilaHome، سلسلة أجهزة منزلية في مصر. الشركة متخيلة والأرقام كلها مصنوعة للشرح.'),
('الفترة','من يناير 2024 لديسمبر 2026. يعني 36 شهر كاملين، 3 سنين من غير شهر ناقص.'),
('الحجم',f"{A['n']:,} صف: 36 شهر × 12 فرع × 8 أقسام × قناتين (Store و Online)."),
('ارفع أنهي ملف؟','NilaHome_2024_2026.csv على SAS Visual Analytics. لو هترفع الإكسل، اختار شيت Sales_Data بس.'),
('أول إعداد','Month يبقى تاريخ بفورمات MMMYYYY.'),
('تاني إعداد','غيّر Aggregation لـ Average في: List_Price_EGP و Discount_Pct و Avg_Temp_C و Ramadan_Days و White_Friday و Rainy_Days. سيب الباقي Sum.'),
('فلتر الـ Outliers','Units_Sold أقل من 3,000. الفلتر ده بيشيل الـ 3 صفوف الشاذة بس، لأن أكبر صف عادي أقل من 1,000.'),
('تشرح منين؟','شيت Explain_Map: كل فكرة، تعملها إزاي على SAS، وهيطلعلك إيه.')])
d0=[('+6,500 لابتوب','مناقصة لشركة، مرة واحدة'),('الرقم مضروب في 10','غلطة كتابة: صفر زيادة'),('+6,800 تكييف','تجهيز فندق جديد، مرة واحدة')]
def mon(q): return dt.date(q[0],q[1],1)
s=page('Outliers','واحد شاذ في كل سنة',[14,18,22,14,16,16,34],['Month','Branch','Category','Channel','المفروض','المكتوب','السبب'],[(mon(q),q[2],q[3],q[4],q[5],q[6],f'{a}. {c}') for q,(a,c) in zip(L,d0)],'الأسباب دي للشرح، ومش مكتوبة في الداتا. خلي اللي بيتفرج يدور عليها الأول.')
for r in range(5,8): s.cell(r,1).number_format='mmm yyyy'; [setattr(s.cell(r,c),'number_format','#,##0') for c in(5,6)]
p0,p1=rg(P['clean'],J); q0,q1=rg(P['clean'],J,2.576); u0,u1=rg(U['clean'],J); ac=A['acc']; t=dict(zip(A['names'],A['ufac']['t'])); c=A['cat']; av=sum(PF['fc2'])/12; mx=sum(PF['fc'])/12; need=(60-av)/b
page('Explain_Map','خريطة الشرح: كل فكرة وتطلعها منين',[25,60,76],['الفكرة','تعملها إزاي على SAS','هيطلعلك إيه'],[
('Trend','Time series plot: Month مع Units_Sold أو Revenue_EGP.','خط طالع من سنة لسنة بشكل منتظم.'),
('Seasonality','نفس الرسمة، وقارن نفس الشهر في الـ 3 سنين.','نوفمبر أعلى شهر كل سنة، والصيف أعلى من الشتا (بعد شيل الشاذ).'),
('Outliers','نفس الرسمة من غير فلتر. دور على شهر عالي ملوش تكرار.','3 قمم غريبة: أغسطس 2024، ويونيو 2025، وسبتمبر 2026. الفرق عن نوفمبر: نوفمبر بيتكرر، ودول لأ.'),
('تأثير الـ Outlier','Forecasting لـ Revenue_EGP، horizon = 12. مرة من غير فلتر ومرة بفلتر Units_Sold أقل من 3,000.',f"المدى حوالين يوليو 2027 يضيق من ±{w(V['raw']):.0f} مليون لـ ±{w(V['clean']):.0f} مليون."),
('التوقع بالسنة','حط Month بفورمات Year في Time axis.','3 نقط بس. قليلة جدًا على أي توقع، فمتعتمدش عليه.'),
('التوقع بالشهر','Month بفورمات MMMYYYY، مع الفلتر، horizon = 12.',f"36 نقطة. يوليو 2027: حوالي {n(U['clean']['fc'][J])} وحدة (من {n(u0)} لـ {n(u1)})، و{V['clean']['fc'][J]:.0f} مليون إيراد، و{P['clean']['fc'][J]:.0f} مليون ربح."),
('Confidence interval','في توقع الربح، غيّر من 95% لـ 99%.',f'مدى يوليو يوسع من {p0:.0f} - {p1:.0f} مليون، لـ {q0:.0f} - {q1:.0f} مليون.'),
('موسم الخصم','Bar chart: Month_Name مع Discount_Pct (Average).',f"نوفمبر {A['novavg']:.1f}% والشهر العادي حوالي 5%. وفي عرض زيادة حوالي 10% مرة في السنة: مايو 2024، وأغسطس 2025، ويناير 2026."),
('غلطة Sum','نفس الرسمة بس Discount_Pct بـ Sum.',f"نوفمبر يطلع {n(A['novsum'])}%! النسب متتجمعش، لازم Average."),
('بيع كتير وربح قليل','ارسم Units_Sold و Gross_Profit_EGP بالشهور.','نوفمبر أعلى شهر بيع، وفي نفس الوقت أقل شهر ربح في كل سنة. السبب الخصم.'),
('Automated explanation','صفحة جديدة، Response = Gross_Profit_EGP.','أهم 3 على SAS: Revenue_EGP و Cost_EGP و Units_Sold. الخصم بيطلع ضعيف هنا، لأن التحليل بيقارن صف بصف، وحجم الفرع والقسم بيغطي عليه. أثر الخصم بيبان لما تجمع بالشهر.'),
('Underlying factors','توقع Gross_Profit_EGP بالفلتر، وحط Discount_Pct في Underlying factors.',f"المدى يضيق من ±{w(P['clean']):.1f} لـ ±{w(PF):.1f} مليون. كل نقطة خصم بتاكل حوالي {-b:.1f} مليون ربح في الشهر."),
('عامل ينفع وعامل لأ','توقع Units_Sold، وحط Discount_Pct و Marketing_EGP و Ramadan_Days و Avg_Temp_C و Rainy_Days.',f"التسويق والخصم ورمضان بيساعدوا (t = {t['Marketing_M']:.1f} و {t['Discount_Pct']:.1f} و {t['Ramadan_Days']:.1f}). الحرارة والمطر لأ (t = {t['Avg_Temp_C']:.1f} و {t['Rainy_Days']:.1f})."),
('Scenario analysis','What if على توقع الربح: Adjust، Add value to all، اكتب -3.',f"الربح يزيد حوالي {-3*b:.1f} مليون في الشهر، يعني حوالي {-36*b:.0f} مليون في السنة."),
('Goal seeking: هدف ينفع','What if، الهدف 60,000,000 كل شهر، و Bounds للخصم من 0.',f"المتوسط من غير تغيير {av:.0f} مليون. عشان المتوسط يبقى 60 لازم الخصم يقل حوالي {-need:.1f} نقطة. نوفمبر هيحتاج أكتر من كده بكتير."),
('Goal seeking: هدف مش واقعي','نفس الخطوات بهدف 90,000,000.',f"مش هينفع. حتى لو الخصم صفر، المتوسط يوصل حوالي {mx:.0f} مليون بس."),
('Drop-down list','فلتر على Category، وقارن Air Conditioners بـ Water Heaters.','التكييف قمته يوليو، والسخانات أعلاها في نوفمبر والشتا. الإجمالي بيخبي الفرق ده.'),
('موسم بيتحرك (رمضان)','Kitchen Appliances بالشهور، ومعاها Ramadan_Days.','غير نوفمبر، القمة مارس 2024 ومارس 2025، وبتبدأ من فبراير في 2026، عشان رمضان بيتقدم كل سنة.'),
('اختبار التوقع','خبي 2026، واتوقعها من 2024 و 2025، وقارن بالحقيقي.',f"خطأ الموديل حوالي {ac['winters']:.1f}%. تكرار السنة اللي فاتت {ac['seasonal']:.1f}%، وتكرار آخر شهر {ac['naive']:.1f}%."),
],'الأرقام محسوبة بموديل Winters (Additive) في Python، مش على SAS. ممكن SAS يختار موديل تاني ويطلع رقم قريب. وكلها بعد فلتر الـ Outliers إلا لو مكتوب غير كده.')
DD={'Month':('أول يوم في الشهر','-'),'Month_Name':('اسم الشهر من غير السنة، بالترتيب. تستخدمه في رسمة الخصم','-'),'Region':('المنطقة','-'),'Branch':('الفرع. الـ 12 فرع شغالين طول الفترة','-'),'Category':('قسم المنتجات','-'),'Channel':('Store أو Online','-'),'Units_Sold':('المبيعات بالوحدة','Sum'),'List_Price_EGP':('السعر قبل الخصم بالجنيه','Average'),'Discount_Pct':('نسبة الخصم. 5.5 يعني 5.5%','Average'),'Revenue_EGP':('الإيراد بعد الخصم','Sum'),'Cost_EGP':('تكلفة البضاعة','Sum'),'Gross_Profit_EGP':('الإيراد ناقص التكلفة','Sum'),'Marketing_EGP':('مصاريف التسويق','Sum'),'Units_Returned':('المرتجعات','Sum'),'Avg_Temp_C':('متوسط حرارة الشهر','Average'),'Ramadan_Days':('عدد أيام رمضان في الشهر (تقريبي بيوم)','Average'),'White_Friday':('1 في نوفمبر، و0 في الباقي','Average'),'Rainy_Days':('أيام المطر','Average')}
page('Data_Dictionary','معنى كل عمود',[24,70,18],['العمود','المعنى','Aggregation'],[(h,)+DD[h] for h in H])
s=wb.create_sheet('Sales_Data'); head(s,1,H); f10=F(size=10); txt={'Month_Name','Region','Branch','Category','Channel'}
for r,q in enumerate(D,2):
    for i,x in enumerate(q):
        h=H[i]; v=dt.date.fromisoformat(x) if i==0 else x if h in txt else float(x) if '.' in x else int(x); k=s.cell(r,i+1,v); k.font=f10
        if i==0: k.number_format='mmm yyyy'
        elif h not in txt: k.number_format='0.0' if h in('Discount_Pct','Avg_Temp_C') else '#,##0'
for i in range(1,len(H)+1): s.column_dimensions[CL(i)].width=18
s.freeze_panes='B2'; s.auto_filter.ref=f'A1:{CL(len(H))}{N}'; s.row_dimensions[1].height=22
s=wb.create_sheet('Monthly_Totals'); hh=['Month','Units_Sold','Units (no outlier)','Revenue_EGP','Gross_Profit_EGP','Avg Discount %','Revenue vs last year']; head(s,1,hh); col=lambda h:f"Sales_Data!${CL(H.index(h)+1)}$2:${CL(H.index(h)+1)}${N}"
for i in range(36):
    r=i+2; s.cell(r,1,dt.date(2024+i//12,i%12+1,1)).number_format='mmm yyyy'; S=lambda h,x='':f"=SUMIFS({col(h)},{col('Month')},$A{r}{x})"
    for c_,f in((2,S('Units_Sold')),(3,S('Units_Sold',f',{col("Units_Sold")},"<3000"')),(4,S('Revenue_EGP')),(5,S('Gross_Profit_EGP'))): s.cell(r,c_,f).number_format='#,##0'
    s.cell(r,6,f"=AVERAGEIFS({col('Discount_Pct')},{col('Month')},$A{r})").number_format='0.0'
    if i>11: s.cell(r,7,f'=D{r}/D{r-12}-1').number_format='0.0%'
    for q in range(1,8): s.cell(r,q).font=F(size=10)
for i in range(1,8): s.column_dimensions[CL(i)].width=21
s.freeze_panes='B2'; s.row_dimensions[1].height=22
for k,(tt,cols,an) in enumerate((('Units sold per month: with and without outliers',(2,3),'I2'),('Revenue and gross profit per month (EGP)',(4,5),'I27'))):
    ch=LineChart(); ch.title=tt
    for q in cols: ch.add_data(Reference(s,min_col=q,min_row=1,max_row=37),titles_from_data=True)
    ch.set_categories(Reference(s,min_col=1,min_row=2,max_row=37)); ch.width=28; ch.height=11.5; ch.legend.position='b'; ch.legend.overlay=False; ch.title.overlay=False; ch.roundedCorners=False; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.x_axis.number_format='mmm yyyy'; ch.x_axis.tickLblSkip=3; ch.y_axis.number_format='#,##0'
    for z,cl in zip(ch.series,('E0355B','1F77C9')): z.graphicalProperties.line.solidFill=cl; z.graphicalProperties.line.width=25000; z.smooth=False
    s.add_chart(ch,an)
wb.save('NilaHome_2024_2026.xlsx')
