# progress.py : percent of frames rendered so far
import json,os
H=os.path.dirname(os.path.abspath(__file__)); m=json.load(open(H+'/log_meta.json')); p=json.load(open(H+'/pages.json')); n={i:round((q[1]-q[0])*25) for i,q in enumerate(m)}; n.update({s:round(d*25) for _,s,d in p}); done=0; t0=os.path.getmtime(H+'/log_start')
for i,k in n.items():
    if os.path.exists(f'{H}/seg_{i}.mp4'): done+=k
    elif os.path.exists(f'{H}/seg_{i}.mp4.part'):
        f=f'{H}/log_n{i}'; done+=int(open(f).read() or 0) if os.path.exists(f) and os.path.getmtime(f)>t0 else 0
print(round(100*done/sum(n.values()),1),done,sum(n.values()))
