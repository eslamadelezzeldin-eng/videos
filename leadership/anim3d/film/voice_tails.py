# voice_tails.py <voice.mp3> <out.wav> : when a chapter's last word runs past the picture cut, moves the rest of it out of the main voice into seg_tail<k>.wav
import json,math,os,subprocess,sys,wave,numpy as np
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; M=json.load(open(H+'/log_meta.json')); P=json.load(open(H+'/pages.json')); n=480; r=np.linspace(0,1,n)[:,None]
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-af','aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo','-f','s16le','-'],capture_output=True).stdout,'<i2').reshape(-1,2).astype('f4')
def wr(p,y):
    with wave.open(p,'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(y,-32767,32767).astype('<i2').tobytes())
h=480; e=20*np.log10(np.sqrt((v[:len(v)//h*h,0].reshape(-1,h)**2).mean(1))/32768+1e-7); out=v.copy()
for k,(i,_,d) in enumerate(P):
    f=f'{H}/seg_tail{k}.wav'; os.path.exists(f) and os.remove(f); c=math.ceil(M[i][0]*25-.01)*SR//25; a=c//h; q=e[a:a+150]>-50
    if not q[:4].any() and e[a-8:a].max()<-50: continue   # already quiet here
    z=next(j for j in range(len(q)) if not q[j:j+35].any()); L=(z+12)*h; t=v[c-n:c+L].copy(); t[:n]*=r; t[-n:]*=r[::-1]; wr(f,t); out[c:c+L]=0; print('chapter',k+1,'last word runs',round(z/100,2),'s past the cut')
wr(sys.argv[2],out)
