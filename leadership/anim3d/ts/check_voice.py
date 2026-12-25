# check_voice.py <film.mp4> <voice.mp3> : is the voice exactly 3 s after the start all along, and are any frames black or frozen?
import sys,subprocess,numpy as np
q,v=sys.argv[1:]; R=8000; rd=lambda f:np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-vn','-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,'f4')
a,b=rd(q),rd(v)
for t in range(5,700,63):
    B=b[t*R:(t+8)*R]; A=a[(t+2)*R:(t+12)*R]; n=2**18; k=np.fft.irfft(np.fft.rfft(A,n)*np.conj(np.fft.rfft(B,n)),n)[:2*R]; i=int(k.argmax()); print(t,'s off by',round((i-R)/R*1000,1),'ms, match',round(float(k[i]/np.linalg.norm(B)/np.linalg.norm(A[i:i+len(B)])),2))
