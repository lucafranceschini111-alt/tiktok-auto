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
def grafica(im,k,T):
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1]); GO,OR=(176,190,214),(255,176,92)
    def tit(s,a,c,y=330,fino=99): 
        if a<t<fino: targa(d,540,y,s,c,ease((t-a)/.25),60)
    def num(s,a,y=452,c=BI,fino=99): 
        if a<t<fino: numero(d,540,y,54,s,c)
    if n in('chi','fine'):
        testo(d,540,250,120,'WHO WINS?' if n=='chi' else "WHO'S NEXT?",GI)
        if n=='chi': targa(d,300,640,'POLAR BEAR',GO,1,52); testo(d,165,790,120,'VS',RO); targa(d,190,935,'WALRUS',OR,1,52)
    elif n=='orso': tit('POLAR BEAR',.25,GO); num('500+ KG / 1100 LB',quando(n,'over'),452,GI)
    elif n=='naso':
        tit('SUPER NOSE',.35,GO,240); a=quando(n,'under')-.1; s_,b_=g('s.su'),g('s.giu')
        if t>a: misurav(d,s_[0],s_[1],b_[1],'1 METER','3.3 FEET',GI,(t-a)/.35)
    elif n=='nuota':
        a=quando(n,'one'); tit('GREAT SWIMMER',.2,GO,330,a)
        if t>a: k_=min(9,1+int((t-a)/.20)); targa(d,540,330,f'DAY {k_}',GO if k_<9 else GI,1,60)
        num('687 KM / 427 MILES',a+1.75,452,GI)
    elif n=='tric':
        tit('WALRUS',.2,OR,240); a=quando(n,'one'); num('1500 KG / 3300 LB',a,362,GI); a=quando(n,'three')-.05
        for q_ in range(3):
            b_=t-a-q_*.18
            if b_>0: X=540+(q_-1)*220; e_=ease(b_/.22); Q=int(88*e_); H=int(60*e_); d.rectangle((X-Q-6,520-H-6,X+Q+6,520+H+6),fill=NE+(235,)); d.rectangle((X-Q,520-H,X+Q,520+H),fill=GO+(255,)); pix(d,X,520,ORS_,max(2,int(10*e_)),(255,255,255))
    elif n=='zanne':
        if t<1.86:
            tit('THE TUSKS',.15,OR,240); s_,b_=g('t.radice'),g('t.zannad'); a=quando(n,'one')-.2
            if t>a: misurav(d,s_[0]-95,s_[1],b_[1],'1 METER','3.3 FEET',GI,(t-a)/.35,-1)
        else: tit('ICE HOOKS',2.48,OR,330)
    elif n=='pelle':
        a=quando(n,'huge')-.1; tit('TOUGH SKIN',.45,OR,240,a); num('4 CM / 1.6 IN',quando(n,'four'),362,GI,a); tit('THICK FAT',a,GI,240); num('UP TO 15 CM / 6 IN',a+.3,362,GI)
    elif n=='scontro': a=quando(n,'but'); tit('THE CHARGE',1.34,GO,240,a); tit("DOESN'T MOVE",a+.35,OR,240)
    elif n=='attacco': tit('SKIN TOO THICK',.45,GO,240,1.95); tit('TUSK STRIKE',3.02,OR,240)
    elif n=='vince':
        if t>1.05: testo(d,540,250,140,'WALRUS',GI); testo(d,540,355,60,'WINS!',BI)
    elif n=='vero':
        tit('SMART BEARS',.1,GO,240,1.05); tit('ICE THROWER',1.1,GO,240,4.06); a=quando(n,'rare')-.1; tit('REAL STUDY',4.3,GO,240,a); tit('RARE BUT REAL',a,GI,240)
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
