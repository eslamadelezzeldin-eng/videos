"""script.txt -> the recording sheet Script_EP02_AR.md"""
import re
N=dict(S='فهيم',L='لولو',H='عمك الحاج',Z='العرافة'); L=open('script.txt').read().splitlines(); n=0; b=[]; w=0
for i,l in enumerate(L):
    if l.startswith('=='): b+=['','## '+l.split('|')[1],'']
    elif re.match(r'-\d',l):
        if not L[i-1].startswith('=='): b+=['*(هنا فيه مؤثر، اسكت ثانية وكمل)*','']
    elif '|' in l: n+=1; _,k,x=l.split('|',2); x=x.split('||')[0]; w+=max(1.1,len(x)*.071)+.45; b+=[f'{n}. **{N[k]}:** {x}','']
src=[('الأسئلة الأربعة وأسماؤها','[Harvard Business School Online](https://online.hbs.edu/blog/post/customer-analytics)'),
('توقع الجو لـ 10 أيام أو أكتر بيصيب حوالي نص المرات','[NOAA](https://www.nesdis.noaa.gov/about/k-12-education/weather-forecasting/how-reliable-are-weather-forecasts)'),
('Walmart و Pop-Tarts، حوالي 7 أضعاف','تصريح Linda Dillman، مديرة الـ IT في Walmart وقتها، لجريدة New York Times في نوفمبر 2004. [نسخة من المقال](https://bio.nic.funet.fi/pub/mirrors/lcs.mit.edu/telecom-archives/TELECOM_Digest_Online2005-1/0454.html). رقم قديم، فبنقول عليه سنة 2004.'),
('Google Maps بيتوقع وقت الوصول','[Google DeepMind](https://deepmind.google/blog/traffic-prediction-with-advanced-graph-neural-networks/)'),
('أرقام NilaHome','ملف الـ Data بتاعنا بعد شيل الـ 3 أرقام الغلط. شركة متخيلة.'),
('توقع يناير: من 300 لـ 400','حسبناه بطريقتين من مبيعات يناير وديسمبر في السنين اللي فاتت، وطلع من 306 لـ 395.'),
('الـ 59 مليون','2,600 تكييف زيادة × 22,718 جنيه تكلفة التكييف في ديسمبر 2026.')]
h=f'''# سكريبت الحلقة 2: الأربع أسئلة

**المدة:** حوالي {w/60+.6:.0f} دقايق، {n} جملة.

**الشخصيات:**

- **فهيم:** واثق وهادي، زي محقق شاطر
- **لولو:** فضولية وسريعة
- **عمك الحاج:** متسرع ومتحمس
- **العرافة:** صوت غامض وبيمط في الكلام (بتظهر في سؤال التوقع بس)

**التسجيل:**

- سجّل كله في ملف واحد، بالترتيب، ومن غير موسيقى.
- اسكت ثانية بين كل جملة والتانية.
- لو غلطت، اسكت ثانية وقول الجملة تاني من أولها. أنا هاخد الأخيرة.
- المصطلحات المكتوبة English انطقها English. وباقي الكلام عادي.
- متقراش اسم الشخصية ولا الكلام اللي بين الأقواس.

**نطق الأسماء الجديدة:**

- Descriptive: دِسكريبتِف
- Diagnostic: دَياجنوستِك
- Predictive: بريدِكتِف
- Prescriptive: بريسكريبتِف
- NOAA: نُوا
'''
open('Script_EP02_AR.md','w').write(h+'\n'.join(b)+'\n## المصادر\n\n| المعلومة | المصدر |\n|---|---|\n'+'\n'.join(f'| {a} | {c} |' for a,c in src)+'\n'); print(n,round(w/60+.6,1))
