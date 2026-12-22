# sums.py <summaries.mp3> : finds the ten summaries in the recording and when each written line should appear -> src/sums.json
import re,json,subprocess,sys,os
H=os.path.dirname(os.path.abspath(__file__)); F=sys.argv[1]
def sil(db,d):
    e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',F,'-af',f'silencedetect=n={db}dB:d={d}','-f','null','-'],capture_output=True,text=True).stderr
    return list(zip([float(x) for x in re.findall(r'silence_start: ([\d.]+)',e)],[float(x) for x in re.findall(r'silence_end: ([\d.]+)',e)]))
D=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',F])); big=sil(-38,.9); assert len(big)==9
lo=[0]+[b for a,b in big]; hi=[a for a,b in big]+[D]; small=[b for a,b in sil(-34,.12)]
txt=[l[2:].strip() for l in open(H+'/../deliverables/Script_Chapter_Summaries.md') if l.startswith('> ')]
P=[("INFLUENCE",[("القيادة هي","Leadership is influence, not a title"),("والتأثير ده","5 levels: Position > Personhood"),("وكل ما","Higher level, easier leadership")]),
("PRIORITIES",[("عشرين","20% of priorities = 80% of results"),("فاختار","Protect your top 3 tasks"),("وفوّض","Delegate the rest")]),
("INTEGRITY & CHANGE",[("الـ Integrity","Words = Actions"),("والثقة هي","Trust comes first"),("ووضّح","Show the benefit, share the ownership")]),
("PROBLEMS & ATTITUDE",[("القائد بيشوف","See it early"),("وبيعالج","Solve the cause, not the symptom"),("والـ Attitude","Attitude is a choice, and it spreads")]),
("PEOPLE & VISION",[("وكل إنسان","Everyone wants to feel worthwhile"),("فابني","Build people, don't use them"),("والقائد الحقيقي","See it, pursue it, share it")]),
("DISCIPLINE & TEAM",[("ابدأ بنفسك","Start with yourself, start small, start now"),("اعمل الصح","Do right, then feel good"),("واختار","Choose your team with care")]),
("RAISING LEADERS",[("مفيش","No success without a successor"),("فخليك","Be a thermostat, not a thermometer"),("واعمل","Reward results over titles")]),
("CHOOSE & NURTURE",[("فمتتسرعش","Don't hire in a hurry"),("ودوّر","Character and attitude first"),("وبعد","Trust, time, encouragement, security")]),
("EQUIP & DEVELOP",[("الناس بتتعلم","People learn by doing"),("والتدريب","Model > Mentor > Monitor > Motivate > Multiply"),("ارعى","Nurture all, equip many, develop a few")]),
("DREAM TEAM & LEGACY",[("فريق","Team before self"),("والقائد فيه","A coach who delegates"),("اسأل","Ask: what can I give?"),("وخلّي","Leave leaders behind you")])]
out=[]; LEAD,TAIL=.9,1.6
for i,(ti,rows) in enumerate(P):
    a,b,s=lo[i],hi[i],txt[i]; t=[]
    for k,l in rows:
        j=s.index(k); x=a+(b-a)*j/len(s); n=min(small+[a],key=lambda q:abs(q-x)); x=n if abs(n-x)<1.1 and (not t or n-a+LEAD>t[-1]+.8) else x; t.append(round(x-a+LEAD,2))
    out.append(dict(title=ti,rows=[r[1] for r in rows],t=t,a=round(max(0,a-.05),3),b=round(min(D,b+.12),3),lead=LEAD,dur=round(round((b-a+LEAD+TAIL)*25)/25,2)))
json.dump(out,open(H+'/../src/sums.json','w'),indent=1); [print(q['title'],q['t'],q['dur']) for q in out]; print(round(sum(q['dur'] for q in out),2))
