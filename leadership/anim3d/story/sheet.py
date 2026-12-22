import sys
from PIL import Image
o,c,*t=sys.argv[1:]; c=int(c); w,h=800,450
S=Image.new('RGB',(w*c,h*-(-len(t)//c)))
for i,x in enumerate(t): S.paste(Image.open(f'still_{x}.jpg').resize((w,h)),(i%c*w,i//c*h))
S.save(o)
