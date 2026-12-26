"""Cut the Example 4 recording into build/v/v1..v34.wav. usage: cut_ex4.py <recording>; needs build/rec_ex4.json (asr_rec.py)"""
import sys,json,subprocess,numpy as np,soundfile as sf
R=json.load(open('build/rec_ex4.json')); sr=48000
F=[0,2,4,7,9,14,16,17,19,22,23,24,27,33,36,38,41,45,46,49,51,55,57,61,65,68,72,74,75,76,79,80,83,88,len(R)]
x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',sys.argv[1],'-ac','1','-ar',str(sr),'-f','f32le','-'],capture_output=True).stdout,'f4')
for i,(a,b) in enumerate(zip(F,F[1:]),1): sf.write(f'build/v/v{i}.wav',x[int(max(0,R[a][0]-.08)*sr):int((R[b-1][1]+.2)*sr)],sr,subtype='FLOAT')
