"""Speak script.txt: several takes per line, keep the take a speech recogniser hears best.
usage: voice.py <models dir> <shard> <shards> [ids...]"""
import sys,re,json,difflib,numpy as np,sherpa_onnx as s,soundfile as sf
from pathlib import Path
from scipy.signal import resample_poly
M,sh,n=sys.argv[1]+'/',int(sys.argv[2]),int(sys.argv[3]); only=sys.argv[4:]
O=Path(__file__).parent/'build/v'; O.mkdir(parents=True,exist_ok=True)
SID=dict(S=8,L=4,H=9,Z=2); SP=dict(S=1.0,L=1.04,H=1.04,Z=.98)
d=M+'sherpa-onnx-supertonic-3-tts-int8-2026-05-11/'
t=s.OfflineTts(s.OfflineTtsConfig(model=s.OfflineTtsModelConfig(supertonic=s.OfflineTtsSupertonicModelConfig(duration_predictor=d+'duration_predictor.int8.onnx',text_encoder=d+'text_encoder.int8.onnx',vector_estimator=d+'vector_estimator.int8.onnx',vocoder=d+'vocoder.int8.onnx',tts_json=d+'tts.json',unicode_indexer=d+'unicode_indexer.bin',voice_style=d+'voice.bin'),num_threads=1)))
w=M+'sherpa-onnx-whisper-turbo/turbo-'
r=s.OfflineRecognizer.from_whisper(encoder=w+'encoder.int8.onnx',decoder=w+'decoder.int8.onnx',tokens=w+'tokens.txt',language='ar',num_threads=1)
def norm(x):
    x=re.sub('[\u064b-\u0652\u0640]','',x); x=re.sub('[إأآ]','ا',x).replace('ة','ه').replace('ى','ي').replace('ظ','ض')
    return re.sub(r'[^\w]','',x).lower()
L=[l for l in Path(__file__).with_name('script.txt').read_text().splitlines() if re.match(r'[a-z]\d+\|',l)]
for i,l in enumerate(L):
    if i%n!=sh: continue
    id,sp,x=l.split('|',2); say=x.split('||')[0]
    if (only and id not in only) or (not only and (O/f'{id}.json').exists()): continue
    best=None
    for k in range(6 if only else 3):
        g=s.GenerationConfig(); g.sid=SID[sp]; g.num_steps=12; g.speed=SP[sp]*(1-.02*k); g.extra={'lang':'ar'}
        a=t.generate(say,g); y=np.array(a.samples); z=resample_poly(y,160,a.sample_rate//100).astype('float32')
        st=r.create_stream(); st.accept_waveform(16000,z); r.decode_stream(st); h=st.result.text
        q=difflib.SequenceMatcher(None,norm(say),norm(h)).ratio()
        if not best or q>best[0]: best=(q,h,y,a.sample_rate)
        if q>.97: break
    q,h,y,sr=best; e=np.where(np.abs(y)>.012)[0]; y=y[max(0,e[0]-int(.03*sr)):e[-1]+int(.08*sr)]
    sf.write(O/f'{id}.wav',y,sr); json.dump(dict(q=q,heard=h,say=say,dur=len(y)/sr),open(O/f'{id}.json','w'),ensure_ascii=False)
    print(id,round(q,2),flush=True)
