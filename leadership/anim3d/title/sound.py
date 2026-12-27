# a soft swell and a harp chord under the lesson-name page (3.6 s, stereo 48 kHz)
import sys,wave,numpy as np
SR=48000; x=np.arange(int(3.6*SR))/SR; pi2=2*np.pi; y=np.zeros((2,len(x)))
for i,f in enumerate((130.8,196,261.6,329.6)): y+=np.sin(pi2*f*x+i)*.035*np.minimum(1,x/1.2)**2
for i,f in enumerate((261.6,392,523.25,659.25,783.99)):
    t=x-.45-i*.11; e=np.where(t>0,np.exp(-1.7*np.maximum(t,0))*np.minimum(1,np.maximum(t,0)*200),0); v=(np.sin(pi2*f*t)+.3*np.sin(pi2*2*f*t))*e*.075; y[0]+=v*(1-.12*i); y[1]+=v*(.55+.12*i)
y*=np.clip((3.6-x)/.7,0,1)
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y,-1,1).T*32767).astype('<i2').tobytes()); print('peak',round(abs(y).max(),2))
