# add.py <episode> <second the bridge starts> <bubble x> <bubble y>
# Takes ep0N/build/EP0N_V1_1080p.mp4 (from finish.sh V1: the film without the outro) up to the last scene, draws the last scene again, then bridge + outro.
# Everything before the last scene is copied, not encoded again.   ->  ep0N/build/EP0N_Final_1080p.mp4, ep0N/EP0N_Final_720p.mp4
import subprocess as S,sys,json,numpy as np,soundfile as sf
e,t0,bx,by=int(sys.argv[1]),round(float(sys.argv[2])*25)/25,sys.argv[3],sys.argv[4]; SR=48000; D=47/25
E=f'../ep0{e}'; F=f'{E}/build/EP0{e}_V1_1080p.mp4'; O=f'{E}/build/EP0{e}_Final_1080p.mp4'; B=f'build/ep{e}_'; run=lambda c:S.run(c,shell=True,check=True)
TL=json.load(open(f'{E}/build/timeline.json')); s=TL['scenes'][-1]['s']
kf=[float(x) for x in S.run(f'ffprobe -v error -select_streams v -skip_frame nokey -show_entries frame=pts_time -of csv=p=0 -read_intervals {s-40}%{s+5} {F}',shell=True,capture_output=True,text=True).stdout.replace(',','').split()]
K=max(k for k in kf if k<s-1.2); F0=round(K*25); N=round((t0+D+.2)*25)
run(f'node {E}/render.js range {F0} {N} {B}end.mp4')
run(f'cd {E}; ffmpeg -v error -y -i build/mix.wav -af loudnorm=I=-16:TP=-1.5:LRA=11 -ar 48000 -ac 2 -c:a pcm_f32le build/film.wav')
run(f'node trans.js {B}end.mp4 {t0-K:.2f} {bx} {by} {B}br.mp4')
run(f'ffmpeg -v error -y -t {t0-K:.2f} -i {B}end.mp4 -i {B}br.mp4 -i outro.mp4 -filter_complex "[0:v]setsar=1[a];[1:v]setsar=1[b];[2:v]format=yuv420p,setsar=1[c];[a][b][c]concat=n=3:v=1,fps=25" -an -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p {B}tail.mp4')
run(f'ffmpeg -v error -y -i {F} -map 0:v -c copy -f segment -segment_times {K-.02:.2f} -reset_timestamps 1 {B}h%d.mp4')
# sound
run(f'ffmpeg -v error -y -i outro.mp4 -vn -ar {SR} -ac 2 -c:a pcm_f32le {B}out.wav')
f=sf.read(f'{E}/build/film.wav')[0]; o=sf.read(B+'out.wav')[0]; n0=int(t0*SR); n1=int((t0+D)*SR); x=np.zeros((n1+len(o),2)); m=min(len(f),n0+int(1.1*SR)); x[:m]=f[:m]; r=m-n0; x[n0:m]*=(np.cos(np.linspace(0,np.pi/2,r))**1.5)[:,None]; x[n1:]+=o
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
x=np.clip(x,-.89,.89); sf.write(B+'mix.wav',x,SR)
open(B+'l.txt','w').write(f"file 'ep{e}_h0.mp4'\nfile 'ep{e}_tail.mp4'\n")
run(f'ffmpeg -v error -y -f concat -i {B}l.txt -i {B}mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -movflags +faststart {O}')
run(f'ffmpeg -v error -y -i {O} -vf scale=1280:-2 -c:v libx264 -preset fast -crf 25 -c:a aac -b:a 160k -movflags +faststart {E}/EP0{e}_Final_720p.mp4')
L=t0+D+len(o)/SR; print('ep',e,'copied up to',K,'bridge',t0,'length',round(L,2),'end screen from',round(max(L-20,s+3),1),'to',t0)
