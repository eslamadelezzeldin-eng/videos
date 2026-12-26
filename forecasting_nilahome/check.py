"""Transcribe the finished film's own sound at chosen lines and save the picture at the same moment. usage: check.py <models> id..."""
import sys,json,subprocess,soundfile as sf,numpy as np,sherpa_onnx as s
F='NilaHome_Forecasting_720p.mp4'; L={l['id']:l for l in json.load(open('build/timeline.json'))['lines']}; w=sys.argv[1]+'/sherpa-onnx-whisper-turbo/turbo-'
r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',language='ar',num_threads=1)
for i in sys.argv[2:]:
    a,b=L[i]['s'],L[i]['e']; subprocess.run(f'ffmpeg -v error -y -ss {a-.1} -t {b-a+.3} -i {F} -ar 16000 -ac 1 build/z{i}.wav; ffmpeg -v error -y -ss {(a+b)/2} -i {F} -frames:v 1 build/s/z{i}.jpg',shell=True)
    y,_=sf.read(f'build/z{i}.wav',dtype='float32'); st=r.create_stream(); st.accept_waveform(16000,np.r_[y,np.zeros(4000,'f4')]); r.decode_stream(st); print(i,'|',st.result.text,'|',L[i]['cap'],flush=True)
