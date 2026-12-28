"""monta.py a b uscita : fotogrammi da a a b con grafica e sottotitoli"""
import sys,json,math,subprocess,glob,re,numpy as np
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('tempi.json')); W=json.load(open('parole.json')); FPS=30; D=J[-1]['b']; NF=int(round(D*FPS)); PUN={}
for f in sorted(glob.glob('pezzi*/pun*.json')): PUN.update({int(k):v for k,v in json.load(open(f)).items()})
VF='/home/user/tiktok-auto/font/PixelifySans.ttf'
def F(s,p=700): return ImageFont.truetype('Jersey20.ttf',round(s*1.32))
FT={s:F(s) for s in(34,40,46,52,60,72,76,84,96,120,130,140,150)}; PS={s:ImageFont.truetype('PressStart2P.ttf',s) for s in(30,34,44,48,54,104)}
GI,BI,NE,CI,RO=(255,221,51),(255,255,255),(8,14,26),(120,240,255),(255,92,92)
def testo(d,x,y,s,t,c=BI,anc='mm',b=None,al=255): d.text((x,y),t,font=FT[s],fill=c+(al,),anchor=anc,stroke_width=b or max(4,s//11),stroke_fill=NE+(al,))
def numero(d,x,y,s,t,c): d.text((x,y),t,font=PS[s],fill=c+(255,),anchor='mm',stroke_width=max(6,s//8),stroke_fill=NE+(255,))
from PIL import ImageEnhance
def _c(v): x=v/255; y=x*x*(3-2*x); x=x*.55+y*.45; return round(255*min(1,x*1.03))
CUR=[_c(v) for v in range(256)]*3
def colore(im): return ImageEnhance.Color(im.point(CUR)).enhance(1.10)
ease=lambda t:1-(1-min(1,max(0,t)))**3
def pop(t): t=min(1,max(0,t/.22)); return 0 if t<=0 else 1+.18*math.sin(t*math.pi)-(1-t)**2
# sottotitoli: gruppi brevi, mai spezzati a caso
GR=[]; g=[]
for w in W:
    if g and (w['f']!=g[-1]['f'] or w['n']!=g[-1]['n'] or len(' '.join(q['p'] for q in g+[w]))>19 or re.search(r'[.!?]$',g[-1]['p']) or g[-1]['p'].endswith(',') and len(g)>1): GR.append(g); g=[]
    g.append(w)
GR.append(g)
def sottotitoli(d,T):
    for i,g in enumerate(GR):
        fine=min(g[-1]['b']+.35,GR[i+1][0]['a'] if i+1<len(GR) else D)
        if g[0]['a']-.03<=T<fine:
            f=FT[76]; sp=f.getlength(' ')*1.05; P=[re.sub(r'\.\.\.$','…',w['p']).upper() for w in g]; L=[f.getlength(p) for p in P]; tot=sum(L)+sp*(len(P)-1); s=76
            if tot>860: f=FT[72]; s=72; sp=f.getlength(' ')*1.05; L=[f.getlength(p) for p in P]; tot=sum(L)+sp*(len(P)-1)
            x=510-tot/2; att=max([k for k,w in enumerate(g) if w['a']-.03<=T] or [0])
            for k,p in enumerate(P): 
                dy=-9*max(0,1-(T-g[k]['a'])/.12) if k==att else 0; testo(d,x+L[k]/2,1487+dy,s,p,GI if k==att else BI,b=11); x+=L[k]+sp
            return
def targa(d,x,y,t,c,k=1,s=46,num=False):
    if k<=0: return
    f=PS[34] if num else FT[s]; w=f.getlength(t)*min(1,k)/2+26; h=s*.62; x=min(max(x,w+24),1080-w-24)
    d.rectangle((x-w-6,y-h-6,x+w+6,y+h+6),fill=NE+(235,)); d.rectangle((x-w,y-h,x+w,y+h),fill=c+(255,))
    if k>.7: d.text((x,y),t,font=f,fill=NE+(255,),anchor='mm')
ORS_=["00110000000000","01111110000100","11111111111110","11111111111111","11111111111000","01111111110000","01100110110000","01100110110000"]
def misurav(d,x,y0,y1,t,t2,c,k,lato=1):
    """riga di misura verticale con due scritte a fianco"""
    if k<=0: return
    x=max(70,x); b=y0+(y1-y0)*ease(k); d.rectangle((x-9,y0,x+9,b),fill=NE+(255,)); d.rectangle((x-4,y0,x+4,b),fill=c+(255,))
    for Y in(y0,b): d.rectangle((x-30,Y-10,x+30,Y+10),fill=NE+(255,)); d.rectangle((x-25,Y-5,x+25,Y+5),fill=c+(255,))
    if k>.7:
        w=PS[34].getlength(t); X=x+lato*(50+w/2); numero(d,X,(y0+y1)/2-26,34,t,c); numero(d,x+lato*(50+PS[30].getlength(t2)/2),(y0+y1)/2+26,30,t2,BI)
def misura(d,x0,x1,y,t,c,k):
    """riga di misura a quadretti che si allunga"""
    if k<=0: return
    a,b=sorted((x0,x1)); a=max(28,a); b=min(1052,b); b=a+(b-a)*ease(k); n=int((b-a)//16)
    for q in(0,1): 
        for j in range(n+1): X=a+j*16; d.rectangle((X-(6 if q==0 else 2)-4*(q==0),y-6-4*(q==0),X+8+4*(q==0),y+6+4*(q==0)),fill=(NE if q==0 else c)+(255,))
    for X in(a,b): d.rectangle((X-10,y-26,X+10,y+26),fill=NE+(255,)); d.rectangle((X-5,y-21,X+5,y+21),fill=c+(255,))
    if k>.5: numero(d,(a+b)/2,y+50,30,t,c)
OMO=["0011100","0011100","0001000","0111110","1011101","0011100","0010100","0110110"]
ORS_E=["00000111111000","00111111111110","01111111110110","11111111111111","11111111111011","10111111111001","00111001110001","00111001110011"]
CUORE=["0110110","1111111","1111111","0111110","0011100","0001000"]; COR=["1000001","1010101","1111111","1111111","1111111"]
CAI=["00000000000000","00110000000000","01111000000000","11111111111111","11111111101010","11111110000000","11111111111111","01100011000000"]
PES_=["00000000000","01110000110","11111101110","10111111100","11111111100","11111101110","01110000110"]
def pix(d,x,y,M,q,c):
    w,h=len(M[0])*q,len(M)*q
    for o,cc in((5,NE),(0,c)):
        for r,R in enumerate(M):
            for k,v in enumerate(R):
                if v=='1': X=x-w/2+k*q; Y=y-h/2+r*q; d.rectangle((X-o,Y-o,X+q+o-1,Y+q+o-1),fill=cc+(255,))
def inizio(n): return next(q for q in J if q['n']==n)
def quando(n,parola,j=0): return [w['a'] for w in W if w['n']==n and parola in w['p'].lower()][j]-inizio(n)['a']
def linea(d,p,q,c,k):
    """misura inclinata lungo un corno"""
    if k<=0: return
    p,q=np.array(p[:2],float),np.array(q[:2],float); e=p+(q-p)*ease(k); v=(q-p)/np.linalg.norm(q-p); w=np.array([-v[1],v[0]])*24
    for col,l in((NE,20),(c,9)):
        d.line((*p,*e),fill=col+(255,),width=l)
        for z in(p,e): d.line((*(z-w*(1.2 if col==NE else 1)),*(z+w*(1.2 if col==NE else 1))),fill=col+(255,),width=l)
def grafica(im,k,T):
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1]); CO,MA,V8=(196,214,96),(255,190,120),(150,240,70)
    def tit(s,a,c,y=240,fino=99):
        if a<t<fino: targa(d,540,y,s,c,ease((t-a)/.25),60)
    def num(s,a,y=362,c=GI,fino=99):
        if a<t<fino: numero(d,540,y,54,s,c)
    if n in('chi','fine'):
        testo(d,540,250,120,'WHO WINS?' if n=='chi' else "WHO'S NEXT?",GI)
        if n=='chi': targa(d,215,440,'KING COBRA',CO,1,52); testo(d,165,585,120,'VS',RO); targa(d,215,725,'MONGOOSE',MA,1,52)
    elif n=='cob':
        b=quando(n,'longest')-.05; tit('KING COBRA',.2,CO,240,b); tit('LONGEST VENOMOUS SNAKE',b,CO); num('5.5 M / 18 FT',quando(n,'eighteen')-.05)
    elif n=='occhi': a=quando(n,'third')-.1; b=quando(n,'look')-.10; tit('IT STANDS UP',quando(n,'lift')-.1,CO,240,a); tit('1/3 OF ITS BODY',a,GI,240,b); tit('EYE TO EYE WITH YOU',b,RO)
    elif n=='ven':
        a=quando(n,'venom')-.05; b=quando(n,'twenty')-.05; e=quando(n,'elephant')-.05; tit('ONE BITE',.15,CO,240,a); tit('DEADLY VENOM',a,V8)
        if b<t<e:
            m=int(min(1,(t-b)/.7)*20); numero(d,540,345,54,f'{m} PEOPLE',GI)
            for j in range(m): pix(d,540+(j%10-4.5)*62,430+(j//10)*78,OMO,6,BI)
        if t>=e: numero(d,540,345,54,'1 ELEPHANT',GI); pix(d,540,480,ORS_E,int(9+7*pop(t-e)),(170,186,204))
    elif n=='man': b=quando(n,'insanely')-.12; tit('MONGOOSE',.2,MA,240,b); num('UNDER 2 KG / 4 LB',quando(n,'less')-.05,362,GI,b); tit('INSANELY FAST',b,RO)
    elif n=='scudo':
        a=quando(n,'cobra')-.1; b=quando(n,'immune')-.15; e=quando(n,'hard')-.1; tit('ITS SECRET',.15,MA,240,a); tit("VENOM CAN'T LOCK ON",a,V8,240,b); tit('NOT IMMUNE...',b,BI,240,e); tit('BUT HARD TO STOP',e,GI)
    elif n=='scontro': a=quando(n,'cobra')-.05; b=quando(n,'misses')-.03; tit('COBRA STRIKES',a,CO,240,b); tit('MISSED!',b,RO)
    elif n=='lotta':
        a=quando(n,'hit')+.08; b=quando(n,'bites')-.05; e=quando(n,'jumps')-.05; tit('STRIKE NUMBER 2',.1,CO,240,quando(n,'fangs')-.15); tit('STRIKE NUMBER 3',quando(n,'fangs')-.15,CO,240,a); tit('ONLY FUR!',a,GI,240,b); tit('MONGOOSE BITES BACK',b,MA,240,e); tit('AND JUMPS AWAY',e,GI)
    elif n=='attacco':
        a=quando(n,'one')-.05; b=quando(n,'grabs')+.02; tit('COBRA SLOWS DOWN',.15,CO,240,a); tit('LAST STRIKE',a,RO,240,b); tit('HEAD GRAB!',b,GI)
    elif n=='vince':
        if t>quando(n,'mongoose')-.02: testo(d,540,250,150,'MONGOOSE',GI); testo(d,540,360,60,'WINS... MOST OF THE TIME',BI)
    elif n=='vero':
        a=quando(n,"isn't")-.05; b=quando(n,'scientific')-.12; c_=quando(n,'snake')-.05; e=quando(n,'because')-.10; f_=quando(n,'even',1)-.05; tit('CRAZY FACT',.1,BI,240,a); tit('NOT A REAL COBRA',a,RO,240,b); tit('OPHIOPHAGUS',b,CO,240,e); num('= SNAKE EATER',c_,362,GI,e); tit('IT EATS SNAKES',e,CO,240,f_); tit('EVEN COBRAS!',f_,RO)
    fl=P.get('flash',0)
    if fl: d.rectangle((0,0,1080,1920),fill=(255,255,255,int(105*min(1,fl))))
    sottotitoli(d,T); return im
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',out],stdin=subprocess.PIPE)
    # ogni fotogramma dal giro più recente che lo contiene
    DOVE={}
    for giro in sorted(glob.glob('pezzi*/')):
        for f in sorted(glob.glob(giro+'fot-*.json')): z=json.load(open(f)); [DOVE.__setitem__(q,(giro+z['v'],j)) for j,q in enumerate(z['F'])]
    ap=None; k=a
    while k<b:
        f,j=DOVE[k]
        if ap is None or ap[0]!=f or ap[1]!=j:
            if ap: p.kill()
            p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',f,'-vf',f'select=gte(n\\,{j})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        z=p.stdout.read(1080*1920*3)
        if len(z)<1080*1920*3: raise SystemExit(f'manca il fotogramma {k}')
        e.stdin.write(grafica(colore(Image.frombuffer('RGB',(1080,1920),z)),k,k/FPS).tobytes()); k+=1; ap=(f,j+1)
    p.kill()
    e.stdin.close(); e.wait(); print('OK',a,b)
