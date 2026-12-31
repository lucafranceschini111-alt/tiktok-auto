from mondo import *
import mondo as W, felini as FE, iena as IE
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
def su(k,t,ps,pd,**x):
    """in piedi sulle zampe dietro: k 0..1 ; ps/pd = angolo della zampa davanti sinistra/destra"""
    b=fermo(t); o=dict(t=t,pitch=1.02*k,dz=.02*k+b['dz']*(1-k),dx=.10*k,sch1=.10*k,sch2=.06*k,collo=-.50*k,testa=-.42*k,coda=.25*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=a,mix=ls(k,0,.35),apri=a[3] if len(a)>3 else .1)
    o['ps']=dict(x=.02*k,z=0,a=0,y=.05*k); o['pd']=dict(x=.16*k,z=0,a=0,y=-.05*k); o.update(x); return o
def zampata(e):
    """e tempo dall'inizio del colpo -> angoli (omero,avambraccio,mano,apertura): alza, colpisce, torna"""
    c=ls(e,-.30,-.06); g=ls(e,-.03,.13); r=ls(e,.22,.60); v0=np.array([.35,.75,-.5,.12]); v1=np.array([1.75,.95,.35,.45]); v2=np.array([.95,.05,-.55,-.35]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return v+(v0-v)*r
def CAM_(): return np.array(W.CAM.location)
CG=.80; SL,SI=.92,1.0
def corpo(B,k,p,c,yaw=0.,giro=None,sc=1.):
    """animale messo per il centro del corpo (0,0,CG), cosi' puo' girare su se stesso in aria"""
    G=giro if giro is not None else np.eye(3); return B.posa(k,p,A(*c)-G@(rz(yaw)@A(0,0,CG)*sc),yaw=yaw,sc=sc,giro=G)
def verso(d,davanti=(0,-1,0)):
    """orientamento che porta -z lungo d"""
    z=-U(*d); x=np.cross(np.array(davanti,float),z); x/=np.linalg.norm(x); return np.stack([x,np.cross(z,x),z],1)
def terra(x,y=0.,z=0.,sc=1.): return A(x,y,CG*sc+z)
def fermo_(t,**x): return {**fermo(t),'t':t,'codaamp':.30,'bocca':.05,**x}
def basso(t): return {**fermo(t),'t':t,'dz':-.20+.01*math.sin(t*3),'collo':-.22,'testa':.26,'sch1':.05,'bocca':.35,'codaamp':.5}
def bassoi(t): return {**fermo(t),'t':t,'dz':-.12+.01*math.sin(t*3),'collo':-.38,'testa':.26,'bocca':.45+.12*math.sin(t*9),'codaamp':.4,'coda':.5}
def corre(t,v=1.): return {**andatura('galoppo',t*v),'t':t,'bocca':.45}
def cammina(t,v=1.): return {**andatura('passo',t*v),'t':t,'bocca':.04}
VOLO=lambda t:dict(t=t,**{'as':dict(fk=(1.20,.35,-.3),apri=.12),'ad':dict(fk=(1.05,.45,-.3),apri=.12),'ps':dict(fk=(-.85,-.35,-.5),apri=.08),'pd':dict(fk=(-.70,-.45,-.5),apri=.08)},collo=-.05,testa=.18,bocca=.75,coda=.5)
PRESA=lambda t:dict(t=t,**{'as':dict(fk=(.62,.25,.1),apri=.60),'ad':dict(fk=(.50,.35,.1),apri=.60),'ps':dict(fk=(.30,.35,.1),apri=.55),'pd':dict(fk=(.15,.45,.1),apri=.55)},collo=-.10,testa=-.15,bocca=.55,coda=.3,codav=9.,codaamp=.5)
AGITA=lambda t,k=1.:dict(t=t,**{'as':dict(fk=(.7+.6*k*math.sin(t*15),.4,0),apri=.25),'ad':dict(fk=(.5+.6*k*math.sin(t*14+2),.5,0),apri=.25),'ps':dict(fk=(-.2+.6*k*math.sin(t*13+1),-.2,0),apri=.25),'pd':dict(fk=(.1+.6*k*math.sin(t*16+3),-.1,0),apri=.25)},collo=.1,testa=.1,bocca=.7,coda=.2,codav=12.,codaamp=.6)
# ---- il palco dello scontro: albero a sinistra, si combatte lungo x con y vicino a 0 ----
TX,TY=-2.6,.62; XB0=TX+1.45; XI1,XL1=1.45,4.05; XI2,XL2=.95,4.25; MID=2.55
def sul_ramo(x): return A(TX+x,TY,W.RAMO+CG*SL)
YT=TY-.33-CG*SL # chi sale sul tronco ha le zampe sul legno
def sale(t): return {**andatura('passo',t*2.1),'t':t,'dz':-.30,'collo':-.10,'testa':.10,'bocca':.10,'coda':.5,'codaamp':.35}
def tempi_s(): return quando('scontro','jumps')+.42,quando('scontro','knocks')
def iena_s(t):
    tl,tb=tempi_s(); ts=tl+.42; v=IE.VEL['passo']; x=1.0-v*max(0,ts-t); p=miscela(cammina(t),fermo_(t),ls(t,ts-.22,ts+.05)); p=miscela(p,{**p,'collo':.30,'testa':.32,'testaz':.25,'colloz':.12,'bocca':.35},ls(t,ts-.12,ts+.18))
    if t<tb: return p,terra(x,-.15),0.,None
    s=t-tb; k=ls(s,0,.26); return miscela(p,AGITA(t,mix(1.,.45,ls(s,.5,1.6))),ls(s,0,.12)),A(1.0+(XI1-1.0)*(1-math.exp(-s*4.5)),-.15,mix(CG,.30,ls(s,.02,.26))+.05*zompo(s,.26,.44)),0.,rx(-1.42*k)
def leo_s(t):
    tl,tb=tempi_s(); c0=sul_ramo(1.45); cb=A(.78,-.12,1.62)
    if t<tl: w=ls(t,tl-.65,tl-.40)*(1-ls(t,tl-.12,tl)); p={**basso(t),'dz':-.24,'bocca':.05+.3*ls(t,tl-.4,tl),'collo':-.38,'testa':.05,'testaz':-.25*(1-ls(t,tl-.3,tl)),'coda':-.25,'piega':.10*math.sin(t*17)*w}; return p,c0,-.08,None
    if t<tb: u=(t-tl)/(tb-tl); c=c0*(1-u)+cb*u+A(0,0,.50*4*u*(1-u)); return miscela(miscela(basso(t),VOLO(t),ls(u,0,.22)),PRESA(t),ls(u,.80,1.)),c,-.22*math.sin(math.pi*u),ry(mix(.12,-.62,ls(u,0,.8))*(1-.6*ls(u,.85,1)))
    s=t-tb; ta=.80
    if s<ta: u=s/ta; e=terra(XL1-.30,0,0,SL); k=ls(u,.72,1.); c=cb*(1-u)+e*u+A(0,0,.42*4*u*(1-u)); return miscela(miscela(PRESA(t),VOLO(t),ls(u,.05,.3)),basso(t),k),c,math.pi*ls(u,.18,.92),ry(-.25*(1-ls(u,0,.7)))
    s-=ta; k=math.exp(-s*4); return {**basso(t),'dz':-.20-.10*k,'bocca':.45+.35*ls(s,.4,.6)*(1-ls(s,1.3,1.7))},terra(XL1-.30*k,0,0,SL),math.pi,None
def tempi_l(): return quando('lotta','gets'),quando('lotta','back')+.03,quando('lotta','left')+.03,quando('lotta','right')+.27,quando('lotta','right')+1.02
def iena_l(t):
    tu,tm,h1,h2,h3=tempi_l(); al=ls(t,tu-.42,tu+.12); XM=2.02; p=miscela(AGITA(t+3,.45),bassoi(t),al); lu=ls(t,tm-.24,tm); p=miscela(p,{**bassoi(t),'dz':-.04,'bocca':1.0,'collo':-.12,'testa':.10,'ps':dict(x=-.16,z=0,a=-.3),'pd':dict(x=-.10,z=0,a=-.2),'as':dict(x=.22,z=.03,a=0),'ad':dict(x=.12,z=.12*(1-lu),a=0)},ls(t,tm-.36,tm-.08))
    s=t-tm; sc=ls(s,-.02,.05)*(1-ls(s,.86,1.0)); p=miscela(p,{**bassoi(t),'bocca':.22,'collo':-.10,'testa':.02,'testaz':.42*math.sin(s*15),'colloz':.26*math.sin(s*15-.5),'dz':-.10,'piega':.10*math.sin(s*15-1)},sc)
    x=XI1+(XM-XI1)*lu-.40*ls(s,.05,.9); x+=.45*ls(t,h1-1.25,h1-.35) # si riavvicina
    im1,im2,im3=[math.exp(-max(0,t-h)*5)*(t>h) for h in(h1,h2,h3)]; b=lambda h:(1-math.exp(-max(0,t-h)*5))*(t>h); x-=.22*b(h1)+.24*b(h2)+.70*b(h3)
    p=miscela(p,{**bassoi(t),'collo':-.05,'testa':.10},ls(t,h1-.5,h1-.2)*(1-ls(t,h3+.75,h3+1.1))); p['testaz']=p.get('testaz',0)+.95*im1*min(1,(t-h1)/.05)-.95*im2*min(1,max(0,t-h2)/.05)+.8*im3; p['testax']=p.get('testax',0)+.35*im1-.35*im2+.4*im3; p['collo']=p.get('collo',0)-.35*im3
    ca=ls(t,h3,h3+.22)*(1-ls(t,h3+.62,h3+1.05)); p=miscela(p,AGITA(t,.6),ca*.8); rol=-1.0*ca; x+=(XI2-(XI1+(XM-XI1)-.40+.45-1.16))*ls(t,h3+.4,h3+1.2)
    G=rx(-1.42*(1-al)-.0)@rx(rol) if al<1 or ca>0 else None; return p,A(x,-.15,mix(.30,CG,al)-.36*ca),0.,G
def leo_l(t):
    tu,tm,h1,h2,h3=tempi_l(); s=t-tm; tf=tm+.92
    if t<tf: # morso subito: la iena lo scuote
        k=ls(s,0,.07); w=math.sin(s*15-.7); p=miscela({**basso(t),'bocca':.6*ls(t,.2,.5)},{**basso(t),'bocca':.95,'testa':.45,'collo':.12,'testaz':.45,'colloz':.2,'as':dict(fk=(.5+.4*math.sin(t*13),.6,0),mix=1.,apri=.2),'ad':dict(x=-.10,z=0,a=0),'dz':-.10},k); return p,terra(XL1-.36*ls(s,.05,.9),.04*w*k,.05*abs(w)*k,SL),math.pi+.16*w*k,rx(.16*w*k)
    XF=XL1-.36; XQ=4.40; u=(t-tf)/.42
    if u<1: return miscela(miscela({**basso(t),'bocca':.95},VOLO(t),ls(u,0,.3)*.6),basso(t),ls(u,.6,1)),terra(XF+(XQ-XF)*u,0,.42*4*u*(1-u),SL),math.pi,ry(-.20*math.sin(math.pi*u))
    XA=XI1+(2.02-XI1)-.40+.45+1.50 # a portata di zampa
    k=ls(t,h1-.62,h1-.22)*(1-ls(t,h3+.38,h3+.80)); av=ls(t,h1-1.05,h1-.30); a1=zampata(t-h1) if t<h1+.6 else zampata(t-h3); a2=zampata(t-h2) if t<h2+.42 else zampata(t-h3-.04)
    x=mix(XQ,XA,av)-.18*ls(t,h1+.1,h2)-.26*ls(t,h2+.1,h3)+(XL2-(XA-.44))*ls(t,h3+.22,h3+.90); p=miscela(basso(t),cammina(t,1.6),math.sin(math.pi*min(1,max(0,(t-h1+1.05)/.8)))*(t<h1)*.9); p=miscela(p,su(1.,t,a1,a2,bocca=.75,testa=-.50),k); return p,terra(x,0,0,SL),math.pi+.06,None
def urti_g(): return quando('attacco','other')+.02
def lotta_in_piedi(t,t0):
    """uno contro l'altro in piedi; t dal momento dell'urto"""
    s=t-t0; o=.13*math.sin(s*2.6)+.05*math.sin(s*7.1); P=1.36; f=lambda q:zampata(((s-q)%P)-.42) if s>q else zampata(-1); b=lambda q:.45+.45*max(0,math.sin(s*5.2+q)); pi=su(1.,t,f(.10),f(.78),bocca=b(0),testaz=.22*math.sin(s*6),testa=-.52+.16*math.sin(s*5.2),roll=.05*math.sin(s*4.3)); pl=su(1.,t,f(.44),f(1.12),bocca=b(2.6),testaz=.22*math.sin(s*5.3+2),testa=-.46+.16*math.sin(s*5.2+2.6),roll=.05*math.sin(s*4.1+1)); return pi,pl,o
def coppia_a(t):
    tg=urti_g(); D=.47; x0i,x0l=-.55,5.75; tr=tg-.52
    if t<tg:
        k=ls(t,tr-.10,tr+.06); r=max(0,min(1,(t-tr)/.52)); r=r*r*.35+r*.65; pi,pl,o=lotta_in_piedi(tg,tg); a=ls(t,tg-.13,tg); q=miscela(miscela({**bassoi(t),'bocca':.5},corre(t),k),pi,a*.75); w=miscela(miscela({**basso(t),'bocca':.6},corre(t+.2),k),pl,a*.75); return (q,terra(mix(x0i,MID-D-.10,r),-.06),0.10*a,None),(w,terra(mix(x0l,MID+D+.10,r),.06,0,SL),math.pi+.10*a,None)
    s=t-tg; pi,pl,o=lotta_in_piedi(t,tg); k=ls(s,0,.16); im=math.exp(-s*6); e=.10*(1-k)-.10*im*0; a=.75+.25*k; q=miscela(bassoi(t),pi,a); w=miscela(basso(t),pl,a); return (q,terra(MID-D-e+o*k,-.06),.10,None),(w,terra(MID+D+e+o*k,.06,0,SL),math.pi+.10,None)
def coppia_v(t,tb):
    pi,pl,o=lotta_in_piedi(t+10.,8.2); xi=MID-.47+o
    if t<tb: k=ls(t,tb-.28,tb-.04); return (miscela(pi,{**pi,'bocca':1.0,'testa':-.40,'collo':-.30,'testaz':-.2},k),terra(xi,-.06),.10,None),(pl,terra(MID+.47+o,.06,0,SL),math.pi+.10,None)
    s=t-tb; _,_,o=lotta_in_piedi(tb+10.,8.2); xi=MID-.47+o; giu=ls(s,.10,.55); gi=ls(s,.42,1.05); av=ls(s,1.25,2.6); ur=ls(s,2.75,3.1); to=ls(s,-.04,.14)
    p=miscela({**pi,'bocca':.25,'collo':-.30+.75*to,'testa':-.40+.45*to,'testaz':-.2+.9*to},{**bassoi(t)},giu); p=miscela(p,cammina(t,1.25),math.sin(math.pi*av)*.95); p=miscela(p,fermo_(t,collo=.22,testa=.30+.05*math.sin(t*17),bocca=.55+.22*math.sin(t*17),pitch=.05,coda=-.5,testaz=.10),ur); yi=mix(math.pi*gi+.10*(1-gi),math.pi+.55,ur); I=(p,terra(mix(xi,.55,av),mix(-.06,-.75,av)),yi,None)
    c0=terra(MID+.47+o,.06,0,SL); c1=A(-.35,-.44,.30); T=.80
    if s<T: u=s/T; k=ls(u,0,.24); c=c0*(1-u)+c1*u+A(.25,0,.48)*k*(1-u)+A(0,0,1.10*4*u*(1-u)); L=(miscela(pl,AGITA(t),k),c,math.pi+.10*(1-u),ry(-1.02*k*(1-ls(u,.1,.5))+2*math.pi*ls(u,-.12,1.05)*min(1,u/.12))@rx(1.35*ls(u,.55,1.)))
    else:
        s-=T; al=ls(s,.28,.62); x=-.35-.28*(1-math.exp(-s*4)); t1,t2=.72,1.12
        if s<t1: L=(miscela({**AGITA(t*.4),'bocca':.5},{**basso(t),'bocca':.2},al),A(x,YT,mix(.30,CG*SL,al)),math.pi,rx(1.35*(1-al)))
        elif s<t2: u=(s-t1)/(t2-t1); L=(miscela(basso(t),corre(t,.9),ls(u,0,.2)),A(mix(-.63,TX+.42,u*u*.3+u*.7),YT,CG*SL),math.pi,None)
        else: L=scala(s-t2,t)
    return I,L
def scala(s,t,x0=None,sal=1.75,zt=None):
    """dal suolo al tronco, su per il tronco, poi sul ramo"""
    x0=TX+.42 if x0 is None else x0; t1=.34; zt=W.RAMO+.62 if zt is None else zt; z0=1.05; t2=t1+(zt-z0)/sal; t3=t2+.42
    if s<t1: u=ls(s,0,t1); q=A(mix(x0,TX,u),YT,mix(CG*SL,z0,u)); return miscela(corre(t,.9),sale(t),u),q,mix(math.pi,math.pi/2,u),rx(math.pi/2*u)
    if s<t2: return sale(t),A(TX,YT,z0+sal*(s-t1)+.05*math.sin((s-t1)*13)),math.pi/2,rx(math.pi/2)
    u=min(1,(s-t2)/(t3-t2)); e=sul_ramo(1.05); k=ls(u,0,.9); c=A(TX,YT,zt)*(1-k)+e*k+A(0,-.12*math.sin(math.pi*k),.38*math.sin(math.pi*k)); gu=ls(s,t3,t3+.4); p=miscela(miscela(sale(t),VOLO(t),math.sin(math.pi*u)*.7),{**basso(t),'dz':-.26,'bocca':.35+.2*math.sin(t*5),'collo':-.30,'testaz':-.30*gu,'coda':-.2},ls(u,.6,1.)); return p,c,mix(math.pi/2,-.10,k),rx(math.pi/2*(1-ls(u,0,.75)))
def metti_(K,B,n,q,sc): K[n]=corpo(B,0,q[0],q[1],q[2],q[3],sc)
def scena(n,t,d,T):
    K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; togli=[]; corsia=[]; alta=1.; albero=False
    for B in(W.leo,W.ien,W.can,W.mic):
        for o in B.o: o.hide_render=True
    if n in('chi','squadra'):
        ambiente('sera',sole=(-6.5,46,15.5)); W.ROC.hide_render=False; W.ROC.location=(.80,1.75,0); tt=t if n=='chi' else t-4.6; a=quando('squadra','leopard')-.08 if n=='squadra' else 99; b=quando('squadra','hyena')-.08 if n=='squadra' else 99; k1=ls(t,a,a+.22)*(1-ls(t,a+.9,a+1.4)); k2=ls(t,b,b+.22)*(1-ls(t,b+1.1,b+1.6)); ro=ls(tt,.05,.35)*(1-ls(tt,2.2,2.9)) if n=='chi' else 0
        K['l']=W.leo.posa(0,miscela(fermo_(tt,bocca=.12,testaz=-.42,colloz=-.22,collo=-.10,testa=-.08+.03*math.sin(tt*2.2),piega=-.18),fermo_(tt,bocca=1.0+.05*math.sin(t*30),testaz=-.42,colloz=-.22,collo=-.02,testa=.16,piega=-.18,dz=-.08),max(ro*.8,k1)),(1.02,1.75,1.17),yaw=-1.95,sc=1.18)
        K['i']=W.ien.posa(0,miscela(fermo_(tt+1,bocca=.16+.08*math.sin(tt*2),testaz=.42,colloz=.22,collo=-.16,testa=-.02,piega=.15),fermo_(tt,bocca=.85+.05*math.sin(t*31),testaz=.40,colloz=.22,collo=-.10,testa=.12+.05*math.sin(t*16),piega=.15),max(ro*.8,k2)),(-.98,-.75,0),yaw=-1.12,sc=1.0); z=mix(7.1,6.6,ls(tt,-5,4)); camera((.05,-z,1.35),(.05,0,1.52),26.5,t=tt,scossa=.010*max(ro,k1,k2),luce=1.35); togli=[(-.2,-.6,1.0),(-.5,-1.9,.8)]
        if n=='squadra': E=[(a+.02,(.6,1.0,1.2),36,1.6),(b+.02,(-.2,-1.5,.05),40,1.6)]
    elif n=='leo':
        ambiente('savana',sole=(8,46,13)); v=FE.VEL['passo']*1.05; x=v*t; ts=quando(n,'spots')-.35; K['l']=W.leo.posa(0,{**andatura('passo',t),'t':t,'collo':-.24,'testa':.20,'dz':-.10+.012*math.sin(t*5),'testaz':-.12*math.sin(t*1.1),'bocca':.05,'coda':.15,'codaamp':.3},(x,0,0),sc=1.05); k=ls(t,.5,1.8); k2=ls(t,ts-.5,ts+.45); a=math.radians(mix(mix(-16,-62,k),-88,k2)); r=mix(mix(3.4,5.9,k),3.25-.35*ls(t,ts,d),k2); cx=x+mix(mix(1.05,.05,k),-.10,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(.85,1.0,k2)),(cx,0,mix(mix(1.02,.92,k),.93,k2)),mix(26,25,k),t=t,luce=1.35,f=28); alta=1.35; c=(x,0,0); togli=[(CAM_()[0],CAM_()[1],1.7+1.2*(1-k2)),((cx+CAM_()[0])/2,CAM_()[1]/2,1.1*k2)]+[(x+j*.55,-.0,.40) for j in range(-3,5)]
    elif n=='albero':
        ambiente('savana',sole=(7,46,17)); albero=True; ts=quando(n,'straight')-.02; v=FE.VEL['passo']*SL*1.25; xs=TX+.42
        if t<ts: x=xs+v*(ts-t); p={**cammina(t,1.25),'collo':.20,'testa':.10,'bocca':.30}; q=(p,terra(x,YT,0,SL),math.pi,None); dr=U(.86,-.42,-.40+.04*math.sin(t*5)); av=(0,-1,.3)
        else: s=t-ts; q=scala(s,t,xs,sal=1.12,zt=3.05); q=({**q[0],'bocca':.30,'testa':.18},)+q[1:]; w=ls(s,0,.45); dr=U(mix(.86,.50+.12*math.sin(s*7),w),mix(-.42,-.36,w),mix(-.40,-1.0,w)); av=(0,-1,.3)
        metti_(K,W.leo,'l',q,SL); m=(K['l']['bocca']+K['l']['zanna'])/2; preda(m,verso(dr,av),.95); K['l']['preda']=m+dr*.75
        k=ls(t,.3,ts); k2=ls(t,ts+.05,ts+1.2); cx=mix(mix(q[1][0]-.25,TX+.55,k*.7),TX+.45,k2); r=mix(mix(6.4,7.6,k),8.0,k2); a=math.radians(mix(-104,-88,ls(t,0,d))); camera((cx+r*math.cos(a),TY+r*math.sin(a),mix(1.1,1.35,k2)),(cx,0,mix(1.05,2.15,k2)),29,t=t,luce=1.35,f=34,scossa=.012*(t>ts)); c=(cx,0,0); togli=[(CAM_()[0],CAM_()[1],2.),(q[1][0],YT,.8),(q[1][0]+.8,YT-.3,.6)]; E=[(ts+.02,(TX+.3,YT,.05),45,1.7)]+[(ts+.25+.17*j,(TX+.12*(-1)**j,TY-.36,.9+.19*j),9,.8) for j in range(9)]
    elif n=='iena':
        ambiente('savana',sole=(-7,46,12)); tr=quando(n,'laughing')-.12; tn=quando(n,'usually')-.05; v=IE.VEL['passo']; tst=tr-.55; x=v*min(t,tst)-1.2; k=ls(t,tst-.30,tst+.02); ri=ls(t,tr-.25,tr)*(1-ls(t,tn-.35,tn)); ne=ls(t,tn-.1,tn+.35); w=math.sin(t*21)
        p=miscela({**cammina(t),'collo':-.10,'testaz':-.10*math.sin(t)},fermo_(t),k); p=miscela(p,{**fermo_(t),'collo':.14+.05*w,'testa':.28+.09*w,'bocca':.42+.30*w,'sch2':.03*w,'dz':-.03+.016*w,'testaz':-.22,'colloz':-.12},ri); gu=math.sin((t-tn)*4.6); p=miscela(p,{**fermo_(t),'collo':-.34,'testa':.22,'testaz':.50*gu,'colloz':.16*gu,'dz':-.13+.006*math.sin(t*38),'pitch':-.04,'bocca':.10,'coda':.8,'as':dict(x=-.08,z=0,a=0),'ad':dict(x=-.03,z=0,a=0)},ne); K['i']=W.ien.posa(0,p,(x,0,0))
        k1=ls(t,.3,1.5); k2=ls(t,tr-.5,tr+.2); k3=ls(t,tn-.3,tn+.5); a=math.radians(mix(mix(mix(-20,-58,k1),-38,k2),-30,k3)); r=mix(mix(mix(3.6,6.3,k1),3.7,k2),3.9,k3); cx=x+mix(mix(1.0,.10,k1),.85,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.0,1.15,k2)-.10*k3),(cx,0,mix(mix(1.10,.92,k1),1.22,k2)-.10*k3),27,t=t,luce=1.4,f=28); c=(x,0,0); togli=[(CAM_()[0],CAM_()[1],2.),(x+.9,-.4,.9)]+[(x+j*.6,0,.40) for j in range(-2,4)]
    elif n=='osso':
        ambiente('sera',sole=(-5.,46,9.)); tc=quando(n,'crushes')+.10; tk=quando(n,'snacks'); s=t-tc; pr=.03*math.sin(t*34)*ls(t,tc-.8,tc)*(s<0); im=math.exp(-max(0,s)*7)*(s>0)*min(1,max(0,s)/.08); ma=.16+.14*math.sin(s*13); bo=.52+pr if s<0 else mix(.12,ma,ls(s,.35,.6)); p=fermo_(t,collo=.02-.05*ls(t,tc-.6,tc)+.10*im,testa=.06+pr-.12*im+.04*math.sin(s*13)*(s>.5),testaz=-.16+.10*math.sin(t*1.2),bocca=bo,dz=-.03); K['i']=W.ien.posa(0,p,(0,0,0)); m=K['i']['bocca']*.5+K['i']['zanna']*.5+A(-.045,0,.012) if s<0 else None; k=ls(t,0,tc)
        if s<0: K['i']['osso']=m; [osso(i,m,rx(.05*math.sin(t*9)),.98) for i in(0,1)]
        else:
            p0=fermo_(tc,collo=-.03,testa=.06,testaz=-.16+.10*math.sin(tc*1.2),bocca=.52,dz=-.03); Kp=W.ien.posa(0,p0,(0,0,0)); m=Kp['bocca']*.5+Kp['zanna']*.5+A(-.045,0,.012); K['i']=W.ien.posa(0,p,(0,0,0)); K['i']['osso']=m
            for i,sg in((0,1),(1,-1)):
                z=max(.07,m[2]+1.5*s-4.9*s*s); tt=min(s,.72); osso(i,A(m[0]+.75*tt,sg*(.10+1.0*tt),z),rx(sg*5.2*tt)@rz(sg*2.0*tt),.98)
        a=math.radians(mix(-22,-44,ls(t,0,d))); r=mix(3.6,2.9,k)+.35*ls(s,0,.3); camera((1.15+r*math.cos(a),r*math.sin(a),1.22),(1.10,0,1.16),25,t=t,luce=1.5,f=30,scossa=.006*(s<0)*k+.075*im); fl=.55*max(0,1-s/.09)*(s>0); tinta='#f4ead2'; E=[(tc,tuple(m),110,2.4)]+[(tk+.26*j,(1.42,-.05,1.12),16,1.2) for j in range(4)]; togli=[(.2,0,1.),(CAM_()[0],CAM_()[1],1.8),(1.6,-.7,1.)]; c=(1.,0,.3)
        for j in range(2):
            e=s-j*.09
            if 0<e<.45: an[j].append(anello(m+A(.05,-.10,0),(.6,-1,.12),.08+e*1.4,.036*(1-e/.45)+.004,44))
    elif n=='vero':
        ambiente('savana',sole=(6,46,15)); t1,t2,t3=quando(n,'look')-.1,quando(n,'but')+0.,quando(n,'cats')-.05; t2=quando(n,'but',1); q=ls(t,t2-.05,t2+.75); w=math.sin(math.pi*min(1,max(0,(t-t2)/.95))); via=max(0,t-t2-.30); vv=IE.VEL['passo']*.85*1.35
        yh=mix(-1.72,-.84,q); K['i']=W.ien.posa(0,miscela(miscela(fermo_(t,testaz=-.42*ls(t,t1,t1+.35),colloz=-.18*ls(t,t1,t1+.35),bocca=.06),cammina(t,1.2),w*.8),fermo_(t,collo=-.58,testa=.02,dz=-.06,bocca=0.),ls(t,t2+.45,t3)),(mix(.02,-.30,q),mix(1.15,.86,q),0),yaw=yh,sc=1.0)
        yd=mix(-1.20,-2.72,ls(t,t2+.05,t2+.75)); K['d']=W.can.posa(0,miscela(fermo_(t,testaz=.30*ls(t,t1,t1+.3)+.35*math.sin((t-t2)*15)*ls(t,t2-.35,t2-.25)*(1-ls(t,t2+.1,t2+.3)),bocca=.25+.12*math.sin(t*8),coda=-.3,codav=9.,codaamp=.6),cammina(t,1.35),ls(t,t2+.1,t2+.4)),(-1.02+vv*via*math.cos(-2.72)*1.,-.42+vv*via*math.sin(-2.72)*.55,0),yaw=yd,sc=.85); K['c']=W.mic.posa(0,fermo_(t,collo=.05,testa=.12+.05*math.sin(t*2),coda=-.5,codaamp=.5,testaz=.25*(1-q)),(1.10,-.46,0),yaw=mix(-1.75,2.32,ls(t,t2,t2+.6)) if 0 else mix(-2.0,-3.96,ls(t,t2+.1,t2+.7)),sc=.52)
        k=ls(t,t2,t3+.3); camera((mix(-.05,.42,k),mix(-6.5,-6.0,k),1.15),(mix(-.05,.42,k),0,mix(.98,.90,k)),27,t=t,luce=1.45,f=36); togli=[(-.1,.4,1.6),(.9,-.6,1.1),(-1.1,-.7,1.1),(0,-6.,2.4)]; c=(0,-.5,0)
    else: # lo scontro
        ambiente('sera',sole=(6.5,46,12.5)); albero=True
        if n=='scontro':
            tl,tb=tempi_s(); I,L=iena_s(t),leo_s(t); q=traccia(t,[(0,-1.05,9.2,-84,1.85),(tl-.1,-.55,8.6,-86,1.80),(tb,.75,7.4,-82,1.30),(tb+.8,2.55,9.2,-86,1.35),(d,2.85,8.7,-83,1.25)]); PU=[(tb,A(.95,-.45,1.15),1.)]; sc=.07*urto(t,tb)+.05*urto(t,tb+.24)+.03*urto(t,tb+.8); E=[(tl,(TX+1.45,TY-.1,W.RAMO),36,1.5),(tb,(1.,-.4,1.2),70,2.1),(tb+.24,(1.3,-.3,.05),100,2.4),(tb+.80,(XL1-.3,0,.05),60,1.9)]+[(tb+.3+.09*j,(1.2+.06*j,-.35,.05),20,1.5) for j in range(6)]; fl=.7*max(0,1-(t-tb)/.10)*(t>tb)
        elif n=='lotta':
            tu,tm,h1,h2,h3=tempi_l(); I,L=iena_l(t),leo_l(t); q=traccia(t,[(0,2.85,8.7,-83,1.25),(tm-.1,2.95,7.7,-80,1.15),(tm+.9,2.85,7.2,-86,1.15),(h1-.8,3.05,8.7,-88,1.22),(h1,2.70,7.4,-84,1.32),(h3,2.40,7.1,-80,1.28),(h3+.9,2.55,8.6,-84,1.20),(d,2.70,9.2,-86,1.20)]); PU=[(tm,A(3.18,-.55,1.10),.8),(h1,A(2.95,-.50,1.25),1.),(h2,A(2.75,-.50,1.25),1.),(h3,A(2.45,-.50,1.20),1.25)]; sc=sum(.06*g*urto(t,a) for a,_,g in PU)+.018*(tm<t<tm+.9)+.05*urto(t,h3+.24); fl=min(1,sum(.55*g*max(0,1-(t-a)/.10)*(t>a) for a,_,g in PU)); E=[(tu-.2,(XI1,-.3,.05),40,1.5),(h3+.24,(1.4,-.3,.05),90,2.3)]+[(a,tuple(p),60,2.1) for a,p,_ in PU]+[(tm+.12+.14*j,(2.5+.5*(j%2),-.2,.05),18,1.5) for j in range(6)]+[(tm+1.34,(4.4,0,.05),45,1.6)]
        elif n=='attacco':
            tg=urti_g(); I,L=coppia_a(t); q=traccia(t,[(0,2.55,10.6,-90,1.35),(tg-.45,2.55,10.2,-90,1.35),(tg+.05,2.55,7.3,-86,1.25),(d,2.55,6.5,-68,1.22)]); PU=[(tg,A(MID,-.50,1.62),1.4)]+[(tg+.10+.42+.34*j,A(MID+.10*(-1)**j,-.45,1.70),.45) for j in range(7)]; sc=sum(.06*g*urto(t,a) for a,_,g in PU)+.008*(t>tg); fl=.9*max(0,1-(t-tg)/.12)*(t>tg); E=[(tg,(MID,-.3,1.3),110,2.6),(tg+.02,(MID,-.2,.05),60,2.2)]+[(a,tuple(p),16,1.5) for a,p,g in PU[1:]]+[(tg-.5+.07*j,((-1.0+.38*j) if j%2 else (6.0-.38*j),0,.05),22,1.7) for j in range(8)]
        else:
            tb=quando(n,'hyena')-.04; I,L=coppia_v(t,tb); q=traccia(t,[(0,2.55,6.5,-68,1.22),(tb-.05,2.50,6.3,-72,1.25),(tb+.8,.70,8.6,-86,1.45),(tb+1.7,-.70,9.4,-90,1.80),(tb+2.9,-.80,8.9,-89,2.0),(d,-.72,8.3,-87,2.0)]); PU=[(tb,A(MID+.05,-.50,1.65),1.5)]; sc=.008*(t<tb)+.085*urto(t,tb)+.06*urto(t,tb+.8); fl=.9*max(0,1-(t-tb)/.12)*(t>tb); E=[(tb,(MID,-.4,1.4),90,2.5),(tb+.8,(-.35,-.4,.05),110,2.5)]+[(tb+1.55+.07*j,(-.6-.25*j,YT,.05),20,1.5) for j in range(6)]+[(tb+2.15+.13*j,(TX+.12*(-1)**j,TY-.36,1.0+.2*j),9,.9) for j in range(7)]
        metti_(K,W.ien,'i',I,SI); metti_(K,W.leo,'l',L,SL); a=math.radians(q[2]); camera((q[0]+q[1]*math.cos(a),q[1]*math.sin(a),mix(1.05,1.15,u)),(q[0],0,q[3]),30,t=t,luce=1.4,scossa=sc,f=36); c=(q[0],0,0); corsia=[(-.10,.50)]; togli=[(CAM_()[0],CAM_()[1],2.2),(q[0],-1.0,.9)]
        for t0,p0,g in PU:
            for j in range(2 if g>.6 else 1):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.15,0),(.1,-1,.1),.10+e*2.1*g,.052*(1-e/.45)+.004,44))
    if albero: W.ALBERO.hide_render=False; W.ALBERO.location=(TX,TY,0)
    erba(T,alta=alta,dx=c[0],togli=togli,corsia=corsia)
    polvere(E,t,T,c,tinta); anelli(0,an[0][-3:]); anelli(1,an[1][-3:]); bpy.context.view_layer.update(); o={'flash':round(float(min(1,fl)),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__': # scene nomi.. larghezza cartella frazioni
    nomi=sys.argv[1].split(','); w=int(sys.argv[2]); out=sys.argv[3]; fr=[float(x) for x in sys.argv[4].split(',')]; prepara(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 6,1)
    for q in J:
        if q['n'] in nomi:
            for f in fr: T=q['a']+f*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(f*1000):03d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],f,flush=True)
