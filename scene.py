from mondo import *
import mondo as W, felini as FE, lupo as IE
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
XI1,XL1=1.45,4.05; XI2,XL2=.95,4.25; MID=2.55
def tempi_s(): return quando('scontro','leaps')-.46,quando('scontro','lands')+.12
XP=3.15 # dove aspetta il puma
def iena_s(t):
    """il lupo carica da sinistra e si ritrova il puma addosso"""
    tl,tb=tempi_s(); tc=quando('scontro','charges')-.30; v=IE.VEL['galoppo']*.86; x0=-1.75; tp=tb-(1.0-x0)/v
    p=miscela(bassoi(t),{**corre(t,.86),'bocca':.75},ls(t,tp-.12,tp+.10)); p=miscela(p,{**bassoi(t),'dz':-.22,'collo':-.30},ls(t,tc-.3,tc)*(1-ls(t,tp-.1,tp+.05))*.8)
    if t<tb: return p,terra(x0+v*max(0,t-tp),-.15),0.,None
    s=t-tb; k=ls(s,0,.26); return miscela(p,AGITA(t,mix(1.,.45,ls(s,.5,1.6))),ls(s,0,.12)),A(1.0+(XI1-1.0)*(1-math.exp(-s*4.5)),-.15,mix(CG,.30,ls(s,.02,.26))+.05*zompo(s,.26,.44)),0.,rx(-1.42*k)
