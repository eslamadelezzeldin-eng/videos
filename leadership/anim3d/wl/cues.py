"""Gives every word of the script its time in the recording (transcript p*.json from the scratchpad) -> src/wl_cues.json"""
import re,json,difflib,sys,os
D=sys.argv[1]; LEAD=3.0; H=os.path.dirname(os.path.abspath(__file__))
P=[re.sub(r'^🎙️\s*','',l).strip() for l in open(H+'/../../what_is_leadership/Script_What_Is_Leadership.md') if l.startswith('🎙️')]
def n(t):
    t=re.sub(r'[\u064B-\u0652\u0640]','',t.lower()); t=re.sub('[إأآ]','ا',t).replace('ة','ه').replace('ى','ي'); t=re.sub(r'[٠-٩]',lambda m:str('٠١٢٣٤٥٦٧٨٩'.index(m.group())),t); return re.sub(r'[^\w%٪]','',t)
out=[]; odd=[]
for i,p in enumerate(P):
    q=json.load(open(f'{D}/p{i}.json')); W=[w for w in p.split() if n(w)]; A=q['w']; L=len(W); t=[None]*L
    # monotone alignment on spelling similarity
    M=len(A); S=[[0]*(M+1) for _ in range(L+1)]; sim=lambda a,b: difflib.SequenceMatcher(None,n(a),n(b)).ratio()
    B={}
    for a in range(1,L+1):
        for b in range(1,M+1):
            r=sim(W[a-1],A[b-1][2]); c=[(S[a-1][b],0),(S[a][b-1],1),(S[a-1][b-1]+(r if r>.55 else -1),2)]; S[a][b],B[a,b]=max(c)
    a,b=L,M
    while a and b:
        m=B[a,b]
        if m==2: t[a-1]=A[b-1][0]; a-=1; b-=1
        elif m==0: a-=1
        else: b-=1
    miss=[W[k] for k in range(L) if t[k] is None]; un=[x for x in A if not any(x[0]==y for y in t)]
    c=[0]
    for w in W: c.append(c[-1]+len(w)+1)
    kn=[(0,q['s'])]+[(c[k],t[k]) for k in range(1,L) if t[k] is not None]+[(c[-1],q['e'])]
    if t[0] is None: t[0]=q['s']
    for k in range(L):
        if t[k] is None:
            x0,y0=max(z for z in kn if z[0]<=c[k]); x1,y1=min(z for z in kn if z[0]>c[k]); t[k]=y0+(y1-y0)*(c[k]-x0)/(x1-x0)
    t[0]=q['s']; out.append(dict(s=round(q['s']+LEAD,2),e=round(q['e']+LEAD,2),W=[[round(x+LEAD,2),w] for x,w in zip(t,W)]))
    print(i,round(1-len(miss)/L,2),'| script-only:',' '.join(miss),'| heard-only:',' '.join(x[2] for x in un))
json.dump(dict(lead=LEAD,P=out),open(H+'/../src/wl_cues.json','w'),ensure_ascii=False)
