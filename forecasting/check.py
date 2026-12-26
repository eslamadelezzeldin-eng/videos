"""Pull sound and picture at the same moments of the finished film."""
import json,subprocess
T={l['id']:l for l in json.load(open('build/timeline.json'))['lines']}; F='Forecasting_Explained_720p.mp4'
for i in('s30','v3','v12','v17','v25','v32','v34','h9'):
    a,b=T[i]['s'],T[i]['e']; subprocess.run(f"ffmpeg -v error -y -ss {a-.1} -t {b-a+.2} -i {F} -ar 16000 -ac 1 build/z_{i}.wav; ffmpeg -v error -y -ss {b-.3} -i {F} -frames:v 1 build/z_{i}.png",shell=True)
