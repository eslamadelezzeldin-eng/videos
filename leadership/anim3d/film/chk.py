# chk.py out.jpg i... : four frames (15/40/65/90 percent) of each finished shot, one row per two shots
import subprocess as S, sys, os
from PIL import Image
out,ids=sys.argv[1],sys.argv[2:]; ims=[]
for i in ids:
    f=f'seg_{i}.mp4'; d=float(S.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f]))
    for p in (.15,.4,.65,.9):
        S.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss',str(d*p),'-i',f,'-frames:v','1','-vf','scale=320:-1','log_f.png'],check=True); ims.append(Image.open('log_f.png').convert('RGB').copy())
o=Image.new('RGB',(320*8,180*((len(ims)+7)//8)))
for k,m in enumerate(ims): o.paste(m,(k%8*320,k//8*180))
o.save(out,quality=88); print(ids)
