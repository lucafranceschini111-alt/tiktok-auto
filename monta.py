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
# apertura: subito due colpi dello scontro (salto dal ramo e zampate), poi il cartello con la sfida
_f=lambda n,parola,j=0:round((inizio(n)['a']+quando(n,parola,j))*FPS)
APRE=[_f('scontro','slams')+4-12+i for i in range(29)]+[_f('attacco','tail')+1-12+i for i in range(29)]
def fonte(k): return APRE[k] if k<len(APRE) else k
def fulmine(d,x,y,q,c): pix(d,x,y,["0001110","0011100","0111000","1111110","0011100","0111000","1100000"],q,c)
def grafica(im,k,T):
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1]); CL,CI_=(255,190,70),(205,175,255)
    def tit(s,a,c,y=240,fino=99):
        if a<t<fino: targa(d,540,y,s,c,ease((t-a)/.25),60)
    if n=='chi':
        testo(d,540,250,120,'WHO WINS?',GI)
        if k>=len(APRE): targa(d,760,385,'GIGANOTOSAURUS',CL,1,60); testo(d,215,560,120,'VS',RO); targa(d,745,1235,'SPINOSAURUS',BI,1,60)
    elif n=='squadra':
        a=quando(n,'giga')-.08; b=quando(n,'spino')-.08; e=max(a+.5,q['b']-q['a']-1.56); tit('PICK YOUR SIDE!',.05,GI)
        if t>a: targa(d,760,385,'TEAM GIGA',CL,ease((t-a)/.18),72 if math.exp(-(t-a)*7)>.31 else 60)
        if t>b: targa(d,745,1235,'TEAM SPINO',BI,ease((t-b)/.18),72 if math.exp(-(t-b)*7)>.31 else 60)
        if t>e:
            f=min(2,int((t-e)/.52)); v=(t-e)/.52-f; X,Y=215,560; numero(d,X,Y+5,104,str(3-f),BI if v>.25 else GI); R=112; z=max(0,1-v); d.arc((X-R,Y-R,X+R,Y+R),-90,-90+360*z,fill=NE+(255,),width=26); d.arc((X-R+5,Y-R+5,X+R-5,Y+R-5),-90,-90+360*z,fill=GI+(255,),width=16)
    elif n=='giga':
        a=quando(n,'forty')-.1; b=quando(n,'maybe')-.1; e=quando(n,'thirty')-.05; tit('GIGANOTOSAURUS',.1,CL,240,a); tit('LONGER THAN A BUS!',a,GI,240,b); tit('HOW FAST?',b,BI,240,e); tit('30 MILES PER HOUR!',e,CI)
        if a+.15<t<b+.1 and 'g.coda' in P: y=max(g('g.piedes')[1],g('g.pieded')[1])+70; misura(d,g('g.coda')[0],g('g.naso')[0],y,'45 FT / 14 m',GI,(t-a-.15)/.6)
    elif n=='denti':
        a=quando(n,'flat')-.1; b=quando(n,'slice')+.08; tit('LOOK AT THOSE TEETH...',.1,CL,240,a); tit('FLAT BLADES!',a,GI,240,b); tit('SLICE!',b,RO)
    elif n=='spino':
        a=quando(n,'even')-.1; b=quando(n,'sail')-.15; e=quando(n,'grown')-.1; tit('SPINOSAURUS',.1,CI_,240,a); tit('EVEN LONGER!',a,GI,240,b); tit('GIANT SAIL!',b,CI,240,e); tit('AS TALL AS A MAN!',e,GI)
        if a+.1<t<b and 's.coda' in P: y=g('s.centro')[1]+230; misura(d,g('s.coda')[0],g('s.naso')[0],y,'UP TO 50 FT / 15 m',GI,(t-a-.1)/.5)
        if t>b+.45 and 's.vela' in P: x0,y0=g('s.velag')[:2]; x1,y1=g('s.vela')[:2]; X=x1-300; misurav(d,X,y0,y1,'6 FT','1.8 m',GI,min(.69,(t-b-.45)/.5),-1)
        if t>e+.05 and 's.vela' in P: h=abs(y0-y1); q_=max(4,round(h/8*min(1,pop(t-e-.05)))); pix(d,X-95,max(y0,y1)-4*q_,OMO,q_,CI); numero(d,max(170,X-70),min(y0,y1)-64,34,'6 FT',GI)
    elif n=='fiume':
        a=quando(n,'crocodile')-.1; b=quando(n,'fish')+.06; e=quando(n,'tail')-.1; f=quando(n,'huge')-.1; tit('SECRET WEAPONS...',.05,CI_,240,a); tit('CROCODILE JAWS!',a,GI,240,b); tit('SNAP!',b,RO,240,e); tit('AND THE TAIL?',e,BI,240,f); tit('A GIANT PADDLE!',f,GI)
    elif n=='scontro': h1=quando(n,'slashes')+.16; h2=quando(n,'claws')-.10; c_=quando(n,'giganoto')-.1; b=quando(n,'slams')+.14; tit('WHAT IF THEY FOUGHT?',.1,BI,240,h1); tit('SLASH!',h1,GI,240,h1+.9); tit('HUGE CLAWS...',h1+.9,CI_,240,h2); tit('SLASH AGAIN!',h2,GI,240,c_); tit('GIGA CHARGES...',c_,CL,240,b); tit('DIRECT HIT!',b,CI)
    elif n=='lotta': a=quando(n,'grabs')+.06; z_=quando(n,'breaks')-.1; b=quando(n,'once')+.06; e=quando(n,'twice')+.22; tit('NOT OVER YET...',.05,CI_,240,a); tit('GRABS THE NECK!',a,CI,240,z_); tit('GIGA BREAKS FREE!',z_,CL,240,b); tit('ONE!',b,GI,240,e); tit('TWO!',e,GI,240,e+.7); tit('BRUTAL BITES!',e+.7,CI)
    elif n=='attacco': a=quando(n,'spins')-.1; b=quando(n,'whips')-.1; e=quando(n,'tail')+.02; f=quando(n,'down')+.06; tit('WAIT...',.05,CI_,240,a); tit('IT SPINS AROUND...',a,BI,240,b); tit('GIANT TAIL...',b,CI_,240,e); tit('WHAM!',e,GI,240,f); tit('GIGA IS DOWN!',f,CI)
    elif n=='vero':
        N=[quando(n,'first')-.10,quando(n,'destroyed')-.10,quando(n,'bombs')+.10,quando(n,'world')-.05]; tit('CRAZY FACT',.1,BI,240,N[0]); tit('THE VERY FIRST BONES',N[0],GI,240,N[1]); tit('MUNICH, 1944',N[1],CI,240,N[2]); tit('BOOM!',N[2],RO,240,N[2]+.9); tit('GONE FOREVER!',N[2]+.9,GI)
    elif n=='vince':
        b=quando(n,'giganoto')+.02; w=quando(n,'water')-.3; z_=quando(n,'spino')-.02; e=quando(n,'did')+.05
        if t<b: testo(d,540,250,120,'WHO WINS?',GI)
        elif t<w: testo(d,540,250,120,'GIGANOTOSAURUS',GI); testo(d,540,360,60,'WINS ON LAND!',BI)
        elif t<z_: tit('IN DEEP WATER?',w,CI)
        else: tit('SPINOSAURUS!',z_,CI)
        if t>e: targa(d,540,1350,'DID YOU PICK RIGHT?',BI,ease((t-e)/.2),60)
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
