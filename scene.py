from mondo import *
import mondo as W, ghiottone as FE, tasso as IE
PAR=json.load(open(QUI+'/parole.json'))
def quando(n,parola,j=0): return [w['a'] for w in PAR if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
ZA=('as','ad','ps','pd')
def zampa_(x,y,k):
    x=x or dict(x=0,z=0,a=0); y=y or dict(x=0,z=0,a=0); fx,fy='fk' in x,'fk' in y; o={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in('x','z','a','y')}
    if not(fx or fy): return o
    mx=(x.get('mix',1.) if fx else 0.); my=(y.get('mix',1.) if fy else 0.); a=x['fk'] if fx else y['fk']; b=y['fk'] if fy else x['fk']; o['fk']=tuple(i*(1-k)+j*k for i,j in zip(a,b)); u,v=x.get('apri',0) if fx else y.get('apri',0),y.get('apri',0) if fy else x.get('apri',0); o['apri']=u*(1-k)+v*k; o['mix']=mx*(1-k)+my*k; return o
def miscela(a,b,k):
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if q in('codaw','codaf','codav','t'): o[q]=x if x is not None else y
        elif q in('tro','troz'): x=x or [0]*NT; y=y or [0]*NT; o[q]=[i*(1-k)+j*k for i,j in zip(x,y)]
        elif q in ZA: o[q]=zampa_(x,y,k)
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def zompo(t,t0,t1): u=(t-t0)/(t1-t0); return 4*u*(1-u) if 0<u<1 else 0.
def urto(t,t0,v=6.): return math.exp(-max(0,t-t0)*v)*(t>=t0)
def traccia(t,L):
    if t<=L[0][0]: return np.array(L[0][1:],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=ls(t,a[0],b[0]); return np.array(a[1:],float)*(1-k)+np.array(b[1:],float)*k
    return np.array(L[-1][1:],float)
from tasso import fermo,andatura
def su(k,t,ps,pd,**x):
    """in piedi sulle zampe dietro: k 0..1 ; ps/pd = angolo della zampa davanti sinistra/destra"""
    b=fermo(t); o=dict(t=t,pitch=1.02*k,dz=.02*k+b['dz']*(1-k),dx=.10*k,sch1=-.10*k,sch2=-.16*k,collo=-.50*k,testa=-.42*k,coda=.25*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=a,mix=ls(k,0,.35),apri=a[3] if len(a)>3 else .1)
    o['ps']=dict(x=.02*k,z=0,a=0,y=.05*k); o['pd']=dict(x=.16*k,z=0,a=0,y=-.05*k); o.update(x); return o
def zampata(e):
    """e tempo dall'inizio del colpo -> angoli (omero,avambraccio,mano,apertura): alza, colpisce, torna"""
    c=ls(e,-.30,-.06); g=ls(e,-.03,.13); r=ls(e,.22,.60); v0=np.array([.35,.75,-.5,.12]); v1=np.array([1.75,.95,.35,.45]); v2=np.array([.95,.05,-.55,-.35]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return v+(v0-v)*r
def CAM_(): return np.array(W.CAM.location)
SL,SI=1.0,.86
def corpo(B,k,p,c,yaw=0.,giro=None,sc=1.):
    """animale messo per il centro del corpo, cosi' puo' girare su se stesso in aria"""
    G=giro if giro is not None else np.eye(3); return B.posa(k,p,A(*c)-G@(rz(yaw)@A(0,0,B.M.H)*sc),yaw=yaw,sc=sc,giro=G)
def verso(d,davanti=(0,-1,0)):
    """orientamento che porta -z lungo d"""
    z=-U(*d); x=np.cross(np.array(davanti,float),z); x/=np.linalg.norm(x); return np.stack([x,np.cross(z,x),z],1)
CT,CGH=IE.H*SI,FE.H*SL
def terra(x,y=0.,z=0.,sc=None): return A(x,y,(CT if sc is None else FE.H*sc)+z)
def fermo_(t,**x): return {**fermo(t),'t':t,'codaamp':.30,'bocca':.05,**x}
def basso(t): return {**fermo(t),'t':t,'dz':-.11+.008*math.sin(t*3),'collo':-.16,'testa':.24,'sch1':.04,'bocca':.35,'codaamp':.5,'coda':-.2}
def bassoi(t): return {**fermo(t),'t':t,'dz':-.07+.008*math.sin(t*3),'collo':-.06,'testa':.16,'bocca':.45+.12*math.sin(t*9),'codaamp':.5,'coda':-.5}
def corre(t,v=1.): return {**andatura('galoppo',t*v),'t':t,'bocca':.45}
def cammina(t,v=1.): return {**andatura('passo',t*v),'t':t,'bocca':.04}
VOLO=lambda t:dict(t=t,**{'as':dict(fk=(1.20,.35,-.3),apri=.12),'ad':dict(fk=(1.05,.45,-.3),apri=.12),'ps':dict(fk=(-.85,-.35,-.5),apri=.08),'pd':dict(fk=(-.70,-.45,-.5),apri=.08)},collo=-.05,testa=.18,bocca=.75,coda=.5)
PRESA=lambda t:dict(t=t,**{'as':dict(fk=(.62,.25,.1),apri=.60),'ad':dict(fk=(.50,.35,.1),apri=.60),'ps':dict(fk=(.30,.35,.1),apri=.55),'pd':dict(fk=(.15,.45,.1),apri=.55)},collo=-.10,testa=-.15,bocca=.55,coda=.3,codav=9.,codaamp=.5)
AGITA=lambda t,k=1.:dict(t=t,**{'as':dict(fk=(.7+.6*k*math.sin(t*15),.4,0),apri=.25),'ad':dict(fk=(.5+.6*k*math.sin(t*14+2),.5,0),apri=.25),'ps':dict(fk=(-.2+.6*k*math.sin(t*13+1),-.2,0),apri=.25),'pd':dict(fk=(.1+.6*k*math.sin(t*16+3),-.1,0),apri=.25)},collo=.1,testa=.1,bocca=.7,coda=.2,codav=12.,codaamp=.6)
# ---- lo scontro: tasso a sinistra ('i'), ghiottone a destra ('l'), si combatte lungo x ----
XI1,XL1=1.45,3.95; XI2,XL2=1.00,4.15; MID=2.55; XP=3.05
def tempi_s(): return quando('scontro','leaps')-.30,quando('scontro','lands')+.10
def iena_s(t):
    """il tasso carica per primo e si ritrova il ghiottone addosso"""
    tl,tb=tempi_s(); tc=quando('scontro','charges')-.30; v=IE.VEL['galoppo']*SI*.72; x0=-.80; tp=tb-(1.0-x0)/v
    p=miscela(bassoi(t),{**corre(t,.72),'bocca':.75},ls(t,tp-.12,tp+.10)); gr=ls(t,tc-.3,tc)*(1-ls(t,tp-.1,tp+.05)); p=miscela(p,{**bassoi(t),'dz':-.12,'bocca':.95,'testa':.34,'collo':.06,'coda':-.9},gr*.9)
    if t<tb: return p,terra(x0+v*max(0,t-tp),-.12),0.,None
    s=t-tb; k=ls(s,0,.24); return miscela(p,AGITA(t,mix(1.,.45,ls(s,.5,1.6))),ls(s,0,.12)),A(1.0+(XI1-1.0)*(1-math.exp(-s*4.5)),-.12,mix(CT,.22,ls(s,.02,.24))+.05*zompo(s,.24,.40)),0.,rx(-1.42*k)
def leo_s(t):
    """il ghiottone salta e piomba sul tasso, poi si stacca all'indietro"""
    tl,tb=tempi_s(); c0=terra(XP,0,0,SL); cb=A(1.38,-.10,.98)
    if t<tl: ca=ls(t,tl-.34,tl-.08); return miscela({**basso(t),'bocca':.35+.4*ls(t,tl-1.5,tl-1.1)*(1-ls(t,tl-.8,tl-.5))},{**basso(t),'dz':-.20,'pitch':.14,'collo':-.04,'bocca':.3},ca),c0+A(.10*ca,0,0),math.pi,None
    if t<tb: u=(t-tl)/(tb-tl); c=(c0+A(.10,0,0))*(1-u)+cb*u+A(0,0,1.15*4*u*(1-u)); return miscela(miscela(basso(t),VOLO(t),ls(u,0,.18)),PRESA(t),ls(u,.72,1.)),c,math.pi,ry(-mix(.70,-.60,ls(u,0,.85))*ls(u,0,.12)*(1-.5*ls(u,.85,1)))
    s=t-tb; ta=.66
    if s<ta: u=s/ta; e=terra(XL1-.30,0,0,SL); k=ls(u,.72,1.); c=cb*(1-u)+e*u+A(0,0,.42*4*u*(1-u)); return miscela(miscela(PRESA(t),VOLO(t),ls(u,.05,.3)),basso(t),k),c,math.pi,ry(.30*(1-ls(u,0,.5))-.16*math.sin(math.pi*u))
    s-=ta; k=math.exp(-s*4); return {**basso(t),'dz':-.11-.07*k,'bocca':.45+.35*ls(s,.4,.6)*(1-ls(s,1.3,1.7))},terra(XL1-.30*k,0,0,SL),math.pi,None
def tempi_l(): return quando('lotta','twists'),quando('lotta','back')+.03,quando('lotta','left')+.03,quando('lotta','right')+.27,quando('lotta','right')+1.02
def iena_l(t):
    """da schiena a terra gira dentro la sua pelle, si rialza e azzanna"""
    tu,tm,h1,h2,h3=tempi_l(); al=ls(t,tu-.12,tu+.36); XM=2.00; p=miscela(AGITA(t+3,.45),bassoi(t),al); p['pelle']=1.5*math.sin(math.pi*ls(t,tu-.15,tu+.55)); lu=ls(t,tm-.24,tm); p=miscela(p,{**bassoi(t),'dz':-.02,'bocca':1.0,'collo':.10,'testa':.14,'ps':dict(x=-.10,z=0,a=-.3),'pd':dict(x=-.06,z=0,a=-.2),'as':dict(x=.14,z=.03,a=0),'ad':dict(x=.08,z=.10*(1-lu),a=0)},ls(t,tm-.36,tm-.08))
    s=t-tm; sc=ls(s,-.02,.05)*(1-ls(s,.86,1.0)); p=miscela(p,{**bassoi(t),'bocca':.22,'collo':.06,'testa':.06,'testaz':.42*math.sin(s*15),'colloz':.26*math.sin(s*15-.5),'dz':-.05,'piega':.10*math.sin(s*15-1)},sc)
    x=XI1+(XM-XI1)*lu-.34*ls(s,.05,.9); x+=.42*ls(t,h1-1.25,h1-.35)
    im1,im2,im3=[math.exp(-max(0,t-h)*5)*(t>h) for h in(h1,h2,h3)]; b=lambda h:(1-math.exp(-max(0,t-h)*5))*(t>h); x-=.20*b(h1)+.22*b(h2)+.72*b(h3)
    p=miscela(p,{**bassoi(t),'collo':.05,'testa':.10},ls(t,h1-.5,h1-.2)*(1-ls(t,h3+.75,h3+1.1))); p['testaz']=p.get('testaz',0)+.95*im1*min(1,(t-h1)/.05)-.95*im2*min(1,max(0,t-h2)/.05)+.8*im3; p['testax']=p.get('testax',0)+.35*im1-.35*im2+.4*im3; p['collo']=p.get('collo',0)-.25*im3
    ca=ls(t,h3,h3+.20)*(1-ls(t,h3+.62,h3+1.05)); p=miscela(p,AGITA(t,.6),ca*.8); gi=2*math.pi*ls(t,h3,h3+.80); x+=(XI2-(XI1+(XM-XI1)-.34+.42-1.14))*ls(t,h3+.4,h3+1.2)
    G=rx(-1.42*(1-al)) if al<1 else rx(gi) if h3<t<h3+.80 else None; return p,A(x,-.12,mix(.22,CT,al)-.16*ca),0.,G
def leo_l(t):
    tu,tm,h1,h2,h3=tempi_l(); s=t-tm; tf=tm+.92
    if t<tf:
        k=ls(s,0,.07); w=math.sin(s*15-.7); p=miscela({**basso(t),'bocca':.6*ls(t,.2,.5)},{**basso(t),'bocca':.95,'testa':.45,'collo':.16,'testaz':.45,'colloz':.2,'as':dict(fk=(.5+.4*math.sin(t*13),.6,0),mix=1.,apri=.2),'ad':dict(x=-.06,z=0,a=0),'dz':-.05},k); return p,terra(XL1-.30*ls(s,.05,.9),.04*w*k,.04*abs(w)*k,SL),math.pi+.16*w*k,rx(.16*w*k)
    XF=XL1-.30; XQ=4.25; u=(t-tf)/.42
    if u<1: return miscela(miscela({**basso(t),'bocca':.95},VOLO(t),ls(u,0,.3)*.6),basso(t),ls(u,.6,1)),terra(XF+(XQ-XF)*u,0,.36*4*u*(1-u),SL),math.pi,ry(-.20*math.sin(math.pi*u))
    XA=XI1+(2.00-XI1)-.34+.42+1.24 # a portata di zampa
    k=ls(t,h1-.62,h1-.22)*(1-ls(t,h3+.38,h3+.80)); av=ls(t,h1-1.05,h1-.30); a1=zampata(t-h1) if t<h1+.6 else zampata(t-h3); a2=zampata(t-h2) if t<h2+.42 else zampata(t-h3-.04)
    x=mix(XQ,XA,av)-.16*ls(t,h1+.1,h2)-.24*ls(t,h2+.1,h3)+(XL2-(XA-.40))*ls(t,h3+.22,h3+.90); p=miscela(basso(t),cammina(t,1.6),math.sin(math.pi*min(1,max(0,(t-h1+1.05)/.8)))*(t<h1)*.9); p=miscela(p,su(.58,t,a1,a2,bocca=.85,testa=-.20,collo=-.34),k); return p,terra(x,0,0,SL),math.pi+.06,None
def lotta_in_piedi(t,t0):
    """uno contro l'altro in piedi; t dal momento dell'urto"""
    s=t-t0; o=.11*math.sin(s*2.6)+.05*math.sin(s*7.1); P=1.36; f=lambda q:zampata(((s-q)%P)-.42) if s>q else zampata(-1); b=lambda q:.45+.45*max(0,math.sin(s*5.2+q)); pi=su(1.,t,f(.10),f(.78),bocca=b(0),testaz=.22*math.sin(s*6),testa=-.40+.16*math.sin(s*5.2),collo=-.34,roll=.05*math.sin(s*4.3),coda=-.3); pl=su(.95,t,f(.44),f(1.12),bocca=b(2.6),testaz=.22*math.sin(s*5.3+2),testa=-.50+.16*math.sin(s*5.2+2.6),roll=.05*math.sin(s*4.1+1)); return pi,pl,o
DI,DL=.44,.50
def tempi_a(): return quando('attacco','each')+.10,quando('attacco','roll')-.10
def palla(t,lato):
    """raggomitolato attorno all'altro: schiena curva, zampe che stringono"""
    w=math.sin(t*17+lato*2); return dict(t=t,sch1=-.52,sch2=-.56,collo=-.56+.10*w,testa=-.10+.10*w,testaz=.20*math.sin(t*13+lato),bocca=.55+.35*math.sin(t*19+lato*3),coda=.7,codaamp=.5,codav=9.,**{'as':dict(fk=(.55+.45*w,.55,.1),apri=.50),'ad':dict(fk=(.55-.45*w,.55,.1),apri=.50),'ps':dict(fk=(.95+.40*w,.20,.1),apri=.42),'pd':dict(fk=(.95-.40*w,.20,.1),apri=.42)})
def rotola(t):
    """ritorna (spazio percorso, angolo)"""
    tg,tr=tempi_a(); s=max(0,t-tr); return (lambda f:(f*.50,f))(6.3*(s-.30*(1-math.exp(-s/.30))))
def minz(B,p,c,yaw,G,sc): v,_=B.M.vertici(B.D,p,(0,0,0),yaw,sc); return float((v@G.T)[:,2].min()+(A(*c)-G@(rz(yaw)@A(0,0,B.M.H)*sc))[2])
def coppia_a(t):
    tg,ta=tempi_a(); x0i,x0l=.10,5.15; tr=tg-.52
    if t<tg:
        k=ls(t,tr-.10,tr+.06); r=max(0,min(1,(t-tr)/.52)); r=r*r*.35+r*.65; pi,pl,o=lotta_in_piedi(tg,tg); a=ls(t,tg-.13,tg); q=miscela(miscela({**bassoi(t),'bocca':.5},corre(t),k),pi,a*.75); w=miscela(miscela({**basso(t),'bocca':.6},corre(t+.2),k),pl,a*.75); return (q,terra(mix(x0i,MID-DI-.08,r),-.06),0.10*a,None),(w,terra(mix(x0l,MID+DL+.08,r),.06,0,SL),math.pi+.10*a,None)
    s=t-tg; pi,pl,o=lotta_in_piedi(t,tg); k=ls(s,0,.16); e=.08*(1-k); a=.75+.25*k; q=miscela(bassoi(t),pi,a); w=miscela(basso(t),pl,a); I=[q,terra(MID-DI-e+o*k,-.06),.10,np.eye(3)]; L=[w,terra(MID+DL+e+o*k,.06,0,SL),math.pi+.10,np.eye(3)]
    if t<=ta: return (*I[:3],None),(*L[:3],None)
    k=ls(t,ta,ta+.34); d,f=rotola(t); G=ry(-f); C=A(MID+d,0,0); gi,gl=ry(1.25*k-f),ry(-1.25*k-f); qi,ql=miscela(q,palla(t,0),k),miscela(w,palla(t,1),k); ci=C+G@A(-.235,0,-.02); cl=C+G@A(.255,0,.02); base=A(MID+o,0,.60); ci=(I[1]-base+C)*(1-k)+ci*k; cl=(L[1]-base+C)*(1-k)+cl*k; yi,yl=.10*(1-k),math.pi+.10*(1-k)
    z=-min(minz(W.ien,qi,ci,yi,gi,SI),minz(W.leo,ql,cl,yl,gl,SL))+.10*abs(math.sin(f))*k; return (qi,ci+A(0,-.05,z),yi,gi),(ql,cl+A(0,.05,z),yl,gl)
def tempi_v(): return quando('vince','wolverine')-.04,quando('vince','gets')-.20,quando('vince','did')-.10
def coppia_v(t):
    """zampata decisiva del ghiottone; poi il tasso si rialza, si scrolla e torna sotto: l'altro fa un passo indietro"""
    tb,tu,td=tempi_v(); pi,pl,o=lotta_in_piedi(t+10.,8.2)
    if t<tb: k=ls(t,tb-.30,tb-.06); q={**pl,'bocca':1.0,'testa':-.44,'collo':-.34}; z=zampata(t-tb); q['as']=dict(fk=z,mix=1.,apri=z[3]); return (pi,terra(MID-DI+o,-.06),.10,None),(miscela(pl,q,k),terra(MID+DL+o,.06,0,SL),math.pi+.10,None)
    s=t-tb; _,_,o=lotta_in_piedi(tb+10.,8.2); z=zampata(s); q={**pl,'bocca':1.0,'testa':-.44,'collo':-.34}; q['as']=dict(fk=z,mix=1.,apri=z[3])
    c0=terra(MID-DI+o,-.06); c1=A(.45,-.25,.22); T=.80
    if s<T: u=s/T; k=ls(u,0,.24); c=c0*(1-u)+c1*u+A(-.20,0,.40)*k*(1-u)+A(0,0,1.05*4*u*(1-u)); I=(miscela(pi,AGITA(t),k),c,.10*(1-u),ry(1.02*k*(1-ls(u,.1,.5))+2*math.pi*ls(u,-.12,1.05)*min(1,u/.12))@rx(-1.45*ls(u,.55,1.)))
    else:
        e=s-T; al=ls(t,tu,tu+.34); sh=ls(t,tu+.32,tu+.42)*(1-ls(t,tu+.90,tu+1.05)); xa=.45-.28*(1-math.exp(-e*4)); av=ls(t,tu+1.0,td+.45); dist=.70*av; p=miscela({**AGITA(t*.25,.5),'bocca':.35},{**bassoi(t),'pelle':.9*math.sin(t*26)*sh,'testax':.45*math.sin(t*26-.8)*sh,'roll':.10*math.sin(t*26+.8)*sh,'bocca':mix(.10,.85+.12*math.sin(t*18),ls(t,tu+.95,tu+1.15)),'coda':-.9},al); p=miscela(p,{**cammina(dist/IE.VEL['passo']/SI),'t':t,'bocca':.85+.12*math.sin(t*18),'coda':-.9},math.sin(math.pi*min(1,max(0,(t-tu-1.0)/(td-tu-.55))))*.9); I=(p,A(xa+dist,-.25*(1-av),mix(.22,CT,al)+.16*zompo(t,tu,tu+.34)),0.,rx(-1.45*(1-al)))
    giu=ls(s,.45,.85); av=ls(s,.8,1.8); xl=mix(MID+DL+o,2.80,av); rg=ls(s,.95,1.15)*(1-ls(s,1.75,2.05)); fi=ls(t,tu-.75,tu-.35)*(1-ls(t,tu+.10,tu+.22)); so=ls(t,tu+.14,tu+.30); ind=ls(t,tu+1.0,td+.55)
    L=miscela(q,basso(t),giu); L=miscela(L,{**fermo_(t),'bocca':1.0,'testa':.34,'collo':.20,'dz':.02},rg); L=miscela(L,{**fermo_(t),'bocca':.12,'testa':.16,'collo':.12,'testaz':.75,'colloz':.35},fi); L=miscela(L,{**basso(t),'dz':-.08,'collo':.14,'testa':.02,'bocca':.30,'coda':.1},so); L=miscela(L,{**cammina(-ind*.55/FE.VEL['passo']),'t':t,'bocca':.55,'collo':.10,'testa':.02},math.sin(math.pi*min(1,max(0,(t-tu-1.0)/(td-tu-.45))))*.9); L=(L,terra(xl+.16*urto(t,tu+.16,5.)*0+.55*ind,.06*(1-giu),.10*zompo(t,tu+.14,tu+.36),SL),math.pi+.10*(1-giu),None); return I,L
def metti_(K,B,n,q,sc): K[n]=corpo(B,0,q[0],q[1],q[2],q[3],sc)
def scena(n,t,d,T):
    K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; togli=[]; corsia=[]; alta=1.; neve_=False; CI=None; GE=None; W.ALB.location=(0,0,0)
    for B in(W.leo,W.ien,W.don):
        for o in B.o: o.hide_render=True
    if n in('chi','squadra'):
        ambiente('autunno'); W.ROC.hide_render=False; W.ROC.location=(.80,1.75,0); tt=t if n=='chi' else t-4.6; a=quando('squadra','wolverine')-.08 if n=='squadra' else 99; b=quando('squadra','badger')-.35 if n=='squadra' else 99; k1=ls(t,a,a+.22)*(1-ls(t,a+.9,a+1.4)); k2=ls(t,b,b+.22)*(1-ls(t,b+1.0,b+1.4)); ro=ls(tt,.05,.35)*(1-ls(tt,2.9,3.5)) if n=='chi' else 0
        K['l']=W.leo.posa(0,miscela(fermo_(tt,bocca=.12,testaz=-.40,colloz=-.20,collo=-.02,testa=-.04+.03*math.sin(tt*2.2),piega=-.18),fermo_(tt,bocca=1.0+.05*math.sin(t*30),testaz=-.40,colloz=-.20,collo=.06,testa=.18,piega=-.18,dz=-.05),max(ro*.8,k1)),(1.00,1.75,1.17),yaw=-1.95,sc=1.22)
        K['i']=W.ien.posa(0,miscela(fermo_(tt+1,bocca=.16+.08*math.sin(tt*2),testaz=.40,colloz=.20,collo=.06,testa=.02,piega=.15,coda=-.5),fermo_(tt,bocca=.90+.05*math.sin(t*31),testaz=.38,colloz=.20,collo=.12,testa=.18+.05*math.sin(t*16),piega=.15,coda=-.9),max(ro*.8,k2)),(-.92,-.85,0),yaw=-1.10,sc=1.14); z=mix(6.9,6.4,ls(tt,-5,4)); camera((.05,-z,1.25),(.05,0,1.22),27,t=tt,scossa=.010*max(ro,k1,k2),luce=1.5); togli=[(-.2,-.6,1.1),(-.5,-1.9,1.0),(-.5,-3.2,.9)]
        if n=='squadra': E=[(a+.02,(.6,1.0,1.2),36,1.6),(b+.02,(-.2,-1.5,.05),40,1.6)]
    elif n=='tasso':
        ambiente('savana',sole=(-7.,46,10.)); v=IE.VEL['passo']*1.15*1.10; x=v*t-1.; tg=quando(n,'guinness')-.1; tf=quando(n,'fearless')-.08; f_=ls(t,tf,tf+.20)
        p={**andatura('passo',t*1.15),'t':t,'testaz':-.16*math.sin(t*1.3),'bocca':.08,'coda':-.7,'codaamp':.35}; p['testa']=p['testa']+.04; fe=ls(t,tf-.35,tf); tt=t-max(0,t-tf+.18)*1.; x=v*min(t,tf-.10)-1.; p=miscela(p,fermo_(t,bocca=1.0+.04*math.sin(t*31),testa=.14,collo=-.02,testaz=-.35,colloz=-.20,coda=-1.0,sch2=.02),fe)
        K['i']=W.ien.posa(0,p,(x,0,0),yaw=-.30*fe,sc=1.10); k=ls(t,.3,1.5); k2=ls(t,tf-.45,tf+.35); a=math.radians(mix(mix(-22,-66,k),-42,k2)); r=mix(mix(3.8,5.9,k),4.1,k2); cx=x+mix(mix(.85,.35,k),.50,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(.62,.85,k),.45,k2)),(cx,0,mix(mix(.72,.62,k),.74,k2)),27,t=t,luce=1.4,f=30,scossa=.012*f_); alta=.7; c=(x,0,0); togli=[(CAM_()[0],CAM_()[1],1.9),((cx+CAM_()[0])/2,CAM_()[1]/2,1.3)]; corsia=[(0,.40)]; E=[(tf,(x+.5,-.2,.05),40,1.5)]
    elif n=='pelle':
        ambiente('sera',sole=(-5.,46,13.)); tn=quando(n,'neck')-.05; ts=quando(n,'spins')-.10; tb=quando(n,'bites')-.06; pr=ls(t,tn-.12,tn+.10)*(1-ls(t,tb-.25,tb-.08)); gi=ls(t,ts-.05,ts+.18)*(1-ls(t,tb-.35,tb-.10)); w=math.sin((t-ts)*6.6); at=ls(t,tb-.20,tb+.10); to=ls(t,tb+.95,d)
        p=miscela(fermo_(t,bocca=.12,collo=.02),{**fermo_(t),'pitch':.20,'dz':.03,'collo':-.20,'testa':.30,'bocca':.70+.15*math.sin(t*20),'coda':-.6+.3*math.sin(t*9),'as':dict(fk=(.55+.45*math.sin(t*14),.45,0),apri=.2),'ad':dict(fk=(.45+.45*math.sin(t*14+2.4),.45,0),apri=.2)},pr)
        p=miscela(p,{**p,'pelle':2.1*w,'roll':-.42*w,'testax':-.35*w,'colloz':.55*w,'testaz':.45*w,'piega':.50*w},gi); p=miscela(p,{**fermo_(t),'bocca':1.05 if (t-tb)%.34<.20 else .30,'testa':.12,'collo':-.04,'dz':.0,'coda':-.9},at); yw=-1.45*at; lx,ly=.55*at,-1.15*at+.35*to
        K['i']=W.ien.posa(0,p,(-.15+lx,ly,.22*zompo(t,tb-.20,tb+.12)),yaw=yw,sc=1.16); k=ls(t,0,ts); z=mix(mix(6.2,5.7,k),5.2,at); camera((mix(.55,.30,k),-z,mix(1.0,.72,at)),(.28,0,mix(.66,.66,at)),27,t=t,luce=1.45,f=34,scossa=.010*gi+.05*urto(t,tb)+.02*pr*(1-gi)); alta=.6; togli=[(0,0,1.5),(.3,-1.5,1.4),(.3,-3.2,1.5)]; fl=.35*max(0,1-(t-tb)/.10)*(t>tb); E=[(tn,(.2,-.2,.05),30,1.4)]+[(ts+.16*j,(-.3+.25*(j%3),-.3,.05),16,1.5) for j in range(9)]+[(tb,(.35,-1.1,.05),60,1.9)]
        for j in range(8):
            e=t-ts-j*.24
            if 0<e<.62 and t<tb-.05: an[j%2].append(anello((-.45+e*1.3,0,.60),(1,-.10,0),.46+.10*math.sin(e*5),.036*(1-e/.62)+.008,44))
    elif n=='ghio':
        ambiente('neve',sole=(6,46,26)); neve_=True; W.ALBERO.location=(0,0,0); W.ALB.location=(0,0,W.RAMO-.05); ts=quando(n,'smell')-.20; tb=quando(n,'buried')-.35; xf=W.NIC[0]-1.20; v=FE.VEL['passo']*1.05; tx=ts+.25; x=xf+v*(min(t,tx)-tx); sn=ls(t,ts-.05,ts+.40); an_=.5+.5*math.sin(t*15); p=miscela({**andatura('passo',min(t,tx)*1.05),'t':t,'bocca':.05,'coda':.05},{**fermo_(t),'dz':-.10,'collo':-.52+.03*an_,'testa':-.02+.05*an_,'testaz':.12*math.sin(t*2.6),'bocca':.03,'coda':-.1},sn)
        K['l']=W.leo.posa(0,p,(x,.62,W.RAMO+.02),yaw=0.,sc=1.0); k=ls(t,tb,tb+1.05); k0=ls(t,0,ts+.3); R0=W.RAMO; camera((mix(mix(.7,.05,k0),.10,k),mix(mix(-4.0,-5.0,k0),-13.5,k),mix(mix(R0+.55,R0+.95,k0),5.7,k)),(mix(mix(-.75,-.50,k0),.05,k),mix(.6,0,k),mix(mix(R0+.62,R0+.50,k0),5.85,k)),mix(27,29.5,k),t=t,luce=1.2,f=mix(34,70,k)); CI=(A(W.NIC[0],.42,W.NIC[2]),rz(.0)@ry(.22),1.55); K['l']['sotto']=A(W.NIC[0]-2.0,0,W.NIC[2]-.05); K['l']['sopra']=A(W.NIC[0]-2.0,0,W.RAMO); c=(0,0,W.RAMO if k<.4 else 0.); togli=[(CAM_()[0],CAM_()[1],3.),(0,-3.,4.),(0,-6.5,4.)]
        for j in range(16):
            e=(t-tb-.55-j*.22)/1.5
            if 0<e<1: q=A(W.NIC[0]+.10*math.sin(e*9+j),-.20,mix(W.NIC[2]+.55,W.RAMO+.15,e)); an[j%2].append(anello(q,(0,-1,.05),.15+.16*e,.050*math.sin(math.pi*min(1,e*1.1))**.5+.006,30))
    elif n=='morso':
        ambiente('neve',sole=(8,46,13)); tc=quando(n,'frozen')-.02; tb=quando(n,'bone')+.06; yw=-.62; w1=ls(t,tc-.50,tc-.12); ch1=ls(t,tc-.10,tc); al=ls(t,tc+.22,tc+.60); ap=ls(t,tb-.34,tb-.12); ch2=ls(t,tb-.08,tb); dp=ls(t,tb+.25,tb+.65); sh=math.sin((t-tc)*19)*ls(t,tc+.50,tc+.60)*(1-ls(t,tb-.45,tb-.30))
        giu_={**fermo_(t),'dz':-.09,'collo':-.50,'testa':.06}; p=miscela(fermo_(t,bocca=.10,collo=-.10,testa=-.05),{**giu_,'collo':-.40,'testa':.22,'bocca':.95},w1); p=miscela(p,{**giu_,'bocca':.42},ch1); p=miscela(p,{**fermo_(t),'collo':.10,'testa':.06,'bocca':.42,'testaz':.30*sh,'colloz':.22*sh},al); p=miscela(p,{**fermo_(t),'collo':.12,'testa':.16,'bocca':.62},ap); p=miscela(p,{**fermo_(t),'collo':.02,'testa':-.02,'bocca':.10},ch2); p=miscela(p,{**fermo_(t),'collo':.10,'testa':.12,'bocca':.16+.14*math.sin(t*16),'testaz':-.10},dp)
        K['l']=W.leo.posa(0,p,(-.95,.55,0),yaw=yw,sc=1.10); m=K['l']['bocca']*.5+K['l']['zanna']*.5; f_=A(math.cos(yw),math.sin(yw),0); m=m-f_*.02; pos0=A(-.95,.55,0)+rz(yw)@A(1.44,0,0)*1.10; pos0[2]=.285; q=rz(yw+math.pi/2+.10); prs=ls(t,tc+.20,tc+.34); pc=pos0*(1-prs)+m*prs if t<tb else None; GE=(pos0,max(0,t-tc),q)
        if t<tb: CI=(pc,q@rx(0)@rz(.30*sh),1.0)
        else:
            e=t-tb; CI=[]
            for sg,lab in((1,0),(-1,1)): h=pb_(n,tb,yw); ve=q@A(sg*1.15,0,0)+A(0,-.35,.7); z=max(.16,h[2]+ve[2]*e-3.6*e*e); CI.append((A(h[0]+ve[0]*min(e,.55),h[1]+ve[1]*min(e,.55),z),q@ry(-sg*min(e,.50)*3.1),1.0))
        k=ls(t,0,tc); camera((.70,-mix(5.4,4.7,k),mix(.95,.72,k)),(-.16,0,mix(.66,.62,al)+.14*al),27,t=t,luce=1.35,f=34,scossa=.05*urto(t,tc)+.06*urto(t,tb)); fl=.40*max(0,1-(t-tc)/.09)*(t>tc)+.45*max(0,1-(t-tb)/.09)*(t>tb); alta=.6; togli=[(0,0,1.6),(.5,-1.6,1.4),(.9,-3.4,1.6)]; tinta='#dff4ff'; E=[(tc,tuple(pos0),90,2.2),(tb,tuple(m),50,1.9)]
        for a0,pp in((tc,pos0),(tb,m)):
            for j in(0,1):
                e=t-a0-j*.08
                if 0<e<.42: an[j].append(anello(pp+A(.05,-.25,0),(.2,-1,.1),.12+e*1.9,.048*(1-e/.42)+.004,44))
    elif n=='vero':
        ambiente('savana',sole=(6,46,15)); N=[quando(n,'monsters')-.10,quando(n,'same')-.10,quando(n,'tiny')-.15]; k=ls(t,N[2]-.10,N[2]+.45); g=ls(t,N[0],N[0]+.2)*(1-ls(t,N[0]+.8,N[0]+1.1)); gu=ls(t,N[1]+.45,N[1]+.95)
        for B,ky,x0,dr,sc_ in((W.ien,'i',-.80,1,1.02),(W.leo,'l',.82,-1,1.14)): K[ky]=B.posa(0,miscela(miscela(fermo_(t+dr,bocca=.08,testaz=.10*math.sin(t*1.2+dr)),fermo_(t,bocca=.95+.05*math.sin(t*29),testa=.16,collo=.04),g),fermo_(t,bocca=.06+.10*max(0,math.sin(t*3+dr)),collo=-.26,testa=-.16,colloz=dr*.34,testaz=dr*.30),gu),(x0-.10*dr*k*0,.20,0),yaw=-1.57-.10*dr*0,sc=sc_)
        tw=quando(n,'weasel')-.10; sa=ls(t,N[2]-.12,N[2]+.10); ri=ls(t,tw-.25,tw+.05); p=miscela(miscela(corre(t*1.2),fermo_(t,bocca=.05,testaz=.25*math.sin(t*2.)),sa),su(.95,t,(.55,.9,-.6,.10),(.55,.9,-.6,.10),bocca=.12+.25*max(0,math.sin(t*11)),testa=-.55,collo=-.40,testaz=.22*math.sin(t*3.)),ri); xe=mix(-3.2,0,ls(t,N[2]-1.25,N[2]-.05)); gi=ls(t,N[2]-.20,N[2]+.05); K['d']=W.don.posa(0,p,(xe,-1.05,0),yaw=-1.45*gi,sc=.44)
        z=mix(6.6,4.9,k); camera((0,-z,mix(1.05,.80,k)),(0,-.4*k,mix(.86,.66,k)),27,t=t,luce=1.45,f=36,scossa=.010*g+.03*urto(t,tw)); alta=.5; togli=[(0,-.3,2.0),(0,-1.6,1.6),(0,-3.2,1.6),(-2,-1.05,.7),(-3,-1.05,.7)]; c=(0,-.5,0); E=[(N[0],(0,-.3,.05),50,1.6),(N[2],(0,-1.1,.03),16,.8)]
        for j in range(2):
            e=t-tw-j*.10
            if 0<e<.5: an[j].append(anello((0,-1.12,.30),(0,-1,.1),.12+e*.8,.022*(1-e/.5)+.002,40))
    else: # lo scontro
        ambiente('autunno')
        if n=='scontro':
            tl,tb=tempi_s(); I,L=iena_s(t),leo_s(t); q=traccia(t,[(0,1.10,10.6,-90,1.00),(tl-1.0,1.10,9.8,-89,1.00),(tl+.1,1.35,8.2,-87,1.12),(tb,1.30,6.5,-83,.92),(tb+.8,2.45,8.0,-86,.95),(d,2.70,7.6,-83,.88)]); PU=[(tb,A(1.05,-.45,.72),1.)]; sc=.07*urto(t,tb)+.05*urto(t,tb+.24)+.03*urto(t,tb+.66); E=[(tl,(XP,-.1,.05),45,1.8)]+[(tb-.66+.11*j,(-1.0+.26*j,-.15,.05),16,1.4) for j in range(6)]+[(tb,(1.1,-.4,.7),70,2.1),(tb+.24,(1.3,-.3,.05),100,2.3),(tb+.66,(XL1-.3,0,.05),60,1.9)]+[(tb+.3+.09*j,(1.2+.06*j,-.3,.05),20,1.5) for j in range(6)]; fl=.7*max(0,1-(t-tb)/.10)*(t>tb)
        elif n=='lotta':
            tu,tm,h1,h2,h3=tempi_l(); I,L=iena_l(t),leo_l(t); q=traccia(t,[(0,2.70,7.6,-83,.88),(tm-.1,2.80,6.7,-80,.80),(tm+.9,2.75,6.3,-86,.82),(h1-.8,2.95,7.6,-88,.92),(h1,2.70,6.6,-84,1.00),(h3,2.35,6.3,-80,.96),(h3+.9,2.45,7.7,-84,.88),(d,2.60,8.2,-86,.88)]); PU=[(tm,A(3.02,-.50,.78),.8),(h1,A(2.86,-.45,.80),1.),(h2,A(2.66,-.45,.80),1.),(h3,A(2.36,-.45,.76),1.25)]; sc=sum(.06*g*urto(t,a) for a,_,g in PU)+.018*(tm<t<tm+.9)+.05*urto(t,h3+.24); fl=min(1,sum(.55*g*max(0,1-(t-a)/.10)*(t>a) for a,_,g in PU)); E=[(tu-.1,(XI1,-.3,.05),50,1.6),(h3+.24,(1.5,-.3,.05),90,2.2)]+[(a,tuple(p),60,2.0) for a,p,_ in PU]+[(tm+.12+.14*j,(2.4+.5*(j%2),-.2,.05),18,1.4) for j in range(6)]+[(tm+1.34,(4.2,0,.05),45,1.6)]
        elif n=='attacco':
            tg,tr=tempi_a(); I,L=coppia_a(t); dd,ff=rotola(t); q=traccia(t,[(0,2.60,9.6,-90,1.00),(tg-.45,2.60,9.2,-90,1.00),(tg+.05,2.55,6.2,-86,1.08),(tr,2.55,6.2,-82,1.05),(tr+.8,2.75,7.0,-88,.88),(d,2.65,6.4,-84,.86)]); q=q+np.array([dd,0,0,0]); PU=[(tg,A(MID,-.50,1.25),1.4)]+[(tg+.52,A(MID-.1,-.45,1.35),.45),(tg+.86,A(MID+.1,-.45,1.35),.45)]*(tr>tg+.9)+[(tr+.35+.42*j,A(MID+rotola(tr+.35+.42*j)[0],-.75,.35+.5*(j%2)),.5) for j in range(8)]; sc=sum(.05*g*urto(t,a) for a,_,g in PU)+.010*(t>tr); fl=.9*max(0,1-(t-tg)/.12)*(t>tg); E=[(tg,(MID,-.3,1.0),90,2.4)]+[(tr+.15+.11*j,(MID+rotola(tr+.15+.11*j)[0]-.35,-.35+.5*(j%2),.05),19,1.8) for j in range(28) if -1.2<t-(tr+.15+.11*j)<1.2]+[(tg-.5+.07*j,((-.9+.38*j) if j%2 else (5.9-.38*j),0,.05),20,1.6) for j in range(8) if t<tr]
        else:
            tb,tu,td=tempi_v(); I,L=coppia_v(t); q=traccia(t,[(0,2.55,5.7,-70,1.05),(tb-.05,2.50,5.6,-73,1.08),(tb+.8,1.75,8.4,-86,1.00),(tu-.5,1.85,8.2,-88,.90),(tu+.3,1.70,8.0,-88,.84),(td,1.95,8.3,-86,.84),(d,2.05,8.3,-84,.84)]); PU=[(tb,A(MID-.12,-.50,1.20),1.5)]; sc=.008*(t<tb)+.085*urto(t,tb)+.06*urto(t,tb+.8); fl=.9*max(0,1-(t-tb)/.12)*(t>tb); E=[(tb,(MID,-.4,1.1),90,2.4),(tb+.8,(.45,-.3,.05),110,2.4),(tu+.05,(.15,-.2,.05),40,1.5)]+[(tu+.38+.10*j,(.17,-.1,.45),14,1.5) for j in range(5)]
        metti_(K,W.ien,'i',I,SI); metti_(K,W.leo,'l',L,SL); a=math.radians(q[2]); camera((q[0]+q[1]*math.cos(a),q[1]*math.sin(a),mix(.90,.95,u)),(q[0],0,q[3]+.16),30,t=t,luce=1.6,scossa=sc,f=36); c=(q[0],0,0); corsia=[(-.10,.45)]; alta=.72; togli=[(CAM_()[0],CAM_()[1],2.2),(q[0],-1.0,.9)]
        for t0,p0,g in PU:
            for j in range(2 if g>.6 else 1):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.15,0),(.1,-1,.1),.10+e*1.8*g,.048*(1-e/.45)+.004,44))
    if neve_: W.ALBERO.hide_render=False
    if CI: [W.cibo(i,*((CI[i]) if isinstance(CI,list) else CI)) for i in(0,1)]
    if GE: W.gelo(GE[0],GE[1],1.,GE[2])
    erba(T,alta=alta,dx=c[0],togli=togli,corsia=corsia)
    polvere(E,t,T,c,tinta if AMBO_()!='autunno' else '#c9a866'); anelli(0,an[0][-3:]); anelli(1,an[1][-3:]); bpy.context.view_layer.update(); o={'flash':round(float(min(1,fl)),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def AMBO_(): return W.AMBO
def pb_(n,tb,yw):
    """dov'e' la bocca nel momento in cui l'osso si spezza"""
    p={**fermo_(tb),'collo':.02,'testa':-.02,'bocca':.10}; _,K=W.leo.M.vertici(W.leo.D,p,(0,0,0),yw,1.10); return A(-.95,.55,0)+K['bocca']*.5+K['zanna']*.5
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__': # scene nomi.. larghezza cartella frazioni
    nomi=sys.argv[1].split(','); w=int(sys.argv[2]); out=sys.argv[3]; fr=[float(x) for x in sys.argv[4].split(',')]; prepara(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 6,1)
    for q in J:
        if q['n'] in nomi:
            for f in fr: T=q['a']+f*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(f*1000):03d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],f,flush=True)
