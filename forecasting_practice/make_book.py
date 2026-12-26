"""NilaHome_Forecasting_Practice.xlsx: guide, data, dictionary, monthly totals (formulas), exercises, answers."""
import json,csv,datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font,PatternFill,Alignment,Border,Side
from openpyxl.chart import LineChart,Reference
from openpyxl.utils import get_column_letter as CL
A=json.load(open('answers.json')); R=list(csv.reader(open('NilaHome_Sales.csv'))); H,D=R[0],R[1:]
wb=Workbook(); F=lambda **k:Font(name='Arial',size=k.pop('size',11),**k); HF=PatternFill('solid',fgColor='1F3A5F'); LT=PatternFill('solid',fgColor='EAF1FB'); thin=Border(bottom=Side(style='thin',color='D3D9E2')); W=Alignment(wrap_text=True,vertical='top',horizontal='right',readingOrder=2); WL=Alignment(wrap_text=True,vertical='top')
def head(s,r,v):
    for i,x in enumerate(v,1): c=s.cell(r,i,x); c.font=F(bold=True,color='FFFFFF'); c.fill=HF; c.alignment=Alignment(horizontal='center',vertical='center',wrap_text=True)
def ar(s,title,widths): s.sheet_view.rightToLeft=True; s.sheet_view.showGridLines=False; s['A1']=title; s['A1'].font=F(size=16,bold=True,color='1F3A5F'); s['A1'].alignment=Alignment(horizontal='right',readingOrder=2); [setattr(s.column_dimensions[CL(i)],'width',w) for i,w in enumerate(widths,1)]
def table(s,r,h,rows,left=()):
    head(s,r,h)
    for q in rows:
        r+=1
        for i,x in enumerate(q,1): c=s.cell(r,i,x); c.font=F(); c.alignment=WL if i in left else W; c.border=thin
        s.row_dimensions[r].height=max(20,15.5*max(-(-len(str(x))//max(1,int(s.column_dimensions[CL(i)].width*1.0))) for i,x in enumerate(q,1))+6)
    return r
n=lambda v:f'{round(v):,}'
s=wb.active; s.title='Start_Here'; ar(s,'NilaHome: تمرين Forecasting كامل',[30,95])
table(s,3,['البند','التفاصيل'],[
 ('الشركة','NilaHome، سلسلة أجهزة منزلية وإلكترونيات في مصر. الشركة متخيلة والأرقام كلها مصنوعة، بس بتتصرف زي سوق حقيقي.'),
 ('حجم الداتا',f"{A['n']:,} صف: 12 فرع × 8 أقسام × قناتين بيع (Store و Online)، شهر بشهر من يناير 2019 لنوفمبر 2026."),
 ('المطلوب','توقع مبيعات الـ 12 شهر الجايين، من ديسمبر 2026 لنوفمبر 2027.'),
 ('ارفع أنهي ملف؟','ارفع NilaHome_Sales.csv على SAS Visual Analytics. الملف ده هنا للشرح والأسئلة والمراجعة.'),
 ('إعداد مهم 1','خلي Month تاريخ بفورمات شهر وسنة (MMMYYYY).'),
 ('إعداد مهم 2','غيّر Aggregation لـ Average في: List_Price_EGP و Discount_Pct و Avg_Temp_C و Ramadan_Days و White_Friday و Rainy_Days. لو سبتها Sum هتطلع أرقام ملهاش معنى.'),
 ('إعداد مهم 3','سيب Sum في: Units_Sold و Revenue_EGP و Gross_Profit_EGP و Marketing_EGP.'),
 ('ابدأ منين','1) Exercises حل الأسئلة. 2) Monthly_Totals قارن أرقامك الشهرية. 3) Answers بص على الإجابات في الآخر.')])
s=wb.create_sheet('Exercises'); ar(s,'الأسئلة: من السهل للصعب',[6,14,78,34])
EX=[('سهل','ارسم Units_Sold بالشهور. فين الـ Trend؟ وفين الـ Seasonality؟ أعلى شهر كل سنة إيه؟','Time series plot'),
('سهل','في شهور البيع فيها شاذ. طلع شهر مبيعاته غلط على السكة، واعرف أنهي فرع وأنهي قسم السبب.','Time series plot + Filters'),
('سهل','اعمل Forecasting لـ Units_Sold لمدة 12 شهر. اكتب توقع يوليو 2027 والمدى بتاعه.','Forecasting + Options'),
('متوسط','شيل الصفقة الشاذة وابدأ من يناير 2021 وكرر التوقع. إيه اللي اتغير؟ وليه بدأنا من 2021؟','Filters'),
('متوسط','قارن شكل التكييفات (Air Conditioners) بالسخانات (Water Heaters). ليه توقع الإجمالي بيخبي معلومة مهمة؟','Drop-down list على Category'),
('متوسط','Kitchen Appliances بتعلى في شهر بيتحرك كل سنة. إيه السبب؟ وليه الموسمية العادية مش كفاية؟','Ramadan_Days'),
('صعب','ضيف Underlying factors: Ramadan_Days و Discount_Pct و Avg_Temp_C و Rainy_Days و Marketing_EGP. مين ساعد ومين ملوش لازمة؟ والمدى ضاق قد إيه؟','Underlying factors'),
('صعب','What If: لو الخصم زاد 3 نقط كل شهر، المبيعات تزيد قد إيه؟ وإيه اللي ممكن يخسر مع إن البيع زاد؟','Scenario analysis'),
('صعب','الإدارة عايزة 32,000 وحدة في يوليو 2027. محتاجين تسويق زيادة قد إيه؟','Goal seeking'),
('صعب','خبي آخر 12 شهر، وتوقعهم، وقارن بالحقيقي. هل الموديل أحسن من إنك تكرر السنة اللي فاتت؟','Filters + حساب RMSE و MAPE'),
('تفكير','توقع Revenue_EGP وتوقع Units_Sold. ليه الإيراد بيجري أسرع بكتير؟ وأنهي واحد تدي للمخازن؟','Forecasting مرتين'),
('تفكير','فروع Hurghada و New Cairo و Aswan فتحوا متأخر. ده بيأثر على التوقع إزاي؟','Filters على Branch')]
table(s,3,['#','المستوى','السؤال','الأداة'],[(i,)+e for i,e in enumerate(EX,1)])
s=wb.create_sheet('Answers'); ar(s,'الإجابات النموذجية',[6,112])
s['A2']='الأرقام دي محسوبة بموديل Winters (Additive) في Python. مش متجربة على SAS، فممكن البرنامج يختار موديل تاني ويطلع رقم قريب ومختلف.'; s['A2'].font=F(italic=True,color='B45309'); s['A2'].alignment=Alignment(horizontal='right',readingOrder=2)
c,f,r0=A['clean'],A['fac'],A['raw']; b=dict(zip(A['names'],f['b'])); t=dict(zip(A['names'],f['t'])); j=7; ci=lambda q:f"{n(q['fc'][j]-1.96*q['sd'][j])} لـ {n(q['fc'][j]+1.96*q['sd'][j])}"; ac=A['acc']; k=A['cat']; need=32000-f['fc'][j]
MK=sum(float(r[H.index('Marketing_EGP')]) for r in D if r[0]=='2026-07-01')
AN=['في Trend طالع من سنة لسنة، و Seasonality واضحة. أعلى شهر كل سنة نوفمبر، عشان White Friday. وفي هبوط بسيط في أبريل ومايو 2020 (قفل المحلات)، والـ Online شال جزء منه.',
'أغسطس 2023. فرع Nasr City، قسم Laptops، قناة Store: مناقصة فيها 6,500 لابتوب زيادة مرة واحدة. ده Outlier مش هيتكرر.',
f"يوليو 2027 حوالي {n(r0['fc'][j])} وحدة، والمدى من {ci(r0)}.",
f"يوليو بقى حوالي {n(c['fc'][j])}، والمدى من {ci(c)}. إجمالي الـ 12 شهر حوالي {n(sum(c['fc']))} مقابل {n(A['last12'])} في آخر 12 شهر. الفرق في الرقم صغير، وده درس مهم: التنضيف مش دايمًا بيضيق المدى، بس بيخلي الأساس سليم. بدأنا من 2021 عشان نبعد عن شهور القفل.",
f"التكييفات قمتها في يوليو (حوالي {n(k['Air Conditioners'][3])} وحدة)، والسخانات قمتها في الشتا (حوالي {n(k['Water Heaters'][3])} في نوفمبر). الإجمالي بيخلط الاتنين، فالمخزن محتاج توقع لكل قسم.",
'رمضان. بيتقدم حوالي 11 يوم كل سنة، فمرة في مايو ومرة في فبراير. Winters فاكر إن الموسم في نفس الشهر كل سنة، فلازم نقوله على رمضان بـ Ramadan_Days.',
f"الخصم والتسويق ورمضان أقوى تلاتة (t = {t['Discount_Pct']:.1f} و {t['Marketing_EGP']:.1f} و {t['Ramadan_Days']:.1f}). الحرارة تأثيرها ضعيف على الإجمالي (t = {t['Avg_Temp_C']:.1f})، عشان بتزود التكييفات وتقلل السخانات. المطر ملوش لازمة (t = {t['Rainy_Days']:.1f}). المدى حوالين يوليو ضاق من ±{n(1.96*c['sd'][j])} لـ ±{n(1.96*f['sd'][j])}.",
f"كل نقطة خصم بتزود حوالي {n(b['Discount_Pct'])} وحدة في الشهر، يعني 3 نقط حوالي {n(3*b['Discount_Pct'])} وحدة. بس الخصم بياكل من هامش الربح، فلازم تبص على Gross_Profit_EGP قبل ما تفرح.",
f"بالعوامل، توقع يوليو حوالي {n(f['fc'][j])}. ناقص {n(need)} وحدة. كل مليون جنيه تسويق بيجيب حوالي {n(b['Marketing_EGP'])} وحدة، يعني محتاجين حوالي {need/b['Marketing_EGP']:.1f} مليون زيادة على {MK/1e6:.1f} مليون (رقم يوليو 2026).",
f"الخطأ على آخر 12 شهر (MAPE): Naive {ac['Naive'][1]:.0f}%، المتوسط {ac['Mean'][1]:.0f}%، Seasonal naive {ac['Seasonal naive'][1]:.1f}%، Winters {ac['Winters'][1]:.1f}%. Winters أحسن، بس بفرق بسيط. عشان كده لازم دايمًا تقارن بطريقة بسيطة.",
'الإيراد فيه زيادة الأسعار، مش بس زيادة البيع. المخازن تاخد Units_Sold، والمالية تاخد Revenue_EGP.',
'كل فرع جديد بيرفع الإجمالي مرة واحدة، فالموديل ممكن يفتكره Trend ويكمله لقدام. جرب توقع الفروع القديمة لوحدها، والجديدة لوحدها.']
table(s,4,['#','الإجابة'],list(enumerate(AN,1)))
s=wb.create_sheet('Data_Dictionary'); ar(s,'معنى كل عمود',[24,14,66,18])
DD=[('Month','Date','أول يوم في الشهر','-'),('Region','Category','المنطقة','-'),('Branch','Category','الفرع. 3 فروع فتحوا متأخر','-'),('Category','Category','قسم المنتجات','-'),('Channel','Category','Store أو Online','-'),('Units_Sold','Measure','عدد الوحدات المباعة. ده الهدف الأساسي','Sum'),('List_Price_EGP','Measure','متوسط السعر قبل الخصم بالجنيه','Average'),('Discount_Pct','Measure','نسبة الخصم. 8.5 يعني 8.5%','Average'),('Revenue_EGP','Measure','الإيراد بعد الخصم','Sum'),('Cost_EGP','Measure','تكلفة البضاعة','Sum'),('Gross_Profit_EGP','Measure','الإيراد ناقص التكلفة','Sum'),('Marketing_EGP','Measure','مصاريف التسويق','Sum'),('Units_Returned','Measure','المرتجعات','Sum'),('Avg_Temp_C','Measure','متوسط حرارة الشهر','Average'),('Ramadan_Days','Measure','عدد أيام رمضان في الشهر (تقريبي بيوم)','Average'),('White_Friday','Measure','1 في نوفمبر، و0 في الباقي','Average'),('Rainy_Days','Measure','أيام المطر','Average')]
assert [d[0] for d in DD]==H; table(s,3,['العمود','النوع','المعنى','Aggregation'],DD)
s=wb.create_sheet('Sales_Data'); head(s,1,H); num={i for i in range(5,17)}; f10=F(size=10)
for r,q in enumerate(D,2):
    for i,x in enumerate(q):
        v=dt.date.fromisoformat(x) if i==0 else (float(x) if '.' in x else int(x)) if i in num else x; cc=s.cell(r,i+1,v); cc.font=f10
        if i==0: cc.number_format='mmm yyyy'
        elif i in num: cc.number_format='0.0' if H[i] in('Discount_Pct','Avg_Temp_C') else '#,##0'
for i in range(1,18): s.column_dimensions[CL(i)].width=17
s.freeze_panes='B2'; s.auto_filter.ref=f'A1:Q{len(D)+1}'; s.row_dimensions[1].height=22
s=wb.create_sheet('Monthly_Totals'); N=len(D)+1; hh=['Month','Units_Sold','Revenue_EGP','Gross_Profit_EGP','Marketing_EGP','Profit_Margin','Units_vs_Last_Year']; head(s,1,hh); cl={h:CL(H.index(h)+1) for h in H}
for i in range(95):
    r=i+2; s.cell(r,1,dt.date(2019+i//12,i%12+1,1)).number_format='mmm yyyy'
    for c_,h in enumerate(hh[1:5],2): s.cell(r,c_,f"=SUMIFS(Sales_Data!${cl[h]}$2:${cl[h]}${N},Sales_Data!$A$2:$A${N},$A{r})").number_format='#,##0'
    s.cell(r,6,f'=IF(C{r}=0,0,D{r}/C{r})').number_format='0.0%'
    if i>11: s.cell(r,7,f'=B{r}/B{r-12}-1').number_format='0.0%'
    for q in range(1,8): s.cell(r,q).font=F(size=10)
for i in range(1,8): s.column_dimensions[CL(i)].width=20
s.freeze_panes='B2'; ch=LineChart(); ch.title='Units sold per month'; ch.add_data(Reference(s,min_col=2,min_row=1,max_row=96),titles_from_data=True); ch.set_categories(Reference(s,min_col=1,min_row=2,max_row=96)); ch.width=30; ch.height=12; ch.legend=None; ch.title.overlay=False; ch.roundedCorners=False; ch.x_axis.delete=False; ch.y_axis.delete=False; ch.x_axis.number_format='mmm yyyy'; ch.x_axis.tickLblSkip=12; ch.x_axis.tickMarkSkip=12; ch.y_axis.number_format='#,##0'; ch.series[0].smooth=False; ch.series[0].graphicalProperties.line.solidFill='1F77C9'; ch.series[0].graphicalProperties.line.width=22000; s.add_chart(ch,'I2')
wb.save('NilaHome_Forecasting_Practice.xlsx')
for i,a in enumerate(AN,1): print(i,a)
