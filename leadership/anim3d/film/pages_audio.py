# pages_audio.py <summaries.mp3> : one 48 kHz stereo wav per summary page = voice at -16 LUFS + light scene sounds
import json,subprocess,sys,os,re,numpy as np,wave
H=os.path.dirname(os.path.abspath(__file__)); SR=48000; F=sys.argv[1]; Q=json.load(open(H+'/../src/sums.json')); rng=np.random.default_rng(5)
T=lambda d: np.arange(int(d*SR))/SR
def whoosh(d,f0,f1):
    t=T(d); n=rng.standard_normal(len(t)); y=np.zeros(len(t)); lo=bp=0.
    f=2*np.sin(np.pi*np.linspace(f0,f1,len(t))/SR)
    for i in range(len(t)): lo+=f[i]*bp; hi=n[i]-lo-.7*bp; bp+=f[i]*hi; y[i]=bp
    return y/np.abs(y).max()*np.sin(np.pi*t/d)**2
def bell(fs,d,k): t=T(d); return sum(np.sin(2*np.pi*f*t)/(i+1) for i,f in enumerate(fs))*np.exp(-t*k)*np.minimum(1,t/.004)
W1,W2=whoosh(.75,250,2600),whoosh(.6,350,1900)
x=np.frombuffer(subprocess.check_output(['ffmpeg','-v','error','-i',F,'-ac','1','-ar',str(SR),'-f','f32le','-']),'f4')
e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',F,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
g=.7*10**((-16-float(re.findall(r'I:\s+(-[\d.]+)',e)[-1]))/20)
for i,q in enumerate(Q):
    N=round(q['dur']*25)*SR//25; v=np.zeros(N); c=x[int(q['a']*SR):int(q['b']*SR)].astype(float)*g; n=int(.03*SR); c[:n]*=np.linspace(0,1,n); c[-n:]*=np.linspace(1,0,n); at=int((q['lead']-.05)*SR); c=c[:N-at]; v[at:at+len(c)]+=c
    fx=np.zeros((N,2))
    def put(y,t,k,pan=0):
        a=int(t*SR); y=y[:max(0,N-a)]; fx[a:a+len(y),0]+=y*k*(1-pan*.5); fx[a:a+len(y),1]+=y*k*(1+pan*.5)
    put(W1,.1,.07)
    for j,t in enumerate(q['t']): p=1 if j%2 else -1; put(W2,t-.25,.075,p); put(bell([[523.25,1046.5],[587.33,1174.7],[659.25,1318.5],[783.99,1568]][j],.9,6),t+.2,.03,p*.3)
    for j,t in enumerate((q['words'] or [0,[]])[1]): put(bell([[523.25,1046.5],[587.33,1174.7],[659.25,1318.5],[698.46,1396.9],[783.99,1568]][j],.7,7),t,.028)
    wv=min(q['t'][-1]+2.1,q['dur']-1.9); put(bell([1046.5,1568,2093],1.3,4),wv+.3,.022)
    y=v[:,None]+fx; y=np.tanh(y/.8*.9)*.8/.9 if np.abs(y).max()>.8 else y
    path=f'{H}/seg_page{i}.wav'
    for k in range(2):   # second pass brings the page to -16 LUFS in stereo, like the film
        with wave.open(path,'wb') as f: f.setnchannels(2); f.setsampwidth(2); f.setframerate(SR); f.writeframes((np.clip(y,-1,1)*32767).astype('<i2').tobytes())
        e=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',path,'-af','ebur128=framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr; I=float(re.findall(r'I:\s+(-[\d.]+)',e)[-1]); y=y*10**((-16-I)/20) if k==0 else y
    print(i+1,I,round(float(np.abs(y).max()),2))
print('pages audio ok')