def leo_s(t):
    """il puma salta altissimo e piomba sul lupo, poi si stacca all'indietro"""
    tl,tb=tempi_s(); c0=terra(XP,0,0,SL); cb=A(1.35,-.12,1.60)
    if t<tl: ca=ls(t,tl-.34,tl-.08); return miscela({**basso(t),'testa':.16,'bocca':.35+.3*ls(t,tl-1.2,tl-.8)},{**basso(t),'dz':-.36,'pitch':.10,'collo':-.10,'bocca':.3},ca),c0+A(.10*ca,0,0),math.pi,None
    if t<tb: u=(t-tl)/(tb-tl); c=(c0+A(.10,0,0))*(1-u)+cb*u+A(0,0,1.75*4*u*(1-u)); return miscela(miscela(basso(t),VOLO(t),ls(u,0,.18)),PRESA(t),ls(u,.72,1.)),c,math.pi,ry(-mix(.75,-.75,ls(u,0,.85))*ls(u,0,.12)*(1-.5*ls(u,.85,1)))
    s=t-tb; ta=.72
    if s<ta: u=s/ta; e=terra(XL1-.30,0,0,SL); k=ls(u,.72,1.); c=cb*(1-u)+e*u+A(0,0,.55*4*u*(1-u)); return miscela(miscela(PRESA(t),VOLO(t),ls(u,.05,.3)),basso(t),k),c,math.pi,ry(.375*(1-ls(u,0,.5))-.18*math.sin(math.pi*u))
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
def av_(e): return 1.45*(1-(1-min(1,e/.75))**1.7)
def tempi_v(): return quando('vince','cougar')-.04,quando('vince','pack')-.55,quando('vince','run')-.12
def coppia_v(t):
    """zampata decisiva del puma; poi arriva il branco e il puma scappa. Ritorna lupo, puma, due compagni"""
    tb,tp,tr=tempi_v(); pi,pl,o=lotta_in_piedi(t+10.,8.2)
    if t<tb: k=ls(t,tb-.30,tb-.06); q={**pl,'bocca':1.0,'testa':-.40,'collo':-.30}; z=zampata(t-tb); q['as']=dict(fk=z,mix=1.,apri=z[3]); return (pi,terra(MID-.47+o,-.06),.10,None),(miscela(pl,q,k),terra(MID+.47+o,.06,0,SL),math.pi+.10,None),[]
    s=t-tb; _,_,o=lotta_in_piedi(tb+10.,8.2); z=zampata(s); q={**pl,'bocca':1.0,'testa':-.40,'collo':-.30}; q['as']=dict(fk=z,mix=1.,apri=z[3])
    c0=terra(MID-.47+o,-.06); c1=A(-.40,-.30,.30); T=.80
    if s<T: u=s/T; k=ls(u,0,.24); c=c0*(1-u)+c1*u+A(-.25,0,.48)*k*(1-u)+A(0,0,1.10*4*u*(1-u)); I=(miscela(pi,AGITA(t),k),c,.10*(1-u),ry(1.02*k*(1-ls(u,.1,.5))+2*math.pi*ls(u,-.12,1.05)*min(1,u/.12))@rx(-1.35*ls(u,.55,1.)))
    else:
        e=s-T; al=ls(e,.30,.72); gr=ls(t,tp+.55,tp+.95); I=(miscela({**AGITA(t*.4),'bocca':.5},miscela(fermo_(t,collo=-.1),{**bassoi(t),'bocca':.55+.2*math.sin(t*12)},gr),al),A(-.40-.28*(1-math.exp(-e*4)),-.30,mix(.30,CG,al)),0.,rx(-1.35*(1-al)))
    giu=ls(s,.16,.60); av=ls(s,.7,1.6); xl=mix(MID+.47+o,2.55,av); L=miscela(q,basso(t),giu); L=miscela(L,cammina(t,1.1),math.sin(math.pi*av)*.8); pa=ls(t,tp+.35,tp+.75); L=miscela(L,{**basso(t),'dz':-.30,'pitch':.06,'collo':-.02,'testa':.25,'bocca':.9,'coda':-.3},pa); yl=math.pi+.10*(1-giu); gi=ls(t,tr-.16,tr+.24); w=max(0,t-tr-.06); v=FE.VEL['galoppo']*SL*.95; L=miscela(L,corre(t,.95),ls(t,tr-.05,tr+.20)); L=(L,A(xl+.55*gi+v*w,.06*(1-gi),CG*SL+.16*math.sin(math.pi*gi)),yl-math.pi*gi,None)
    R=[]; vi=IE.VEL['galoppo']*.80
    if t>tp-.3:
        for j,(xf,yf,dt) in enumerate(((.15,2.1,0.),(-1.25,-1.45,.22))): # compagni del branco
            ta=tp+.70+dt; d=max(0,ta-t); fe=ls(t,ta-.10,ta+.16); ins=max(0,t-tr-.20-.1*j); p=miscela({**corre(t+.17*j,.80),'bocca':.7},{**bassoi(t+j),'bocca':.55+.25*math.sin(t*11+j*2)},fe); p=miscela(p,{**corre(t+.17*j,.80),'bocca':.8},ls(ins,0,.15)*(1-ls(ins,.45,.75))); R.append((p,terra(xf-vi*d+av_(ins)*(1.-.25*j),yf,0,SI*.97),(-.22,.20)[j]*fe,None))
        ins=max(0,t-tr-.30)
        if ins>0: p,c,y,g=I; I=(miscela(p,{**corre(t,.80),'bocca':.8},ls(ins,0,.15)*(1-ls(ins,.45,.75))),c+A(av_(ins),0,0),y,g)
    return I,L,R
