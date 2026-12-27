# add.py <episode number> <second the bridge starts> <bubble x> <bubble y> [sample]   ->  film + bridge + outro
import subprocess as S,sys,numpy as np,soundfile as sf
e,t0,bx,by=int(sys.argv[1]),round(float(sys.argv[2])*25)/25,sys.argv[3],sys.argv[4]; smp='sample' in sys.argv; SR=48000; D=47/25
F=next((a for a in sys.argv if a.startswith('film=')),f'film=../ep0{e}/build/EP0{e}_Final_1080p.mp4')[5:]; B=f'build/ep{e}_'; run=lambda c:S.run(c,shell=True,check=True)
kf=[float(x) for x in S.run(f'ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 {F}',shell=True,capture_output=True,text=True).stdout.replace(',','').split()]
K=0 if any(a.startswith('film=') for a in sys.argv) else max(k for k in kf if k<t0-8)
run(f'node trans.js {F} {t0} {bx} {by} {B}br.mp4')
# picture: only the tail is encoded again (same settings as the film), the rest is copied
run(f'ffmpeg -v error -y -ss {K} -t {t0-K} -i {F} -i {B}br.mp4 -i outro.mp4 -filter_complex "[0:v]setpts=PTS-STARTPTS,setsar=1[a];[1:v]setsar=1[b];[2:v]scale=out_color_matrix=bt601,format=yuv420p,setsar=1[c];[a][b][c]concat=n=3:v=1,fps=25" -an -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {B}tail.mp4')
# sound
for i,o in((F,'film'),('outro.mp4','out')): run(f'ffmpeg -v error -y -i {i} -vn -ar {SR} -ac 2 -c:a pcm_f32le {B}{o}.wav')
f=sf.read(B+'film.wav')[0]; o=sf.read(B+'out.wav')[0]; n0=int(t0*SR); n1=int((t0+D)*SR); x=np.zeros((n1+len(o),2)); m=min(len(f),n0+int(1.1*SR)); x[:m]=f[:m]; r=m-n0; x[n0:m]*=(np.cos(np.linspace(0,np.pi/2,r))**1.5)[:,None]; x[n1:]+=o
rng=np.random.default_rng(3); T=lambda d:np.arange(int(d*SR))/SR
def put(s,t,g,pan=0): a=n0+int(t*SR); x[a:a+len(s)]+=(s*g)[:,None]*[1-max(pan,0),1+min(pan,0)]
def noise(d,f0,f1,shape):
    t=T(d); w=rng.standard_normal(len(t)); y=np.zeros_like(w); lo=bd=0.
    fc=f0*(f1/f0)**(t/d); k=2*np.sin(np.pi*fc/SR)
    for i in range(len(w)): lo+=k[i]*bd; hi=w[i]-lo-.7*bd; bd+=k[i]*hi; y[i]=bd
    return y/np.abs(y).max()*shape(t/d)
def tone(d,f0,f1,dec): t=T(d); f=f0*(f1/f0)**(t/d); p=2*np.pi*np.cumsum(f)/SR; return (np.sin(p)+.25*np.sin(2*p))*np.exp(-t*dec)*np.minimum(1,t/.006)*np.minimum(1,(d-t)/.02)
put(tone(.16,300,720,9),.02,.22)                                  # the bubble hops
put(noise(.95,250,3800,lambda u:np.sin(np.pi*u**1.4)**1.5),.22,.34)  # the circle opens
put(tone(1.0,58,40,3.2),.62,.34)
for i,h in enumerate((523.25,659.25,783.99,1046.5)): put(tone(.5,h,h,7),.36+i*.09,.075,(-.5,.5)[i%2])
put(tone(.36,420,1900,2.2),.99,.13); put(noise(.4,900,5200,lambda u:np.sin(np.pi*u)),1.0,.12)  # the glasses fly up
put(tone(.34,620,170,3),1.3,.12)                                  # Faheem drops out
pk=np.abs(x).max(); x*=min(1,.86/pk); print('peak',round(pk,2)); sf.write(B+'mix.wav',x,SR)
if smp: sf.write(B+'smix.wav',x[int(K*SR):],SR); run(f'ffmpeg -v error -y -i {B}tail.mp4 -i {B}smix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart Outro_Sample.mp4'); print('sample from',K,'bridge at',t0-K)
