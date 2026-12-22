# pages_splice.py <main_mix.wav> <out.wav> <gain dB> : cuts the film's sound at the chapter ends, puts the summary sound in, writes the matching video list
import json,sys,wave,math,os,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; SPF=SR//25; M=json.load(open(H+'/log_meta.json')); P=json.load(open(H+'/pages.json'))
def rd(p):
    with wave.open(p) as w: assert w.getframerate()==SR and w.getnchannels()==2 and w.getsampwidth()==2,p; return np.frombuffer(w.readframes(w.getnframes()),'<i2').reshape(-1,2).astype('f4')
F=lambda i: math.ceil(M[i][0]*25-.01) if i<len(M) else math.ceil(M[-1][1]*25-.01)
x=rd(sys.argv[1]); need=F(len(M))*SPF; x=np.pad(x,((0,max(0,need-len(x))),(0,0)))[:need]; out=[]; L=[]; tails=[]; pos=0; n=480; r=np.linspace(0,1,n)[:,None]
def fade(y): y=y.copy(); y[:n]*=r; y[-n:]*=r[::-1]; return y
for k,(i,s,d) in enumerate(P):
    out.append(fade(x[F(pos)*SPF:F(i)*SPF])); L+=[f'file seg_{j}.mp4' for j in range(pos,i)]
    pg=rd(f'{H}/seg_page{k}.wav'); assert len(pg)==round(d*25)*SPF,(k,len(pg)); tl=H+f'/seg_tail{k}.wav'; at=sum(map(len,out)); print('page',k+1,'starts',round(sum(map(len,out))/SR,2)); out.append(fade(pg)); tails+=[(at,rd(tl)*10**(float(sys.argv[3])/20))] if os.path.exists(tl) else []; L.append(f'file seg_{s}.mp4'); pos=i
out.append(fade(x[F(pos)*SPF:])); L+=[f'file seg_{j}.mp4' for j in range(pos,len(M))]; y=np.concatenate(out)
for at,t in tails: y[at-n:at-n+len(t)]+=t   # the last word of the chapter finishes over the opening of the summary
y=np.clip(y,-32767,32767)
with wave.open(sys.argv[2],'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(y.astype('<i2').tobytes())
open(H+'/log_list','w').write('\n'.join(L)+'\n'); print('shots',len(L),'seconds',round(len(y)/SR,2),'frames',len(y)//SPF)
