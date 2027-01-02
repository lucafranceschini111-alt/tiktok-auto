from mondo import *
import mondo as W
PAR=json.load(open(QUI+'/parole.json'))
def quando(n,parola,j=0): return [w['a'] for w in PAR if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
def mis(a,b,k):
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if q in('codaw','codaf','t'): o[q]=x if x is not None else y
        elif isinstance(x,dict) or isinstance(y,dict):
            if 'fk' in (x or {}) or 'fk' in (y or {}): u=tuple((x or {}).get('fk',(0,0,0)))+(0,0,0,0); v=tuple((y or {}).get('fk',(0,0,0)))+(0,0,0,0); o[q]=dict(fk=tuple(i*(1-k)+j*k for i,j in zip(u[:4],v[:4])))
            else: x=x or {}; y=y or {}; o[q]={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in {**x,**y}}
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def zompo(t,t0,t1): u=(t-t0)/(t1-t0); return 4*u*(1-u) if 0<u<1 else 0.
def urto(t,t0,v=6.): return math.exp(-max(0,t-t0)*v)*(t>=t0)
def spinta(t,t0,v=4.): return (1-math.exp(-max(0,t-t0)*v))*(t>=t0)
def traccia(t,L):
    if t<=L[0][0]: return np.array(L[0][1:],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=ls(t,a[0],b[0]); return np.array(a[1:],float)*(1-k)+np.array(b[1:],float)*k
    return np.array(L[-1][1:],float)
def CAM_(): return np.array(W.CAM.location)
def G(t,**x): return {**fermo_r(t),**x}                       # giganotosauro fermo
def S(t,**x): return {**fermo_r(t+.7),'codam':.12,**{'as':dict(fk=(.15+.06*math.sin(t*2.1),.1,0,.05)),'ad':dict(fk=(.05+.06*math.sin(t*2.1+1),.15,0,.05))},**x}
def Gb(t,**x): return G(t,dz=-.13,collo=-.14,testa=.10,bocca=.22+.05*math.sin(t*5),coda=.10,**x)   # basso, pronto a colpire
def Sb(t,**x): return S(t,dz=-.09,collo=.02,testa=-.02,bocca=.20+.05*math.sin(t*6),coda=.06,**{'as':dict(fk=(.85+.08*math.sin(t*4),.25,-.2,.15)),'ad':dict(fk=(.65+.08*math.sin(t*4+1),.35,-.2,.15))},**x)
def rugg(p,k,t,mx=.60,su_=.16): return {**p,'bocca':p.get('bocca',0)*(1-k)+(mx+.03*math.sin(t*37))*k,'collo':p.get('collo',0)+su_*k,'testa':p.get('testa',0)+.06*k+.014*math.sin(t*41)*k,'sch2':p.get('sch2',0)+.05*k}
def passo_g(s): return due(s/VRP,**RP)
def passo_s(s): return due(s/VRPs,**RPs)
def corsa_g(s): return due(s/VRC,**RC)
def zampata(e):
    """colpo d'artigli: e = tempo dal contatto -> (spalla, gomito, mano, apertura)"""
    c=ls(e,-.34,-.08); g=ls(e,-.06,.10); q=ls(e,.25,.65); v0=np.array([.75,.3,-.2,.15]); v1=np.array([2.05,-.15,-.55,.35]); v2=np.array([.15,.10,.35,-.10]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return tuple(v+(v0-v)*q)
# ---- lo scontro: spinosauro a sinistra, giganotosauro a destra, si combatte lungo x ----
def tempi_s(): a=quando('scontro','slashes'); return a+.16,quando('scontro','claws')-.10,quando('scontro','slams')+.14
def scontro(t):
    h1,h2,tb=tempi_s(); tr=quando('scontro','giganoto')-.05; tc=tb-.78
    # spino: avanza, due zampate, poi viene travolto
    xs=-.95+1.02*ls(t,h1-1.05,h1-.05)+.42*ls(t,h2-.60,h2)-1.55*spinta(t,tb,2.6); p=mis(Sb(t),{**passo_s(xs),'bocca':.25,'collo':.04,**{'as':dict(fk=(.85,.25,-.2,.15)),'ad':dict(fk=(.65,.35,-.2,.15))}},max(math.sin(math.pi*min(1,max(0,(t-h1+1.05)/1.0))),math.sin(math.pi*min(1,max(0,(t-h2+.62)/.6))))*.95)
    for h,l in((h1,'ad'),(h2,'as')):
        k=ls(t,h-.34,h-.08)*(1-ls(t,h+.3,h+.7)); p=dict(p); p[l]=dict(fk=zampata(t-h)) if h-.36<t<h+.66 else p[l]; p['pitch']=p.get('pitch',0)+.44*ls(t,h-.34,h-.08)*(1-ls(t,h-.04,h+.16))-.06*urto(t,h,5); p['bocca']=mix(p.get('bocca',0),.48,k); p['collo']=p.get('collo',0)+.20*k; p['colloz']=p.get('colloz',0)+.12*k; p['roll']=p.get('roll',0)+(.14 if l=='ad' else -.14)*ls(t,h-.08,h+.10)*(1-ls(t,h+.2,h+.6))
    p=rugg(p,ls(t,.55,.75)*(1-ls(t,1.15,1.4)),t,.48)
    s=t-tb
    if s>-.3: p=mis(p,S(t,bocca=.42,collo=.20,testa=.05,pitch=.05,dz=-.03,**{'as':dict(fk=(1.3,.1,0,.5)),'ad':dict(fk=(1.2,.1,0,.5))}),ls(s,-.30,-.05))
    if s>0: st={**due(.5-s*1.15,**{**RCs,'T':.70}),'bocca':.50}; p=mis(mis(p,{**st,'pitch':.46,'sch1':.10,'collo':-.30,'testa':.25,'coda':-.10,'roll':.12*math.sin(s*9),**{'as':dict(fk=(1.9+.5*math.sin(s*13),.1,0,.6)),'ad':dict(fk=(1.7+.5*math.sin(s*14+1),.1,0,.6))}},ls(s,0,.14)),Sb(t),ls(s,.75,1.35))
    I=(p,A(xs,-.20,.10*zompo(s,0,.34)),.10*math.sin(math.pi*min(1,max(0,s)/.9)),None)
    # giga: colpito due volte, indietreggia, ruggisce, carica
    x0=3.55-.0*t; xg=3.35+.12*spinta(t,h1,5)+.52*spinta(t,h2,4)+1.25*ls(t,h2+.35,tr+.15)-(3.35+.12+.52+1.25-(-.95+1.02+.42+2.52))*np.clip((t-tc)/(tb-tc),0,1)**1.7-.55*ls(s,0,.35)*1+.30*ls(s,.8,1.5)
    q=Gb(t); w=ls(t,h2+.35,h2+.55)*(1-ls(t,tr-.05,tr+.15)); q=mis(q,{**due(2-(t-h2)*1.05,**RP),'collo':-.06,'bocca':.25},w*.95)
    for h,sg in((h1,1),(h2,-1)): i=urto(t,h,4.2)*min(1,max(0,t-h)/.05); q=dict(q); q['testaz']=q.get('testaz',0)+.75*sg*i; q['colloz']=q.get('colloz',0)+.40*sg*i; q['testax']=.45*sg*i; q['collo']=q.get('collo',0)+.16*i; q['bocca']=q.get('bocca',0)+.3*i; q['roll']=q.get('roll',0)-.12*sg*i
    q=rugg(q,ls(t,tr,tr+.2)*(1-ls(t,tc-.15,tc)),t,.62,.20); q=mis(q,{**due(t*1.02,**RC),'collo':-.34,'testa':.16,'bocca':.16,'dz':-.16,'pitch':-.10},ls(t,tc-.05,tc+.14)*(1-ls(s,.10,.45))); q=dict(q); q['testa']=q.get('testa',0)+.40*ls(s,-.03,.10)*(1-ls(s,.4,.9)); q=rugg(q,ls(s,1.0,1.2)*(1-ls(s,1.9,2.2)),t,.58,.14)
    return I,(q,A(xg,.20,0),math.pi,None)
def tempi_l(): return quando('lotta','grabs')+.06,quando('lotta','free')-.05,quando('lotta','once')+.06,quando('lotta','twice')+.22
def lotta(t):
    tm,tf,b1,b2=tempi_l(); D0=3.55; DM=2.86
    lu=ls(t,tm-.30,tm); so=ls(t,tf,tf+.30); w=math.sin((t-tm)*13)*ls(t,tm,tm+.15)*(1-so)
    xs=.0+.30*lu-.18*so-.36*spinta(t,b1,6)-.85*spinta(t,b2,3.2); p=mis(Sb(t),S(t,bocca=.52,collo=.10,testa=.02,pitch=.10,dz=-.02,**{'as':dict(fk=(1.5,.2,-.3,.2)),'ad':dict(fk=(1.4,.2,-.3,.2))}),ls(t,tm-.5,tm-.22)*(1-ls(t,tm,tm+.1)))
    p=mis(p,S(t,bocca=.20,collo=.10+.05*w,testa=.02+.06*w,colloz=.10+.13*w,testaz=.16*w,dz=-.05,piega=.08*w,coda=.05,codam=.26,codaw=9,**{'as':dict(fk=(1.35+.15*w,.2,-.3,.0)),'ad':dict(fk=(1.25-.15*w,.2,-.3,.0))}),ls(t,tm-.06,tm)*(1-ls(t,tf,tf+.12)))
    for h,sg in((b1,1),(b2,-1)): i=urto(t,h,3.6)*min(1,max(0,t-h)/.05); p=dict(p); p['pitch']=p.get('pitch',0)+.16*i; p['collo']=p.get('collo',0)+.22*i; p['testaz']=p.get('testaz',0)+.45*sg*i; p['colloz']=p.get('colloz',0)+.25*sg*i; p['bocca']=p.get('bocca',0)+.34*i; p['roll']=p.get('roll',0)+.12*sg*i
    k=ls(t,b2+.02,b2+.12)*(1-ls(t,b2+.8,b2+1.2)); p=mis(p,{**due(.5-(t-b2)*1.1,**{**RCs,'T':.72}),'bocca':.45,'pitch':.22,'collo':-.05,**{'as':dict(fk=(1.6+.4*math.sin(t*12),.1,0,.4)),'ad':dict(fk=(1.5+.4*math.sin(t*13),.1,0,.4))}},k*.9); I=(p,A(xs,-.20,0),0.,None)
    li=ls(t,b1-.20,b1)*(1-ls(t,b1+.10,b1+.24))+ls(t,b2-.16,b2)*(1-ls(t,b2+.18,b2+.5)); xg=D0-.30*ls(t,tm-.9,tm-.2)-(D0-.30-.30-DM)*lu*1+.42*so-.50*ls(t,b1-.25,b1)+.10*ls(t,b1+.1,b1+.22)-.42*ls(t,b2-.18,b2)+.25*ls(t,b2+.5,b2+1.1)
    q=Gb(t); pr=ls(t,tm-.04,tm+.08)*(1-ls(t,tf+.02,tf+.22)); q=mis(q,G(t,bocca=.50+.08*math.sin(t*17),collo=.06-.05*w,testa=.16+.05*math.sin(t*11),colloz=-.42-.10*w,testaz=-.30-.10*w,roll=.06*w,dz=-.06,codam=.24,codaw=8,piega=-.06*w),pr); q=mis(q,{**due(2-(t-tf)*1.1,**RP),'collo':.22,'testa':.10,'bocca':.45},math.sin(math.pi*min(1,max(0,(t-tf)/.5)))*.9)
    for h in(b1,b2): q=mis(q,{**Gb(t),'collo':.06,'testa':.06,'bocca':.68,'pitch':.04,'dz':-.04},ls(t,h-.34,h-.16)*(1-ls(t,h-.12,h-.02))); q=mis(q,{**Gb(t),'collo':-.20,'testa':.12,'bocca':.16,'pitch':-.14,'dz':-.10,'testaz':.20*math.sin((t-h)*26)*urto(t,h,5)},ls(t,h-.12,h)*(1-ls(t,h+.14,h+.34)))
    q=rugg(q,ls(t,b2+.75,b2+.95)*(1-ls(t,b2+1.5,b2+1.8)),t,.58,.14); return I,(q,A(xg,.20,0),math.pi-.03*pr,None)
def tempi_a(): return quando('attacco','spins')-.05,quando('attacco','tail')+.02,quando('attacco','down')+.06
def attacco(t):
    """si gira di spalle e poi frusta con la coda: il giga crolla"""
    tg,tw,td=tempi_a(); y1=ls(t,tg,tg+.75); u=np.clip((t-(tw-.52))/.52,0,1); dopo=max(0,t-tw); yaw=.50*math.pi*y1+.50*math.pi*u**1.8+math.pi*(1-math.exp(-dopo*2.9))*ls(t,tw,tw+.02)
    vel=ls(t,tw-.45,tw-.05)*(1-ls(t,tw+.25,tw+.75)); ca=ls(t,tg+.55,tw-.5)*(1-ls(t,tw-.46,tw-.15)); xs=.10-.10*y1+.16*u; mv=max(math.sin(math.pi*min(1,max(0,(t-tg)/.8))),vel)
    p=mis(Sb(t),{**due(t*1.0,**{**RCs,'S':.34,'T':.52}),'collo':.06,'bocca':.3,**{'as':dict(fk=(.5,.3,-.2,.3)),'ad':dict(fk=(.5,.3,-.2,.3))}},mv*.85); p=dict(p); cz=-.16*math.sin(math.pi*min(1,max(0,(t-tg)/.9)))-.17*ca-.24*ls(t,tw-.50,tw-.28)*(1-ls(t,tw-.22,tw+.03))+.20*ls(t,tw-.16,tw+.10)*(1-ls(t,tw+.25,tw+.8)); p['codaz']=cz; p['codam']=.05; p['coda']=.07+.05*vel; p['piega']=-.25*vel; p['colloz']=.45*ca+.30*vel; p['testaz']=.55*ca+.25*vel; p['roll']=p.get('roll',0)-.12*vel; p=rugg(p,ls(t,td+.35,td+.6),t,.50)
    I=(p,A(xs,-.18,0),yaw,None)
    av=ls(t,tg+.7,tw-.25); xg=3.75-(3.75-2.92)*av+.55*spinta(t,tw,3.2); q=mis(Gb(t),{**passo_g(-xg),'collo':-.06,'testa':.08,'bocca':.34+.2*av},math.sin(math.pi*min(1,max(0,(t-tg-.7)/(tw-tg-.95))))*.95); q=mis(q,{**Gb(t),'bocca':.64,'collo':.04,'testa':.08},ls(t,tw-.5,tw-.2))
    s=t-tw; th=0.; z=0.
    if s>0:
        i=urto(t,tw,2.6)*min(1,s/.05); k=ls(s,0,.10); q=mis(q,G(t,bocca=.52,collo=.10,testa=.10,colloz=-.55*i,testaz=-.55*i,testax=-.4*i,pitch=.06,ps=dict(x=.02,z=.10*k,a=0),pd=dict(x=-.10,z=.30*ls(s,.05,.3),a=-.3)),k); f=np.clip(s/(td-tw),0,1); th=-1.36*(f**2.1); th+=.10*zompo(t,td,td+.26); dp=ls(t,td,td+.10); q=mis(q,G(t,bocca=.40+.10*math.sin(t*8),collo=-.10+.05*math.sin(t*5),testa=.05,coda=-.05,codam=.20,codaw=6,ps=dict(x=.10+.16*math.sin(t*9),z=.20+.10*math.sin(t*9+1),a=-.4),pd=dict(x=-.05+.16*math.sin(t*8+2),z=.24+.10*math.sin(t*8),a=-.3),**{'as':dict(fk=(.6*math.sin(t*12),.3,0)),'ad':dict(fk=(.6*math.sin(t*13+1),.3,0))}),ls(f,.35,1.)); z=.10*zompo(t,td,td+.26)+.05*ls(f,.6,1.)
    return I,(q,A(xg,.20,z),math.pi+.10*spinta(t,tw,4),rx(th) if s>0 else None)
def tempi_v(): return quando('vince','giganoto')+.02,quando('vince','legs')+.02,quando('vince','bite')+.02,quando('vince','spino')-.02
FI=(-1.05,3.75)
def vince(t):
    """spinta decisiva: lo spino finisce nel fiume; poi riemerge"""
    tb,tp,tz,tr=tempi_v(); o=.10*math.sin(t*4.2)+.03*math.sin(t*9); w=math.sin(t*7); s=t-tb
    p=S(t,bocca=.28+.18*max(0,math.sin(t*6.2)),collo=.12+.08*w,testa=.0+.06*math.sin(t*6),testaz=.16*math.sin(t*5),colloz=.10,pitch=.10,dz=-.03,**{'as':dict(fk=zampata(((t+.15)%.9)-.45)),'ad':dict(fk=zampata(((t+.6)%.9)-.45))}); q=mis(Gb(t,),{**Gb(t),'bocca':.30+.28*max(0,math.sin(t*6.2+2.4)),'collo':.02-.07*w,'testaz':-.18*math.sin(t*5.4),'colloz':-.16},.9)
    xs0=.10+o; xg0=2.98+o
    ca=ls(t,tb-.42,tb-.16); ur=ls(t,tb-.14,tb); q=mis(q,{**Gb(t),'dz':-.20,'collo':-.34,'testa':.10,'bocca':.15,'pitch':-.12},ca); q=mis(q,{**due(t*1.0,**RC),'dz':-.02,'collo':.10,'testa':.34,'bocca':.34,'pitch':.16},ls(s,-.04,.10)*(1-ls(s,.35,.7)))
    xg=xg0+.22*ca-.62*ls(t,tb-.14,tb+.10) if s<0 else None
    TV=.82
    if s<0: I=(p,A(xs0,-.20,0),0.,None,0)
    elif s<TV:
        u=s/TV; f=mis(p,S(t,bocca=.50,collo=.10,testa=.10,**{'as':dict(fk=(1.6+.7*math.sin(t*15),.2,0,.6)),'ad':dict(fk=(1.5+.7*math.sin(t*14+2),.2,0,.6))},ps=dict(x=.15+.2*math.sin(t*13),z=.25,a=-.4),pd=dict(x=-.1+.2*math.sin(t*12+2),z=.28,a=-.4),codam=.25,codaw=9),ls(u,0,.15)); c0=A(.10+.10*math.sin(tb*4.2)+.03*math.sin(tb*9),-.20,0); c1=A(FI[0],FI[1],-.75); c=c0*(1-u)+c1*u+A(0,0,1.25*4*u*(1-u)*.8); I=(f,c,.25*u,ry(.35*math.sin(math.pi*u))@rx(-.75*ls(u,0,.8)),0)
    else:
        e=s-TV; em=ls(t,tr-.30,tr+.02); gal=ls(e,.5,1.3); gi=.55*math.sin((t-tb-TV)*1.1)*(1-em)*gal; z=mix(mix(mix(-.75,-1.85,ls(e,-.15,.35)),-1.12,gal)+.03*math.sin(t*3)*gal,-.26,em)+.10*zompo(t,tr-.1,tr+.3); nu=S(t,bocca=.10,collo=.10,testa=-.02,codam=.20,codaw=4.5,ps=dict(x=-.3,z=.2,a=-.6),pd=dict(x=-.4,z=.2,a=-.6)); nu=mis(S(t,bocca=.50,collo=.10,testa=.10,**{'as':dict(fk=(1.6,.2,0,.6)),'ad':dict(fk=(1.5,.2,0,.6))},ps=dict(x=.15,z=.25,a=-.4),pd=dict(x=-.1,z=.28,a=-.4)),nu,ls(e,0,.4)); f=rugg(mis(nu,S(t,bocca=.3,collo=.20,testa=-.10,pitch=.12,colloz=-.25,**{'as':dict(fk=(1.3,.1,-.3,.4)),'ad':dict(fk=(1.2,.1,-.3,.4))}),em),ls(t,tr-.05,tr+.12)*(1-ls(t,tr+1.3,tr+1.6)),t,.52,.18); I=(f,A(FI[0]-.10*gal*(1-em)-.25*em+gi*.7,FI[1]+.05,z),mix(.25,-1.02,em)+gi*.5,rx(-.75*(1-ls(e,0,.45))),1)
    if s>=0:
        x1=2.98+.10*math.sin(tb*4.2)+.03*math.sin(tb*9)+.22-.56; av=ls(t,tb+.95,tp); st=ls(t,tp-.25,tp-.05); x=x1-.55*ls(s,0,.35)-.35*av; ya=math.pi+.72*ls(t,tb+.9,tp+.1)-1.15*ls(t,tr-.45,tr+.15); q=mis(q,G(t,bocca=.10),ls(s,.6,1.0)); q=mis(q,{**passo_g(av*.9),'bocca':.12},math.sin(math.pi*min(1,max(0,(t-tb-.95)/(tp-tb-.95))))*.9); q=dict(q)
        al=ls(t,tp-.32,tp-.12)*(1-ls(t,tp-.06,tp+.01)); q['pd']={**q.get('pd',{}),'z':q.get('pd',{}).get('z',0)+.34*al,'d':-.5*al}; q['dz']=q.get('dz',0)-.05*urto(t,tp,6); ap=ls(t,tz-.50,tz-.28)*(1-ls(t,tz-.07,tz)); q=mis(q,{**q,'bocca':.66,'collo':.14,'testa':.14},ap); q=rugg(q,ls(t,tz+.10,tz+.26)*(1-ls(t,tr-.5,tr-.25)),t,.62,.20); q=mis(q,G(t,bocca=.14,collo=.10,testa=-.02),ls(t,tr-.25,tr+.1))
        Gi=(q,A(x,.20-.45*ls(t,tb+.9,tp),0),ya,None)
    else: Gi=(q,A(xg,.20,0),math.pi,None)
    return I,Gi
H2O='#e8fbff'
def scena(n,t,d,T):
    gig,spi,os_=W.gig,W.spi,W.oss_; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#b99668'; onde=[]; CI=None
    for o in gig.o+spi.o+os_.o: o.hide_render=True
    if n in('chi','squadra'):
        ambiente('tramonto'); W.ROC.hide_render=False; W.ROC.location=(.95,1.75,0); tt=t if n=='chi' else t-3.63; a=quando('squadra','giga')-.08 if n=='squadra' else 99; b=quando('squadra','spino')-.08 if n=='squadra' else 99; k1=ls(t,a,a+.2)*(1-ls(t,a+.9,a+1.3)); k2=ls(t,b,b+.2)*(1-ls(t,b+.8,b+1.1)); ro=ls(tt,1.95,2.25)*(1-ls(tt,2.9,3.4)) if n=='chi' else 0
        K['g']=gig.posa(0,rugg(G(tt,bocca=.14,testaz=-.16+.04*math.sin(tt*1.3),colloz=-.14,piega=-.16,collo=-.06),max(ro,k1),t,.60,.12),(1.22,1.75,1.17),yaw=-2.18,sc=1.0)
        K['s']=spi.posa(0,rugg(S(tt+1,bocca=.12+.05*math.sin(tt*2),testaz=-.14,colloz=-.16,piega=-.14,collo=.05,**{'as':dict(fk=(.7+.06*math.sin(tt*3),.3,-.2,.15)),'ad':dict(fk=(.55+.06*math.sin(tt*3+1),.3,-.2,.15))}),max(ro*.9,k2),t,.46,.10),(-.86,-.35,0),yaw=-.80,sc=1.0); z=mix(7.5,6.9,ls(tt,-5,4)); camera((.05,-z,1.35),(.05,0,1.42),27,t=tt,scossa=.010*max(ro,k1,k2),luce=1.5)
        if n=='squadra': E=[(a+.02,(.6,1.0,1.2),36,1.6),(b+.02,(-.2,-1.2,.05),40,1.6)]
    elif n=='giga':
        ambiente('giorno'); tc=quando(n,'maybe')-.15; kc=ls(t,tc,tc+.6); vc=VRC*.62; e=max(0,t-tc); x=VRP*min(t,tc)-1.1+(VRP*e+(vc-VRP)*(e-.3*(1-math.exp(-e/.3)))); fa=t/RP['T']; p=mis(due(t,**RP),due((t-tc)*.92+.1,**{**RC}),kc); p=rugg({**p,'bocca':.10+.16*kc},ls(t,.15,.4)*(1-ls(t,1.0,1.3)),t); K['g']=gig.posa(0,p,(x,0,0)); k=ls(t,.6,1.7); a=math.radians(mix(mix(-24,-74,k),-50,kc)); r=mix(mix(4.6,9.6,k),7.4,kc); cx=x+mix(mix(1.1,-.10,k),.25,kc); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(-.1,tc,RP['T']/2)]+[math.exp(-(t-q)*9)*(t>=q) for q in np.arange(tc,6,.36)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(.72,1.15,k),.85,kc)),(cx,0,mix(1.38,1.10,k)),mix(25,28,k),t=t,luce=1.15,scossa=.018*im); c=(x,0,0); E=[(q,(VRP*q-1.1+.35,.2*(-1)**i,.03),26,1.3) for i,q in enumerate(np.arange(-.1,tc,RP['T']/2))]+[(tc+.25+.18*j,(x-.3-.15*j%1,.2*(-1)**j,.03),20,1.6) for j in range(0)]
        E+=[(tc+.2+.36*j,(VRP*tc-1.1+vc*(.36*j)+.5,.2*(-1)**j,.03),34,1.9) for j in range(8)]
    elif n=='denti':
        ambiente('giorno'); ts=quando(n,'slice')+.08; r1=max(0,t-ts); ap=ls(t,.05,.45); g=ls(t,ts-.05,ts+.05); al=ls(r1,.45,.75)*(1-ls(r1,1.3,1.6)); p=G(t,collo=-.02+.02*math.sin(t*1.5),testa=.03*ap-.05*g,testaz=.03*math.sin(t*1.7),bocca=mix(mix(.10,.60,ap),.03,g)); p=rugg(p,al,t,.58,.12); K['g']=gig.posa(0,p,(0,0,0)); m=K['g']['morso']*.5+K['g']['bocca']*.5
        en=ls(t,ts-.95,ts-.40); pos=m+A(.10,0,.0)+A(1.4,-.5,.5)*(1-en)
        if t>ts-.95:
            if t<ts: CI=(pos,rz(math.pi/2+1.2*(1-en))@ry(.05),.95)
            else: CI=[(A(1.66,0,1.58)+A(.15*sg*0+.5*r1,-sg*1.0*min(r1,.8),.55*r1-3.2*r1*r1).clip(-9,9)*A(1,1,1)+A(0,0,0),rz(math.pi/2)@ry(-sg*min(r1,.6)*3.),.95) for sg in(1,-1)]; CI=[(np.maximum(q,[-9,-9,.16]),g_,s_) for q,g_,s_ in CI]
        a=math.radians(mix(-64,-40,ls(t,0,ts))); r=mix(3.5,3.9,ls(t,ts-.9,ts))+.3*ls(r1,.3,1.); camera((1.50+r*math.cos(a),r*math.sin(a),1.48),(1.46,0,1.62),25,t=t,luce=1.15,f=30,scossa=.045*urto(t,ts)+.010*al); fl=.55*max(0,1-r1/.09)*(r1>0); E=[(ts,(1.66,-.05,1.6),60,1.9,'#f3e6c4',1.0,1.2)]; c=(1.4,0,.4)
        tb=quando(n,'blades')
        for j in range(2):
            e=t-tb-j*.16
            if 0<e<.6: an[j].append(anello(K['g']['morso']+A(.10,-.20,0),(.5,-1,0),.12+e*.9,.030*(1-e/.6)+.004,40))
            e=t-ts-j*.09
            if 0<e<.45: an[j].append(anello(A(1.72,-.25,1.6),(.4,-1,.1),.12+e*2.,.050*(1-e/.45)+.004,44))
    elif n=='spino':
        ambiente('giorno'); x=VRPs*t-1.0; tl=quando(n,'sail')-.15; ro=ls(t,.25,.5)*(1-ls(t,.95,1.2)); K['s']=spi.posa(0,rugg({**due(t,**RPs),'bocca':.10,'coda':.04,'codam':.16},ro,t,.46),(x,0,0)); k=ls(t,.55,1.5); k2=ls(t,tl-.25,tl+.45); a=math.radians(mix(mix(-22,-80,k),-86,k2)); r=mix(mix(5.0,10.2,k),5.4,k2); cx=x+mix(mix(1.25,-.16,k),.30,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(.75,1.15,k),1.45,k2)),(cx,0,mix(mix(1.25,1.08,k),1.52,k2)),mix(25,28,k),t=t,luce=1.15,scossa=.008*(t>0)); c=(x,0,0); E=[(q,(VRPs*q-1.+.35,.2*(-1)**i,.03),18,1.1) for i,q in enumerate(np.arange(-.1,5,RPs['T']/2))]
    elif n=='fiume':
        ambiente('mare'); W.TERRA.location=(0,0,-.9); W.PIANO.location=(0,0,-.9); ts=quando(n,'fish')+.06; td=quando(n,'tail')-.25; x=1.05*t-.8; g=ls(t,ts-.06,ts+.03); ap=ls(t,.45,1.0); lu=ls(t,ts-.35,ts)*(1-ls(t,ts+.3,ts+.9)); w=5.2; on_=math.sin(t*w)
        p=dict(t=t,pitch=.03+.05*math.sin(t*1.6),piega=.16*on_,colloz=-.12*on_+.0,testaz=-.10*on_,collo=-.34+.10*lu,testa=-.05,bocca=mix(mix(.08,.50,ap),.16,g),coda=.02,codam=mix(.24,.34,ls(t,td,td+.4)),codaw=w,codaf=1.2,ps=dict(x=-.55+.07*on_,z=.42,a=-1.25,d=-1.2),pd=dict(x=-.55-.07*on_,z=.46,a=-1.25,d=-1.2),**{'as':dict(fk=(-.75+.10*on_,-.35,-.2,.10)),'ad':dict(fk=(-.75-.10*on_,-.35,-.2,.10))}); zz=.75+.08*math.sin(t*1.7); K['s']=spi.posa(0,p,(x+.35*lu,0,zz),yaw=.04*on_); m=K['s']['morso']*.45+K['s']['bocca']*.55
        if t<ts: fp=m+A(.16+.62*(1-ls(t,.2,ts)),-.02+.05*math.sin(t*5),.02+.07*math.sin(t*3)*(1-ls(t,ts-.5,ts))); k_=ls(t,ts-.16,ts); fp=fp*(1-k_)+(m+A(-.02,0,0))*k_; W.pesce(fp,t*1.3,0.,.92)
        else: W.pesce(m+A(-.02,0,0),t*1.9,1.35*ls(t,ts,ts+.18),.92)
        W.pesci(t,(x+2.35 if t<ts else 1.05*ts-.8+2.35+2.0*(t-ts),.9,zz+1.05),via=1.6*ls(t,ts-.1,ts+1.1)); W.superficie(t)
        k=ls(t,.1,1.3); k2=ls(t,td-.05,td+.75); a=math.radians(mix(mix(-46,-74,k),-112,k2)); r=mix(mix(4.4,6.2,k),6.4,k2); cx=x+mix(mix(1.75,1.55,k),-1.10,k2); camera((cx+r*math.cos(a),r*math.sin(a),zz+mix(.55,1.0,k2)),(cx,0,zz+mix(1.05,1.10,k2)),mix(27,29,k2),t=t,luce=1.25,f=40,scossa=.03*urto(t,ts)); c=(cx,0,zz); tinta='#d8f8ff'; fl=.3*max(0,1-(t-ts)/.09)*(t>ts); E=[(ts,tuple(m),60,1.5,'#dffaff',1.4,-.9)]+[(.25*j,(1.05*.25*j-.8-2.2,.15*(-1)**j,zz+1.05),12,.7,'#c8f4ff',1.2,-.6) for j in range(20) if -1.3<t-.25*j<1.3]
        for j in range(2):
            e=t-ts-j*.09
            if 0<e<.5: an[j].append(anello(m+A(0,-.25,0),(.2,-1,.1),.12+e*1.9,.050*(1-e/.5)+.004,44))
    elif n=='vero':
        ambiente('museo'); tb=quando(n,'bombs')+.10; tr=quando(n,'destroyed')-.35; e=max(0,t-tb); cb=(.25,-.10,1.75); tre=ls(t,tr,tr+.3)*(1-ls(t,tb,tb+.6)); K['o']=os_.posa(0,dict(t=0,dz=-.03,bocca=.34,collo=.04,ps=dict(x=.10,z=0,a=0),pd=dict(x=-.12,z=0,a=0),testa=.006*math.sin(t*50)*tre,codam=.04,**{'as':dict(fk=(.5,.2,-.1)),'ad':dict(fk=(.35,.3,-.1))}),(.0,0,.24),yaw=-.10,sc=1.0,boom=e,cb=cb)
        if tb-.85<t<tb: v=(t-tb+.85)/.85; W.bomba(A(cb[0]+.25*(1-v),cb[1],cb[2]+.35+5.6*(1-v**1.5)))
        k=ls(t,0,tr); kk=ls(t,tr-.1,tb-.3); a=math.radians(mix(-62,-90,k)); r=mix(mix(6.2,7.6,k),8.4,kk); cx=mix(mix(.95,-.05,k),.05,kk); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(1.5,1.3,k),1.15,kk)),(cx,0,mix(mix(1.55,1.45,k),1.75,kk)),mix(28,30,k),t=t,luce=mix(1.0,1.5,max(0,1-e/.5)*(e>0)),f=60,mano=.6,scossa=.012*tre+.12*urto(t,tb,3.2)); fl=1.*max(0,1-(t-tb)/.22)*(t>tb); tinta='#d8c8a8'; c=(0,0,0); E=[(tb,cb,170,4.4,'#ff8a1e',1.0,.3,2.2),(tb,cb,120,3.2,'#ffe06a',.7,.2,2.4),(tb+.06,cb,150,3.4,'#5a5048',2.1,-.25,2.6),(tb+.10,(0,0,.4),110,3.6,'#9a8a74',2.2,-.10,2.)]+[(tr+.18*j,(-1.2+.6*j,-.1,2.6),12,.6,'#cbb898',1.3,1.1) for j in range(5)]
        for j in range(2):
            q=t-tb-j*.07
            if 0<q<.55: an[j].append(anello(A(*cb)+A(0,-.3,0),(.1,-1,.1),.2+q*5.2,.10*(1-q/.55)+.005,64))
    else: # lo scontro
        ambiente('tramonto')
        if n=='scontro':
            h1,h2,tb=tempi_s(); I,L=scontro(t); q=traccia(t,[(0,1.45,8.6,-62,1.55),(h1-.8,1.45,8.0,-68,1.50),(h1,1.62,6.3,-76,1.55),(h2-.5,1.80,6.6,-84,1.50),(h2,2.0,5.9,-90,1.55),(h2+1.0,3.0,8.2,-116,1.50),(tb-.55,2.9,8.2,-112,1.45),(tb,1.95,6.4,-96,1.45),(tb+.7,1.10,7.2,-84,1.45),(d,1.00,7.4,-70,1.45)]); PU=[(h1,A(1.52,-.50,1.45),.85),(h2,A(1.98,-.50,1.40),1.),(tb,A(1.55,-.50,1.15),1.5)]; E=[(a,tuple(p),60*g,2.1) for a,p,g in PU]+[(tb-.70+.16*j,(4.6-.42*j,.1*(-1)**j,.05),26,1.8) for j in range(5)]+[(tb+.12+.14*j,(.3-.22*j,-.1,.05),26,1.7) for j in range(6)]; E=[(a,p,int(m),f) for a,p,m,f in E]
        elif n=='lotta':
            tm,tf,b1,b2=tempi_l(); I,L=lotta(t); q=traccia(t,[(0,1.75,7.6,-70,1.50),(tm-.35,1.85,7.0,-74,1.50),(tm,1.95,5.4,-82,1.55),(tf-.2,1.95,5.0,-98,1.55),(tf+.25,1.70,6.3,-100,1.50),(b1,1.45,5.5,-94,1.52),(b2,1.15,5.4,-88,1.50),(b2+.7,.95,7.0,-76,1.45),(d,1.0,7.2,-72,1.45)]); PU=[(tm,A(2.15,-.50,1.50),1.1),(b1,A(1.28,-.50,1.35),1.),(b2,A(.95,-.50,1.35),1.3)]; E=[(a,tuple(p),int(60*g),2.1) for a,p,g in PU]+[(tm+.2+.22*j,(2.6+.3*(-1)**j,-.1,.05),16,1.4) for j in range(8)]+[(b2+.1+.15*j,(-.1-.15*j,-.1,.05),24,1.6) for j in range(6)]
        elif n=='attacco':
            tg,tw,td=tempi_a(); I,L=attacco(t); q=traccia(t,[(0,1.60,7.6,-72,1.45),(tg,1.50,7.4,-74,1.45),(tw-.7,1.35,7.2,-66,1.45),(tw,1.60,6.2,-74,1.45),(tw+.35,1.90,6.8,-84,1.35),(td,2.10,6.8,-94,1.15),(td+.5,1.75,7.4,-88,1.35),(d,1.65,7.4,-82,1.40)]); PU=[(tw,A(2.0,-.60,1.25),1.6)]; E=[(tw,(2.0,-.4,1.2),90,2.4),(td,(2.9,.7,.05),150,2.7),(td+.02,(1.8,.8,.05),80,2.2)]+[(tg+.10+.13*j,(.2*math.sin(j*2),-.1+.2*math.cos(j*2),.05),16,1.5) for j in range(20) if abs(t-tg-.1-.13*j)<1.3]
        else:
            tb,tp,tz,tr=tempi_v(); I,L=vince(t); sp=tb+.82; q=traccia(t,[(0,1.55,6.2,-70,1.52),(tb-.1,1.55,5.9,-74,1.52),(tb+.5,.95,8.2,-88,1.60),(sp+.3,.90,8.2,-90,1.35),(tp,1.25,6.8,-92,1.50),(tz+.3,1.35,6.3,-94,1.55),(tr-.35,.75,8.0,-92,1.35),(tr+.1,.45,7.7,-91,1.30),(d,.35,6.5,-91,1.32)]); PU=[(tb,A(1.45,-.50,1.20),1.6)]; onde=[(FI[0],FI[1],T-t+sp,1.6),(FI[0],FI[1],T-t+sp+.35,.9),(FI[0],FI[1],T-t+tr-.12,1.3)]+[(FI[0]+.3*math.sin(j),FI[1],T-t+sp+.9+.5*j,.35) for j in range(5)]; E=[(tb,(1.45,-.4,1.1),90,2.4),(sp,(FI[0],FI[1]-.1,.05),220,4.6,H2O,1.6,1.1,2.1),(sp+.08,(FI[0]+.5,FI[1]-.3,.05),130,3.6,H2O,1.5,1.1,1.9),(tp,(1.6,-.5,.04),70,2.2),(tr-.12,(FI[0]+.2,FI[1]-.3,.05),170,3.7,H2O,1.5,1.1,1.9)]
        fl=min(1,sum(.55*g*max(0,1-(t-a)/.10)*(t>a) for a,_,g in PU)); sc=sum(.052*g*urto(t,a) for a,_,g in PU)
        if n=='attacco': sc+=.085*urto(t,td)
        if n=='vince': sc+=.05*urto(t,sp)+.05*urto(t,tp)+.012*(t<tb)
        K['s']=spi.posa(0,I[0],I[1],yaw=I[2],giro=I[3]); K['g']=gig.posa(0,L[0],L[1],yaw=L[2],giro=L[3]); a=math.radians(q[2]); cz=.60+(1.0*ls(t,tempi_v()[0],tempi_v()[0]+.7) if n=='vince' else 0); camera((q[0]+q[1]*math.cos(a),q[1]*math.sin(a),cz),(q[0],0,q[3]+.16),30,t=t,luce=1.3,scossa=sc,f=40); c=(q[0],0,0)
        for t0,p0,g in PU:
            for j in range(2):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.15,0),(.1,-1,.1),.10+e*1.9*g,.050*(1-e/.45)+.004,44))
    if CI: [W.cibo(i,*((CI[i]) if isinstance(CI,list) else CI)) for i in(0,1)]
    natura(T); W.fiume(T,onde)
    polvere(E,t,T,c,tinta); anelli(0,an[0][-3:]); anelli(1,an[1][-3:]); bpy.context.view_layer.update(); o={'flash':round(float(min(1,fl)),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
