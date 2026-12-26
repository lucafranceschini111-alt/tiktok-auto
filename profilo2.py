import sys,math
from PIL import Image,ImageDraw,ImageEnhance
def _c(v): x=v/255; y=x*x*(3-2*x); x=x*.45+y*.55; return round(255*min(1,x*1.04))
def fai(n,L,out=1080):
    im=Image.open(f'profilo/{n}-{L}.png').convert('RGB').resize((out,out),Image.LANCZOS); im=ImageEnhance.Color(im.point([_c(v) for v in range(256)]*3)).enhance(1.15)
    d=ImageDraw.Draw(im); q=out//54; c=(out/2,out/2) # cornice a quadretti
    for i in range(54):
        for j in range(54):
            r=math.hypot(i+.5-27,j+.5-27)
            if r>25.0: d.rectangle((i*q,j*q,i*q+q-1,j*q+q-1),fill=(255,221,51))
            elif r>24.0: d.rectangle((i*q,j*q,i*q+q-1,j*q+q-1),fill=(8,14,26))
    im.save(f'profilo/{n}-finale.png'); return im
if __name__=='__main__':
    L=int(sys.argv[1]); N=sys.argv[2:]; F=Image.new('RGB',(560*len(N),620),'white'); F.paste((18,18,18),(0,470,560*len(N),620))
    for k,n in enumerate(N):
        im=fai(n,L)
        for s,x,y in((440,30,15),(110,60,490),(48,260,520)):
            a=im.resize((s,s),Image.LANCZOS); m=Image.new('L',(s*4,s*4)); ImageDraw.Draw(m).ellipse((0,0,s*4-1,s*4-1),fill=255); F.paste(a,(560*k+x,y),m.resize((s,s),Image.LANCZOS))
    F.save(f'/tmp/claude-0/s/212487285059/scratchpad/pr.png')
