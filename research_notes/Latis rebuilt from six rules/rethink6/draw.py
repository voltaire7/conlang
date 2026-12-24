from PIL import Image, ImageDraw, ImageFont
from core import SH, G
GREEN=(22,163,64); GREY=(120,120,120); INK=(40,40,40)
FT=lambda n:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',n)
def glyph(d,shape,x,y,size,w):
    """lines on a 3x3 grid inside the square x,y,size. No dots: ends are only the round end of the stroke"""
    assert not G.broken(shape); m=size*.16; u=(size-2*m)/2; p=lambda q:(x+m+q[0]*u,y+m+q[1]*u)
    for a,b in shape:
        a,b=p(a),p(b); d.line([a,b],fill=GREEN,width=w)
        for q in(a,b): d.ellipse([q[0]-w/2+.5,q[1]-w/2+.5,q[0]+w/2-.5,q[1]+w/2-.5],fill=GREEN)
def sheet(cells,cols,path,size=150,below=True,title=None,rows=None,label=22,left=None):
    """cells = [(shape, text)]; drawn three times as large, then made small"""
    k=3; n=len(cells); R=-(-n//cols); lab=int(label*1.7); L=left and 190 or 20; top=(70 if title else 20)+(0 if below!='head' else 0)
    W_,H_=L+cols*(size+20)+20,top+R*(size+lab+14)+10
    im=Image.new('RGB',(W_*k,H_*k),'white'); d=ImageDraw.Draw(im)
    if title: d.text((20*k,18*k),title,font=FT(26*k),fill=INK)
    for i,(s,t) in enumerate(cells):
        r,c=divmod(i,cols); x,y=L+c*(size+20),top+r*(size+lab+14); gy=y if below else y+lab
        glyph(d,s,(x+10)*k,gy*k,size*k,int(size*.062*k))
        f=label
        while d.textlength(t,font=FT(f*k))>(size+16)*k: f-=1
        d.text(((x+10+size/2)*k,(y+size+4 if below else y+2)*k),t,font=FT(f*k),fill=INK if below else GREY,anchor='ma')
        if left and c==0: d.text((20*k,(y+size/2)*k),left[r],font=FT(20*k),fill=INK,anchor='lm')
    im.resize((W_,H_),Image.LANCZOS).save(path)