def metti_(K,B,n,q,sc): K[n]=corpo(B,0,q[0],q[1],q[2],q[3],sc)
def scena(n,t,d,T):
    K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#f2f7fc'; togli=[]; corsia=[]; alta=1.; albero=False
    for B in(W.leo,W.ien):
        for o in B.o: o.hide_render=True
    if n in('chi','squadra'):
        ambiente('sera',sole=(-6.5,46,15.5)); W.ROC.hide_render=False; W.ROC.location=(.80,1.75,0); tt=t if n=='chi' else t-4.6; a=quando('squadra','cougar')-.08 if n=='squadra' else 99; b=quando('squadra','wolf')-.08 if n=='squadra' else 99; k1=ls(t,a,a+.22)*(1-ls(t,a+.9,a+1.4)); k2=ls(t,b,b+.22)*(1-ls(t,b+1.1,b+1.6)); ro=ls(tt,.05,.35)*(1-ls(tt,2.2,2.9)) if n=='chi' else 0
        K['l']=W.leo.posa(0,miscela(fermo_(tt,bocca=.12,testaz=-.42,colloz=-.22,collo=-.10,testa=-.08+.03*math.sin(tt*2.2),piega=-.18),fermo_(tt,bocca=1.0+.05*math.sin(t*30),testaz=-.42,colloz=-.22,collo=-.02,testa=.16,piega=-.18,dz=-.08),max(ro*.8,k1)),(1.02,1.75,1.17),yaw=-1.95,sc=1.18)
        K['i']=W.ien.posa(0,miscela(fermo_(tt+1,bocca=.16+.08*math.sin(tt*2),testaz=.42,colloz=.22,collo=-.16,testa=-.02,piega=.15),fermo_(tt,bocca=.85+.05*math.sin(t*31),testaz=.40,colloz=.22,collo=-.10,testa=.12+.05*math.sin(t*16),piega=.15),max(ro*.8,k2)),(-.98,-.75,0),yaw=-1.12,sc=1.0); z=mix(7.1,6.6,ls(tt,-5,4)); camera((.05,-z,1.35),(.05,0,1.52),26.5,t=tt,scossa=.010*max(ro,k1,k2),luce=1.35); togli=[(-.2,-.6,1.0),(-.5,-1.9,.8)]
        if n=='squadra': E=[(a+.02,(.6,1.0,1.2),36,1.6),(b+.02,(-.2,-1.5,.05),40,1.6)]
    elif n=='lupo':
        ambiente('savana',sole=(8,46,13)); vel=.74; v=IE.VEL['galoppo']*vel; x=-12.5+v*t; K['i']=W.ien.posa(0,{**andatura('galoppo',t*vel),'t':t,'bocca':.34+.10*math.sin(t*12),'testaz':-.10*math.sin(t*1.3),'coda':.15},(x,0,0),sc=1.0); tm=quando(n,'thirty'); k=ls(t,.5,2.0); k2=ls(t,tm-.5,tm+.6); a=math.radians(mix(mix(-14,-58,k),-84,k2)); r=mix(mix(4.3,5.6,k),7.6,k2); cx=x+mix(mix(.75,.42,k),.45,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(.75,.95,k),1.25,k2)),(cx,0,mix(mix(1.02,.90,k),1.10,k2)),27,t=t,luce=1.15,f=30,scossa=.006); alta=.8; c=(x,0,0); togli=[(CAM_()[0],CAM_()[1],1.8),((cx+CAM_()[0])/2,CAM_()[1]/2,1.0)]; corsia=[(0,.42)]; pa=.50/vel/2; E=[(pa*j,(-12.5+v*pa*j-.45,-.05,.03),15,1.25) for j in range(max(0,int(t/pa)-5),int(t/pa)+1)]
    elif n=='ulula':
        ambiente('notte',sole=(4.5,46,19.5)); W.ROC.hide_render=False; W.ROC.location=(0,0,0); tu=.30; al=ls(t,tu-.25,tu+.45)*(1-ls(t,d-.55,d-.1)); w=.5+.5*math.sin(t*2.2); K['i']=W.ien.posa(0,miscela(fermo_(t,bocca=.05,collo=-.05),fermo_(t,collo=.34+.02*w,testa=.52+.03*w,bocca=.34+.06*math.sin(t*7),sch2=.06,pitch=.05,coda=.2,codaamp=.12),al),(-.15,0,1.17),yaw=.0,sc=.92)
        k=ls(t,0,d); a=math.radians(mix(-72,-98,k)); r=mix(6.9,8.4,ls(t,.8,d)); camera((.15+r*math.cos(a),r*math.sin(a),mix(1.55,1.75,k)),(.15,0,mix(2.05,2.45,k)),29,t=t,luce=1.05,f=32); togli=[(0,0,2.1),(CAM_()[0],CAM_()[1],1.8)]; c=(0,0,.3); m=K['i']['naso']*.6+K['i']['bocca']*.4; K['i']['muso']=m
        for j in range(12):
            e=t-tu-.30-j*.46
            if 0<e<1.5: an[j%2].append(anello(m+U(.62,-.05,.78)*(.12+1.45*e),(.22,-1,.18),.12+.80*e,.040*(1-e/1.5)+.006,48))
    elif n=='puma':
        ambiente('sera',sole=(-7.,46,10.)); v=FE.VEL['passo']*1.02; x=v*t-1.; ts=quando(n,'biggest')-.10; K['l']=W.leo.posa(0,{**andatura('passo',t),'t':t,'collo':-.22,'testa':.20,'dz':-.10+.012*math.sin(t*5),'testaz':-.14*math.sin(t*1.2),'bocca':.06,'coda':.10,'codaamp':.35},(x,0,0),sc=1.04); k=ls(t,.35,1.5); k2=ls(t,ts-.45,ts+.45); a=math.radians(mix(mix(-16,-60,k),-104,k2)); r=mix(mix(3.5,5.9,k),3.9-.3*ls(t,ts,d),k2); cx=x+mix(mix(1.05,.40,k),-.50,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(.90,.78,k2)),(cx,0,mix(mix(1.02,.92,k),.66,k2)),mix(26,26,k),t=t,luce=1.15,f=28); alta=.7; c=(x,0,0); togli=[(CAM_()[0],CAM_()[1],1.9),((cx+CAM_()[0])/2,CAM_()[1]/2,1.3)]+[(x+j*.55,0,.50) for j in range(-3,5)]; K['l']['coscia']=(K['l']['groppa']+A(.08,0,-.42))
    elif n=='salto':
        ambiente('savana',sole=(-6,46,26)); albero=True; HX,HY=.35,-.10; sc_=.80; tl=quando(n,'straight')-.30; ta=tl+1.25; cg=CG*sc_; x0=-1.62; c0=A(x0,.55,cg); c1=A(HX+1.05,.75,W.RAMO+cg)
        if t<tl: ca=ls(t,tl-.75,tl-.18); gu=ls(t,.15,.6); q=(miscela(fermo_(t,collo=.18*gu,testa=.30*gu,bocca=.05),{**fermo_(t),'dz':-.42,'pitch':.20,'collo':.10,'testa':.34,'bocca':.15,'coda':-.25,'codaamp':.6},ca),c0,0.,None)
        elif t<ta:
            u=(t-tl)/(ta-tl); h=1-(1-min(1,u/.80))**2; zt=W.RAMO+.60+cg; zz=mix(cg,zt,h) if u<.80 else mix(zt,c1[2],((u-.80)/.20)**2); kx=ls(u,.45,1.); q=(miscela(miscela({**fermo_(t),'dz':-.42,'pitch':.2},VOLO(t),ls(u,0,.10)),basso(t),ls(u,.86,1.)),A(mix(x0,c1[0],kx),mix(.55,.75,kx),zz),0.,ry(mix(mix(.35,1.25,ls(u,0,.15)),-.28,ls(u,.40,.86))*(1-ls(u,.88,1.))))
        else: s=t-ta; q=(miscela({**basso(t),'dz':-.38},fermo_(t,testaz=-.55*ls(s,.5,.9),colloz=-.25*ls(s,.5,.9),bocca=.10,collo=.05),ls(s,.05,.55)),c1,0.,None)
        metti_(K,W.leo,'l',q,sc_); K['l']['sotto']=A(-.35,-.10,0.); K['l']['sopra']=A(-.35,-.10,W.RAMO); W.ALBERO.location=(HX,HY,0); k=ls(t,tl-.5,tl+.15); z=mix(6.2,13.4,k); camera((mix(-1.2,.05,k),-z,mix(1.1,2.6,k)),(mix(-1.2,.05,k),0,mix(1.15,4.25,k)),mix(28,30,k),t=t,luce=1.1,f=60,scossa=.02*urto(t,tl)+.03*urto(t,ta)); c=(0,0,0); togli=[(CAM_()[0],CAM_()[1],2.),(x0,.45,.9)]; E=[(tl,(x0-.2,.5,.05),60,2.0)]+[(ta+.03*j,(c1[0]-.6+.25*j,.3,W.RAMO+.05),16,1.6) for j in range(6)]
    elif n=='vero':
        ambiente('savana',sole=(6,46,15)); N=[quando(n,w)-.08 for w in('cougar','puma','mountain')]; tu=quando(n,'same')-.05; tw=quando(n,'world')-.05; k=ls(t,tu,tu+.42); pop_=[urto(t,q,7.)*min(1,max(0,t-q)/.05) for q in N]
        for j,(x0,y0) in enumerate(((0.,-.45),(-1.03,.25),(1.03,.25))):
            g=ls(t,N[j],N[j]+.20)*(1-ls(t,N[j]+.75,N[j]+1.1)); 
            if j and k>=1: continue
            dr=(1 if j==2 else -1 if j==1 else 0); p=miscela(fermo_(t+j*1.3,bocca=.06,testaz=.22*math.sin(t*1.1+j*2)),fermo_(t,bocca=.85,testa=.18,collo=-.02),g); K['l' if not j else f'l{j}']=W.leo.posa(j,p,(x0*(1-k),mix(y0,-.45,k),0.),yaw=-1.57-.14*dr*(1-k)+.10*(j==0)*math.sin(t*.9),sc=(.90+.06*pop_[j])*(1. if j==0 else mix(1.,.86,k)))
        z=mix(7.0,4.9,ls(t,tu,tu+.9))-.35*ls(t,tw,tw+.5); camera((0,-z,1.20),(0,0,mix(1.02,1.14,ls(t,tu,tu+.9))),27,t=t,luce=1.2,f=36,scossa=.05*urto(t,tu+.42)+.03*urto(t,tw)); fl=.6*max(0,1-(t-tu-.40)/.12)*(t>tu+.40); togli=[(0,-.3,1.3),(1.05,-.3,1.2),(-1.05,-.3,1.2),(0,-6.,2.4),(0,-3,1.3)]; c=(0,-.5,0); E=[(q,(x,y-.3,.05),30,1.4) for q,(x,y) in zip(N,((0.,-.45),(-1.03,.25),(1.03,.25)))]+[(tu+.40,(0,-.6,.5),90,2.3)]
        for j in range(3):
            e=t-tu-.40-j*.09
            if 0<e<.5: an[j%2].append(anello((0,-.9,1.0),(0,-1,.1),.15+e*2.2,.045*(1-e/.5)+.004,48))
    else: # lo scontro
        ambiente('sera',sole=(6.5,46,12.5)); R=[]; alz=0.
        if n=='scontro':
            tl,tb=tempi_s(); I,L=iena_s(t),leo_s(t); q=traccia(t,[(0,.80,12.6,-90,1.55),(tl-.75,.85,11.6,-89,1.50),(tl+.1,1.20,9.4,-87,1.65),(tb,1.25,7.6,-83,1.35),(tb+.8,2.55,9.2,-86,1.35),(d,2.85,8.7,-83,1.25)]); PU=[(tb,A(.95,-.45,1.15),1.)]; sc=.07*urto(t,tb)+.05*urto(t,tb+.24)+.03*urto(t,tb+.8); E=[(tl,(XP,-.1,.05),45,1.8)]+[(tb-.95+.14*j,(-2.0+.86*IE.VEL['galoppo']*.14*j,-.2,.05),18,1.5) for j in range(6)]+[(tb,(1.1,-.4,1.2),70,2.1),(tb+.24,(1.3,-.3,.05),100,2.4),(tb+.80,(XL1-.3,0,.05),60,1.9)]+[(tb+.3+.09*j,(1.2+.06*j,-.35,.05),20,1.5) for j in range(6)]; fl=.7*max(0,1-(t-tb)/.10)*(t>tb)
        elif n=='lotta':
            tu,tm,h1,h2,h3=tempi_l(); I,L=iena_l(t),leo_l(t); q=traccia(t,[(0,2.85,8.7,-83,1.25),(tm-.1,2.95,7.7,-80,1.15),(tm+.9,2.85,7.2,-86,1.15),(h1-.8,3.05,8.7,-88,1.22),(h1,2.70,7.4,-84,1.32),(h3,2.40,7.1,-80,1.28),(h3+.9,2.55,8.6,-84,1.20),(d,2.70,9.2,-86,1.20)]); PU=[(tm,A(3.18,-.55,1.10),.8),(h1,A(2.95,-.50,1.25),1.),(h2,A(2.75,-.50,1.25),1.),(h3,A(2.45,-.50,1.20),1.25)]; sc=sum(.06*g*urto(t,a) for a,_,g in PU)+.018*(tm<t<tm+.9)+.05*urto(t,h3+.24); fl=min(1,sum(.55*g*max(0,1-(t-a)/.10)*(t>a) for a,_,g in PU)); E=[(tu-.2,(XI1,-.3,.05),40,1.5),(h3+.24,(1.4,-.3,.05),90,2.3)]+[(a,tuple(p),60,2.1) for a,p,_ in PU]+[(tm+.12+.14*j,(2.5+.5*(j%2),-.2,.05),18,1.5) for j in range(6)]+[(tm+1.34,(4.4,0,.05),45,1.6)]
        elif n=='attacco':
            tg=urti_g(); I,L=coppia_a(t); q=traccia(t,[(0,2.55,10.6,-90,1.35),(tg-.45,2.55,10.2,-90,1.35),(tg+.05,2.55,7.3,-86,1.25),(d,2.55,6.5,-68,1.22)]); PU=[(tg,A(MID,-.50,1.62),1.4)]+[(tg+.10+.42+.34*j,A(MID+.10*(-1)**j,-.45,1.70),.45) for j in range(7)]; sc=sum(.06*g*urto(t,a) for a,_,g in PU)+.008*(t>tg); fl=.9*max(0,1-(t-tg)/.12)*(t>tg); E=[(tg,(MID,-.3,1.3),110,2.6),(tg+.02,(MID,-.2,.05),60,2.2)]+[(a,tuple(p),16,1.5) for a,p,g in PU[1:]]+[(tg-.5+.07*j,((-1.0+.38*j) if j%2 else (6.0-.38*j),0,.05),22,1.7) for j in range(8)]
        else:
            tb,tp,tr=tempi_v(); I,L,R=coppia_v(t); alz=1.75*ls(t,tp-.1,tr+.5); q=traccia(t,[(0,2.55,6.5,-68,1.22),(tb-.05,2.50,6.3,-72,1.25),(tb+.8,1.25,8.6,-86,1.35),(tp+.3,1.05,9.2,-90,1.35),(tr,1.05,10.8,-88,1.25),(tr+.7,1.20,10.4,-84,1.10),(d,.85,8.8,-78,1.05)]); PU=[(tb,A(MID-.05,-.50,1.65),1.5)]; sc=.008*(t<tb)+.085*urto(t,tb)+.06*urto(t,tb+.8)+.012*(t>tr); fl=.9*max(0,1-(t-tb)/.12)*(t>tb); E=[(tb,(MID,-.4,1.4),90,2.5),(tb+.8,(-.4,-.4,.05),110,2.5)]+[(tp+.05+.09*j,(-2.7+.38*j,.6,.05),16,1.5) for j in range(6)]+[(tr+.1+.10*j,(2.6+.62*j,0,.05),18,1.6) for j in range(7)]
            for j,g in enumerate(R): corpo(W.ien,j+1,g[0],g[1],g[2],g[3],SI*.97)
        metti_(K,W.ien,'i',I,SI); metti_(K,W.leo,'l',L,SL); a=math.radians(q[2]); camera((q[0]+q[1]*math.cos(a),q[1]*math.sin(a),mix(1.05,1.15,u)+alz),(q[0],0,q[3]),30,t=t,luce=1.4,scossa=sc,f=36); c=(q[0],0,0); corsia=[(-.10,.50)]; togli=[(CAM_()[0],CAM_()[1],2.2),(q[0],-1.0,.9)]
        for t0,p0,g in PU:
            for j in range(2 if g>.6 else 1):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.15,0),(.1,-1,.1),.10+e*2.1*g,.052*(1-e/.45)+.004,44))
    if albero: W.ALBERO.hide_render=False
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
