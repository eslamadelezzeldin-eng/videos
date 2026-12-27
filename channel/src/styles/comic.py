"""the channel's own lettering again, with a smiling teh and the places of the rings -> comic.json"""
import sys, json; from pathlib import Path
H=Path(__file__).parent; sys.path.insert(0,str(H.parent)); import lettering as L
c=lambda x,y,r:[f'M{x-r} {y}A{r} {r} 0 1 0 {x+r} {y}A{r} {r} 0 1 0 {x-r} {y}Z',[x-r,y-r,x+r,y+r]]
def b(smile):
    w=L.W(); w.meem(24); w.ain(6); w.lam(24); r1=w.x-L.R-8; w.waw(); w.x-=34; r2=w.x-L.S/2-L.R; w.meem(); w.alef(); hot=[]; ax=w.x+L.S/2; w.x-=44
    if smile:
        W=370; x=w.x-L.S/2; hot=L.outline([f'M{x} -120C{x-10} 72 {x-W+10} 72 {x-W} -120']); hd=[c(x-W/2-72,-222,46),c(x-W/2+72,-222,46)]; w.x=x-W-L.S/2
    else: w.teh(330); hd=[]
    return {'box':[w.x,-378,0,161],'ink':L.outline(w.p),'dots':[c(x,y,L.DR) for x,y in w.d],'hot':hot,'hotdots':hd,'rings':[r1,r2],'ax':ax}
def a(width,ax): # the dots of the yeh stay clear of the alef below
    e=-width+L.shewaya().x*-1; u=[20-e*.45,40-e*.55]; at=max(x for x,y in L.shewaya(0,*u,0).d if y==108); w=L.shewaya(0,*u,at-(ax-L.S/2-L.DR-20)); return {'box':[w.x,-378,0,161],'ink':L.outline(w.p),'hot':L.outline(w.g),'dots':[c(x,y,L.DR) for x,y in w.d],'hotdots':[],'rings':[w.l[0]]}
R={}
for k,s in (('smile',1),('own',0)): B=b(s); R[k]={'b':B,'a':a(-B['box'][0],B['ax'])}; print(k,R[k]['a']['box'],B['box'])
w=L.shewaya(); R['line']={'b':R['own']['b'],'a':{'box':[w.x,-378,0,161],'ink':L.outline(w.p),'hot':L.outline(w.g),'dots':[c(x,y,L.DR) for x,y in w.d],'hotdots':[],'rings':[w.l[0]]}}; print('line',w.x)
R['mark']={'b':{'box':[-470,-2*L.R-33,208,161],'ink':L.outline([L.ring(0,-L.R),f'|M{L.R} {-L.R}V-10C{L.R} 84 6 128 -104 128','M-104 128h.1'])+L.outline([L.ring(-262,-L.R)]),'dots':[],'rings':[0,-262]}} # the waw and the meem alone
ring=lambda x:L.outline([L.ring(x,-L.R)])[0]
R['face']={'b':{'box':[-470,-2*L.R-33,208,161],'ink':[ring(0),ring(-260),L.outline([f'|M{L.R} {-L.R}V-10C{L.R} 84 6 128 -104 128','M-104 128h.1'])[0]],'dots':[],'rings':[0,-260]}} # the same, in three pieces that can move
json.dump(R,open(H/'comic.json','w'))
