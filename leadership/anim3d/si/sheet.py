import sys
from PIL import Image, ImageDraw
o,c,*t=sys.argv[1:]; c=int(c); w,h=640,360
S=Image.new('RGB',(w*c,h*-(-len(t)//c)))
for i,x in enumerate(t):
    try: im=Image.open(f'still_{x}.jpg').resize((w,h))
    except Exception: im=Image.new('RGB',(w,h),'red')
    ImageDraw.Draw(im).text((4,344),x,fill='white',stroke_width=2,stroke_fill='black'); S.paste(im,(i%c*w,i//c*h))
S.save(o,quality=85)
