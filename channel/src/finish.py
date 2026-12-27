"""finish.py <folder with ch_5 .. ch_75.jpg from clean.js> : crops the 3D pictures into the channel files; the see-through ones come from a black and a white take."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw
import numpy as np
D=Path(sys.argv[1]); O=Path(__file__).parents[1]; (O/'logo').mkdir(exist_ok=True); L=3
im=lambda t: Image.open(D/f'ch_{t}.png').convert('RGB'); sq=lambda i:i.crop(((i.width-i.height)//2,0,(i.width+i.height)//2,i.height))
def zoom(i,r=0.94): m=int(i.width*(1-r)/2); return i.crop((m,m,i.width-m,i.height-m))
im(5).save(O/'2 Banner.jpg',quality=95); P=zoom(sq(im(15))); P.resize((1024,1024),L).save(O/'1 Profile picture.png'); K=zoom(sq(im(35))); K.resize((1024,1024),L).save(O/'1b Profile picture - letter.png'); zoom(sq(im(25))).save(O/'logo/Logo with slogan.png'); K.resize((416,416),L).save(D/'mark.jpg',quality=95)
m=Image.new('L',(600,600)); ImageDraw.Draw(m).ellipse((0,0,599,599),fill=255); w=K.resize((150,150),L); w.putalpha(m.resize((150,150),L)); w.save(O/'3 Watermark.png')
for a,b,n in((45,55,'Name and slogan - transparent'),(65,75,'Logo - transparent')):
    x,y=(np.asarray(im(t)).astype(float) for t in(a,b)); al=np.clip(1-(y-x).mean(2)/(y-x)[:20,:20].mean(),0,1); c=np.where(al[...,None]>.004,x/np.maximum(al[...,None],.004),0); o=Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype('uint8'),'RGBA'); bb=o.getchannel('A').point(lambda v:255*(v>40)).getbbox(); o.crop((bb[0]-20,bb[1]-20,bb[2]+20,bb[3]+20)).save(O/f'logo/{n}.png')
