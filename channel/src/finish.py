"""finish.py <folder with n<name>.png from styles/run.sh> : puts the final 3D pictures into the channel folder"""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
D=Path(sys.argv[1]); O=Path(__file__).parents[1]; L=3; im=lambda n: Image.open(D/f'n{n}.png').convert('RGBA')
im('banner').convert('RGB').save(O/'2 Banner.jpg',quality=95); im('profile').convert('RGB').resize((1024,1024),L).save(O/'1 Profile picture.png'); k=im('icon').convert('RGB'); k.resize((1024,1024),L).save(O/'1b Profile picture - glasses.png'); k.resize((416,416),L).save(D/'mark.jpg',quality=95)
m=Image.new('L',(600,600)); ImageDraw.Draw(m).ellipse((0,0,599,599),fill=255); w=k.resize((150,150),L); w.putalpha(m.resize((150,150),L)); w.save(O/'3 Watermark.png')
im('slogan').convert('RGB').resize((1600,1600),L).save(O/'logo/Logo with slogan.png')
for n,t in(('stackClear','Logo - transparent'),('lineClear','Name and slogan - transparent'),('iconClear','Glasses - transparent')):
    i=im(n); b=i.getchannel('A').point(lambda v:255*(v>8)).getbbox(); assert b[0]>0 and b[1]>0 and b[2]<i.width and b[3]<i.height,(n,b); i.crop(b).save(O/f'logo/{t}.png')
