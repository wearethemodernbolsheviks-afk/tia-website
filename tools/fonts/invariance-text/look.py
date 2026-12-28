import sys; from PIL import Image,ImageDraw
from pen import *; import latin
def poly(r,s,ox,oy):
    out=[]; n=len(r)
    for i in range(n):
        x,y,o=r[i]
        if o: out.append((ox+x*s,oy-y*s))
        else:
            a,b=r[i-1],r[(i+1)%n]
            for k in range(1,8): t=k/8; out.append((ox+s*((1-t)**2*a[0]+2*t*(1-t)*x+t*t*b[0]),oy-s*((1-t)**2*a[1]+2*t*(1-t)*y+t*t*b[1])))
    return out
def draw(im,txt,x,y,size,wt=400,m=0,col=255,G=latin.G):
    s=size/1000*2; d=ImageDraw.Draw(im); X=x*2
    for ch in txt:
        if ch==' ': X+=lerp(250,600,m)*s; continue
        p=Pen(wt,m); G[ch](p)
        for r in p.c:
            d.polygon(poly(r,s,X,y*2),fill=col if area(r)<0 else 12)
        X+=p.w*s
if __name__=='__main__':
    im=Image.new('L',(3400,2800),12); y=130
    for wt,m,L in((400,0,('hamburgefonstiv dbpqgy','Waxy bodkins week')),(800,0,('hamburgefonstiv dkx','BDEKPQRWXYZ 1234')),(400,1,('BDKPQRSWXYZ 0123','abdikmprtwxyz'))):
        for t in L: draw(im,t,20,y,150,wt,m); y+=205
    draw(im,'The two words we were waiting for would do while the workers walked down and paid.',20,y,42); y+=50
    draw(im,'The two words we were waiting for would do while the workers walked down and paid.',20,y,21)
    im.resize((1700,1400),Image.LANCZOS).save('/tmp/it.png')
