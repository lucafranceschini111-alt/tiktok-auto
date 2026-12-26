"""monta.py a b uscita : fotogrammi da a a b con grafica e sottotitoli"""
import sys,json,math,subprocess,glob,re,numpy as np
from PIL import Image,ImageDraw,ImageFont
J=json.load(open('tempi.json')); W=json.load(open('parole.json')); FPS=30; D=J[-1]['b']; NF=int(round(D*FPS)); PUN={}
for f in sorted(glob.glob('pezzi*/pun*.json')): PUN.update({int(k):v for k,v in json.load(open(f)).items()})
VF='/home/user/tiktok-auto/font/PixelifySans.ttf'
def F(s,p=700): return ImageFont.truetype('Jersey20.ttf',round(s*1.32))
FT={s:F(s) for s in(34,40,46,52,60,72,76,84,96,120,150)}; PS={s:ImageFont.truetype('PressStart2P.ttf',s) for s in(30,34,44,48,54,104)}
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
def misura(d,x0,x1,y,t,c,k):
    """riga di misura a quadretti che si allunga"""
    if k<=0: return
    a,b=sorted((x0,x1)); a=max(28,a); b=min(1052,b); b=a+(b-a)*ease(k); n=int((b-a)//16)
    for q in(0,1): 
        for j in range(n+1): X=a+j*16; d.rectangle((X-(6 if q==0 else 2)-4*(q==0),y-6-4*(q==0),X+8+4*(q==0),y+6+4*(q==0)),fill=(NE if q==0 else c)+(255,))
    for X in(a,b): d.rectangle((X-10,y-26,X+10,y+26),fill=NE+(255,)); d.rectangle((X-5,y-21,X+5,y+21),fill=c+(255,))
    if k>.5: numero(d,(a+b)/2,y+50,30,t,c)
CUORE=["0110110","1111111","1111111","0111110","0011100","0001000"]; COR=["1000001","1010101","1111111","1111111","1111111"]
def pix(d,x,y,M,q,c):
    w,h=len(M[0])*q,len(M)*q
    for o,cc in((5,NE),(0,c)):
        for r,R in enumerate(M):
            for k,v in enumerate(R):
                if v=='1': X=x-w/2+k*q; Y=y-h/2+r*q; d.rectangle((X-o,Y-o,X+q+o-1,Y+q+o-1),fill=cc+(255,))
def inizio(n): return next(q for q in J if q['n']==n)
def quando(n,parola,j=0): return [w['a'] for w in W if w['n']==n and parola in w['p'].lower()][j]-inizio(n)['a']
def grafica(im,k,T):
    d=ImageDraw.Draw(im,'RGBA'); q=next((q for q in J if T<q['b']),J[-1]); n=q['n']; t=T-q['a']; dd=q['b']-q['a']; P=PUN.get(k,{}); g=lambda a:P.get(a,[540,900,1])
    if n in('chi','fine'):
        k1=pop(t-.0) if n=='chi' else pop(t); 
        testo(d,540,300,120,'WHO WINS?' if n=='chi' else 'WHO\'S NEXT?',GI)
        if n=='chi': 
            s=g('s.centro'); o=g('o.centro'); targa(d,s[0],g('s.pinna')[1]-62,'GREAT WHITE',CI); targa(d,235,o[1]-175,'ORCA',BI); testo(d,860,(s[1]+o[1])/2+0,120,'VS',RO)
    elif n=='squalo':
        a=quando(n,'six'); b=quando(n,'two'); x0,x1=g('s.coda')[0],g('s.naso')[0]; y=g('s.centro')[1]+215
        if t>.25: targa(d,540,330,'GREAT WHITE SHARK',CI,ease((t-.25)/.25),60)
        if t>2.0: misura(d,x0-18,x1,y,'6 m  /  20 ft',GI,(t-2.0)/.45)
        if t>b: numero(d,540,452,54,'2 TONS',BI)
    elif n=='morso':
        a=quando(n,'three'); 
        if t>a: m=int(round(300*ease((t-a)/.9)/5)*5); numero(d,540,322,104,f'{m}',GI); testo(d,540,445,60,'TEETH',BI)
    elif n=='senso':
        f=g('p.centro'); a=quando(n,'electricity'); bt=max(math.exp(-(((t-.15)%.62))*9),0) if t>.15 else 0
        if t>a-.1: targa(d,540,330,'ELECTRIC SENSE',GI,ease((t-a+.1)/.25),60)
        if t>.15: pix(d,f[0]+120,f[1]-120,CUORE,9+int(4*bt),RO)
    elif n=='orca':
        a=quando(n,'eight'); b=quando(n,'six'); c=quando(n,'three')
        if t>.12: targa(d,540,235,'ORCA',BI,ease((t-.12)/.25),60)
        if t>a: misura(d,g('o.coda')[0],g('o.naso')[0],g('o.centro')[1]+150,'8 m  /  26 ft',GI,(t-a)/.45); misura(d,g('s.coda')[0]-14,g('s.naso')[0],g('s.centro')[1]+165,'6 m',CI,(t-a-.3)/.45)
        if t>b: numero(d,540,342,54,'6 TONS',BI) if t<c else numero(d,540,342,54,'3x HEAVIER',GI)
    elif n=='sonar':
        if .93<t: targa(d,540,300,'ECHOLOCATION',CI,ease((t-.93)/.25),60)
        m=g('o.melone'); s=g('s.centro')
        if 1.15<t<2.75: testo(d,m[0]+190,m[1]-50,60,'CLICK!',CI)
        if t>2.75: testo(d,min(900,s[0]+260),s[1]+215,60,'ECHO!',GI)
    elif n=='gruppo':
        a=quando(n,'family'); 
        if t>a-.1: targa(d,540,330,'FAMILY HUNTERS',GI,ease((t-a+.1)/.25),60)
    elif n=='gira':
        if t>.6: targa(d,540,300,'THE FLIP',GI,ease((t-.6)/.25),60)
    elif n=='fermo':
        a=quando(n,'freeze')
        if t>a: targa(d,540,330,'TONIC IMMOBILITY',CI,ease((t-a)/.25),60)
    elif n=='vince':
        a=.95; p=g('o.naso')
        if t>a: testo(d,540,330,150,'ORCA',GI); testo(d,540,440,60,'WINS',BI)
    elif n=='vero':
        a=quando(n,'south')
        if t>a: targa(d,540,330,'SOUTH AFRICA 2023',GI,ease((t-a)/.25),60,True)
        b=quando(n,'under')
        if t>b: numero(d,540,440,54,'< 2 MINUTES',BI)
    elif n=='fuga':
        a=quando(n,'months')
        if t>a-.1: targa(d,540,330,'GONE FOR MONTHS',CI,ease((t-a+.1)/.25),60)
    if n=='sotto' and 0<=t-3.22<.10: d.rectangle((0,0,1080,1920),fill=(255,255,255,int(105*(1-(t-3.22)/.10))))
    sottotitoli(d,T); return im
if __name__=='__main__':
    a,b,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; e=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','30','-i','-','-c:v','libx264','-preset','medium','-crf','16','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709','-threads','2',out],stdin=subprocess.PIPE)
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
