import sys,math
from PIL import Image,ImageDraw,ImageOps,ImageEnhance
from profilo2 import _c
O=1080; q=20; N=54
FOG=dict(leone=('#7a45e0','#9a6bf2'),aquila=('#e23b3b','#f4635a'),rana=('#ff8c1c','#ffab45'))
def rgb(h): return tuple(int(h[i:i+2],16) for i in(1,3,5))
def quadro(n,L,scala,spec):
    im=Image.new('RGB',(540,540),rgb(FOG[n][0])); d=ImageDraw.Draw(im)
    for i in range(27):
        for j in range(27):
            a=math.atan2(j-13,i-13)
            if int((a/math.pi+1)*9)%2: d.rectangle((i*q,j*q,i*q+q-1,j*q+q-1),fill=rgb(FOG[n][1]))
    t=Image.open(f'profilo/t-{n}.png').convert('RGBA'); t=t.crop(t.getbbox()); 
    if spec: t=ImageOps.mirror(t)
    r=scala*540/max(t.size); return im,t.resize((round(t.width*r),round(t.height*r)),Image.LANCZOS)
def fai():
    F=Image.new('RGB',(O,O)); d=ImageDraw.Draw(F)
    for n,x,y,sp,sc,cx,cy in(('leone',0,0,True,.86,290,292),('aquila',540,0,False,.82,O-280,290),('rana',540,540,False,.72,O-262,O-262)):
        bg,t=quadro(n,O,sc,sp); X=int(cx-t.width/2)-x; Y=int(cy-t.height/2)-y; om=Image.new('RGBA',bg.size); s=Image.new('RGBA',t.size,(8,14,26,255)); s.putalpha(t.getchannel('A'))
        for a in range(-10,11,10):
            for b in range(-10,11,10): bg.paste(s,(X+a,Y+b),s)
        bg.paste(t,(X,Y),t); F.paste(bg,(x,y))
    o=Image.open('profilo/orca-1080.png').convert('RGB'); o=o.crop((150,60,1010,920)).resize((540,540),Image.LANCZOS); o=ImageEnhance.Color(o.point([_c(v) for v in range(256)]*3)).enhance(1.15); F.paste(o,(0,540))
    d=ImageDraw.Draw(F); NE=(8,14,26); GI=(255,221,51); d.rectangle((530,0,549,O),fill=NE); d.rectangle((0,530,O,549),fill=NE)
    P=["01110","11011","00011","00110","00100","00000","00100"]; P=["0111110","1110111","1100011","0000111","0001110","0011100","0011100","0000000","0011100","0011100"]
    for i in range(N):
        for j in range(N):
            r=math.hypot(i+.5-27,j+.5-27); c=None
            if r>25: c=GI
            elif r>24: c=NE
            elif r<5.9: c=GI
            elif r<7.0: c=NE
            if c: d.rectangle((i*q,j*q,i*q+q-1,j*q+q-1),fill=c)
    k=16
    for r,R in enumerate(P):
        for c,v in enumerate(R):
            if v=='1': X=540-3.5*k+c*k; Y=540-5*k+r*k; d.rectangle((X,Y,X+k-1,Y+k-1),fill=NE)
    F.save('profilo/profilo-animali.png'); return F
F=fai(); S=Image.new('RGB',(900,620),'white'); S.paste((18,18,18),(620,0,900,620))
for s,x,y in((580,20,20),(200,660,30),(110,700,280),(48,730,450)):
    a=F.resize((s,s),Image.LANCZOS); m=Image.new('L',(s*4,s*4)); ImageDraw.Draw(m).ellipse((0,0,s*4-1,s*4-1),fill=255); S.paste(a,(x,y),m.resize((s,s),Image.LANCZOS))
S.save('/tmp/claude-0/s/212487285059/scratchpad/pr.png')
