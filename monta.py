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
    x=max(70,x); b=y0+(y1-y0)*ease(k); m0,m1=min(y0,b),max(y0,b); d.rectangle((x-9,m0,x+9,m1),fill=NE+(255,)); d.rectangle((x-4,m0,x+4,m1),fill=c+(255,))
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
IMPR=[''.join('1' if (lambda q:q<8.3 and int(q+.5)%2==0 and not((x+2*y)%11==3 and 2<q))(math.hypot(x-8,(y-(10 if y<10 else 10))*(.86 if y<10 else .74))) else '0' for x in range(17)) for y in range(22)]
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
# apertura: subito due colpi dello scontro (chele sul muso e botta sul fondo), poi il cartello con la sfida
_f=lambda n,parola,d=0.,j=0:round((inizio(n)['a']+quando(n,parola,j)+d)*FPS)
APRE=[_f('scontro','grab',.12)-12+i for i in range(27)]+[_f('lotta','seabed',.10)-14+i for i in range(28)]
def fonte(k): return APRE[k] if k<len(APRE) else k
def fulmine(d,x,y,q,c): pix(d,x,y,["0001110","0011100","0111000","1111110","0011100","0111000","1100000"],q,c)
def grafica(im,k,T):
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1]); CL=(255,190,70)
    def tit(s,a,c,y=240,fino=99):
        if a<t<fino: targa(d,540,y,s,c,ease((t-a)/.25),60)
    Q=quando; VI=(205,175,255)
    if n=='chi':
        testo(d,540,250,120,'WHO WINS?',GI)
        if k>=len(APRE): targa(d,540,385,'DUNKLEOSTEUS',CL,1,60); testo(d,170,800,120,'VS',RO); targa(d,540,1385,'GIANT SEA SCORPION',BI,1,60)
    elif n=='squadra':
        a=Q(n,'dunk')-.08; b=Q(n,'scorpion')-.08; e=q['b']-q['a']-1.56; tit('PICK YOUR SIDE!',.05,GI)
        if t>a: targa(d,540,385,'TEAM DUNK',CL,ease((t-a)/.18),72 if math.exp(-(t-a)*7)>.31 else 60)
        if t>b: targa(d,540,1385,'TEAM SCORPION',BI,ease((t-b)/.18),72 if math.exp(-(t-b)*7)>.31 else 60)
        if t>e:
            f=min(2,int((t-e)/.52)); v=(t-e)/.52-f; X,Y=170,800; numero(d,X,Y+5,104,str(3-f),BI if v>.25 else GI); R=112; z=max(0,1-v); d.arc((X-R,Y-R,X+R,Y+R),-90,-90+360*z,fill=NE+(255,),width=26); d.arc((X-R+5,Y-R+5,X+R-5,Y+R-5),-90,-90+360*z,fill=GI+(255,),width=16)
    elif n=='dunk': a=Q(n,'teeth')-.35; b=Q(n,'blades')-.25; tit('DUNKLEOSTEUS',.05,CL,240,a); tit('NO TEETH?!',a,BI,240,b); tit('BLADES OF BONE!',b,GI)
    elif n=='scorp':
        a=Q(n,'longer')-.08; b=Q(n,'eighteen')-.3; tit('GIANT SEA SCORPION',.05,VI,240,a); tit('LONGER THAN A MAN!',a,GI,240,b); tit('18-INCH CLAWS!',b,CI)
        if a+.05<t<b-.05 and 's.coda' in P: misura(d,g('s.naso')[0],g('s.coda')[0],g('s.centro')[1]+290,'8 FT / 2.5 m',GI,(t-a-.05)/.4)
    elif n=='scontro': a=Q(n,'grab')+.12; b=Q(n,'slide')-.02; tit('CHARGE!',.1,BI,240,a); tit('GRABS THE FACE!',a,RO,240,b); tit('ARMOR WINS!' if 0 else 'CAN\'T BREAK IT!',b,CL)
    elif n=='lotta': a=Q(n,'into')-.05; b=Q(n,'seabed')+.10; c=Q(n,'flips'); e=Q(n,'tail')+.06; tit('DIRECT HIT!',a,GI,240,b); tit('SLAMMED!',b,RO,240,c); tit('IT FLIPS...',c,VI,240,e); tit('TAIL WHIP!',e,CI)
    elif n=='presa': a=Q(n,'weak')+.16; b=Q(n,'no')-.05; c=Q(n,'claws')-.1; e=Q(n,'dig')+.10; tit('THE WEAK SPOT...',.1,VI,240,a); tit('GOT IT!',a,GI,240,b); tit('NO ARMOR HERE!',b,CL,240,e); tit('SQUEEZE!',e,RO)
    elif n=='vince':
        a=Q(n,'opens')-.02; b=Q(n,'fiftieth')-.25; c=Q(n,'sucks')-.1; e=Q(n,'crunch')+.08; w=Q(n,'dunkle')-.02; tit('CRAZY FACT',.05,BI,240,a); tit('WHOA!',a,RO,240,b); tit('1/50 OF A SECOND!',b,GI,240,c); tit('SUCKED IN...',c,CI,240,e); tit('CRUNCH!',e,RO,240,w)
        if t>w: testo(d,540,250,130,'DUNKLEOSTEUS',GI); testo(d,540,360,72,'WINS!',BI)
    elif n=='fine': tit('SEND THIS TO A FRIEND',.08,GI)
    fl=PUN.get(fonte(k),{}).get('flash',0)
    if fl: d.rectangle((0,0,1080,1920),fill=(255,255,255,int(105*min(1,fl))))
    sottotitoli(d,T); return im
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','19.3','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',out],stdin=subprocess.PIPE)
    # ogni fotogramma dal giro più recente che lo contiene
    DOVE={}
    for giro in sorted(glob.glob('pezzi*/')):
        for f in sorted(glob.glob(giro+'fot-*.json')): z=json.load(open(f)); [DOVE.__setitem__(q,(giro+z['v'],j)) for j,q in enumerate(z['F'])]
    ap=None; k=a
    while k<b:
        f,j=DOVE[fonte(k)]
        if ap is None or ap[0]!=f or ap[1]!=j:
            if ap: p.kill()
            p=subprocess.Popen(['ffmpeg','-loglevel','error','-i',f,'-vf',f'select=gte(n\\,{j})','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE)
        z=p.stdout.read(1080*1920*3)
        if len(z)<1080*1920*3: raise SystemExit(f'manca il fotogramma {k}')
        e.stdin.write(grafica(colore(Image.frombuffer('RGB',(1080,1920),z)),k,k/FPS).tobytes()); k+=1; ap=(f,j+1)
    p.kill()
    e.stdin.close(); e.wait(); print('OK',a,b)
