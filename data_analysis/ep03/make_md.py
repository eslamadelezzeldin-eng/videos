"""script.txt -> the recording sheet Script_EP03_AR.md"""
import re
N=dict(S='فهيم',L='لولو',H='عمك الحاج',Z='العرافة'); L=open('script.txt').read().splitlines(); n=0; b=[]; w=0
for i,l in enumerate(L):
    if l.startswith('=='): b+=['','## '+l.split('|')[1],'']
    elif re.match(r'-\d',l):
        if not L[i-1].startswith('=='): b+=['*(هنا فيه مؤثر، اسكت ثانية وكمل)*','']
    elif '|' in l: n+=1; _,k,x=l.split('|',2); x=x.split('||')[0]; w+=max(1.1,len(x)*.071)+.45; b+=[f'{n}. **{N[k]}:** {x}','']
src=[('Numeric و Categorical وأنواعهم الأربعة','[Statistics Canada](https://www150.statcan.gc.ca/edu/power-pouvoir/ch8/5214817-eng.htm)، [Penn State](https://online.stat.psu.edu/stat504/book/export/html/630)'),
('أرقام قمصان الكورة مثال على Nominal','[S. S. Stevens، مجلة Science، سنة 1946](https://faculty.ucmerced.edu/jvevea/classes/290_21/readings/week%208/Stevens%201946.pdf)'),
('Excel بيشيل الصفر اللي على الشمال، والحل Text ودالة TEXT','[Microsoft](https://support.microsoft.com/en-us/office/keeping-leading-zeros-and-large-numbers-1bf7b935-36e1-4985-842f-5dfa51f85fe7)'),
('الجين MARCH1 بقى MARCHF1، و27 جين اتغيّر اسمهم','[The Register، أغسطس 2020](https://www.theregister.com/2020/08/06/excel_gene_names/)'),
('حوالي 30% من الأبحاث فيها الغلط','[دراسة سنة 2021](https://pmc.ncbi.nlm.nih.gov/articles/PMC8357140): 3,436 من 11,117 بحث فيهم قوايم جينات في Excel، يعني 30.9%.'),
('متوسط النجوم','فيه خلاف بين المتخصصين: ناس بترفضه، وناس بتقبله لو معاه التوزيع. عشان كده بنقول "ما تكتفيش بالمتوسط". [Statistics by Jim](https://statisticsbyjim.com/basics/ordinal-data/)، [MeasuringU](https://measuringu.com/means-vs-medians-for-rating-scales/)'),
('Category و Measure في SAS','[SAS](https://support.sas.com/documentation/cdl/en/vaug/69957/HTML/default/p0uroboxihl12on1pzzkfzok84u3.htm)'),
('رقم الموبايل في مصر 11 خانة','[Wikipedia](https://en.wikipedia.org/wiki/Telephone_numbers_in_Egypt)'),
('أرقام NilaHome','ملف الـ Data بتاعنا بعد شيل الـ 3 أرقام الغلط. شركة متخيلة، وحكاية الـ 5,000 عميل متألفة.')]
h=f'''# سكريبت الحلقة 3: أنواع الـ Data

**المدة:** حوالي {w/60+.6:.0f} دقايق، {n} جملة.

**الشخصيات:**

- **فهيم:** واثق وهادي، زي محقق شاطر
- **لولو:** فضولية وسريعة
- **عمك الحاج:** متسرع ومتحمس

**التسجيل:**

- سجّل كله في ملف واحد، بالترتيب، ومن غير موسيقى.
- اسكت ثانية بين كل جملة والتانية.
- لو غلطت، اسكت ثانية وقول الجملة تاني من أولها. أنا هاخد الأخيرة.
- المصطلحات المكتوبة English انطقها English. وباقي الكلام عادي.
- متقراش اسم الشخصية ولا الكلام اللي بين الأقواس.

**نطق الأسماء الجديدة:**

- Numeric: نيومِيرِك
- Categorical: كاتيجوريكال
- Discrete: دِسكرِيت
- Continuous: كونتِنيوَس
- Nominal: نومينال
- Ordinal: أوردينال
- MARCH1: مارش وَن
- Measure: مِيچَر
'''
open('Script_EP03_AR.md','w').write(h+'\n'.join(b)+'\n## المصادر\n\n| المعلومة | المصدر |\n|---|---|\n'+'\n'.join(f'| {a} | {c} |' for a,c in src)+'\n'); print(n,round(w/60+.6,1))
