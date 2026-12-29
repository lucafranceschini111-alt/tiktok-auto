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
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1]); CO,IP=(196,214,96),(255,170,190)
    def tit(s,a,c,y=240,fino=99):
        if a<t<fino: targa(d,540,y,s,c,ease((t-a)/.25),60)
    def num(s,a,y=362,c=GI,fino=99):
        if a<t<fino: numero(d,540,y,54,s,c)
    if n in('chi','fine'):
        testo(d,540,250,120,'WHO WINS?' if n=='chi' else "WHO'S NEXT?",GI)
        if n=='chi': targa(d,205,430,'HIPPO',IP,1,60); testo(d,155,570,120,'VS',RO); targa(d,230,705,'CROCODILE',CO,1,60)
    elif n=='ippo': tit('HIPPO',.2,IP); num('OVER 3 TONS!',quando(n,'over')-.05)
    elif n=='zanne':
        b=quando(n,'half')-.10; tit('LOOK INSIDE',.2,IP,240,quando(n,'teeth')-.08); tit('GIANT TEETH',quando(n,'teeth')-.08,IP); num('50 CM / 20 IN',b)
        if t>b: linea(d,g('i.zbase'),g('i.zpunta'),GI,(t-b)/.35)
    elif n=='fondo': b=quando(n,'walks')-.05; tit("CAN'T REALLY SWIM",.25,RO,240,b); tit('WALKS ON THE BOTTOM',b,(120,240,255))
    elif n=='cocco': b=quando(n,'and')-.06; tit('NILE CROCODILE',.2,CO,240,b); num('5 M / 16 FT',quando(n,'five')-.05,362,GI,b); tit('WAITS FOR HOURS',b+.05,GI); num('WITHOUT MOVING',quando(n,'without')-.05,362,BI)
    elif n=='morso': b=quando(n,'when')-.22; e=quando(n,'spins')-.16; tit('ONE OF THE STRONGEST BITES',.2,CO,240,b); tit('IT GRABS...',b+.05,CO,240,e); tit('DEATH ROLL!',e,RO)
    elif n=='scontro': a=quando(n,'attacks')+.02; b=quando(n,'bites')+.06; tit('CROC ATTACKS',a,CO,240,b); tit('LEG BITE!',b,RO)
    elif n=='lotta': a=quando(n,'five')-.08; b=quando(n,'shakes')+.08; e=quando(n,'opens')-.10; tit('TOUGH SKIN',.1,IP,240,b); num('UP TO 5 CM / 2 IN',a,362,GI,b); tit('SHAKEN OFF!',b,GI,240,e); tit('GIANT MOUTH',e,IP)
    elif n=='attacco': a=quando(n,'bite')+.16; b=quando(n,'flies')-.02; e=quando(n,'river')+.10; tit('ONE BITE!',a,RO,240,b); tit('BYE BYE!',b,GI,240,e); tit('SPLASH!',e,(120,240,255))
    elif n=='vince':
        if t>quando(n,'hippo')-.02: testo(d,540,250,150,'HIPPO',GI); testo(d,540,360,60,'WINS!',BI)
    elif n=='vero': a=quando(n,'grass')-.10; b=quando(n,'closest')-.42; e=quando(n,'whales')-.15; f_=quando(n,'dolphins')-.05; tit('CRAZY FACT',.1,BI,240,a); tit('IT EATS GRASS!',a,(150,240,70),240,b); tit('CLOSEST LIVING RELATIVES?',b,GI,240,e); tit('WHALES',e,(120,240,255),240,f_); tit('WHALES & DOLPHINS',f_,(120,240,255))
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
