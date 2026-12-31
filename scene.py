from mondo import *
import mondo as W, felini as FE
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
def puntom(p,nome,loc=(0,0,0),yaw=0.,sc=1.):
    D=W.mam.D; R,Tr=D.scheletro(p); os_,q=D.CH[nome]; i=D.IX[os_]; return (rz(yaw)*sc)@(R[i]@A(*q)+Tr[i])+A(*loc)
def telaio(p,osso,q,loc=(0,0,0)):
    """punto e orientamento nel mondo di un punto attaccato a un osso del mammut (yaw 0, scala 1)"""
    D=W.mam.D; R,Tr=D.scheletro(p); i=D.IX[osso]; return R[i]@A(*q)+Tr[i]+A(*loc),R[i]
def zompo(t,t0,t1): u=(t-t0)/(t1-t0); return 4*u*(1-u) if 0<u<1 else 0.
def urto(t,t0,v=6.): return math.exp(-max(0,t-t0)*v)*(t>=t0)
def traccia(t,L):
    if t<=L[0][0]: return np.array(L[0][1:],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=ls(t,a[0],b[0]); return np.array(a[1:],float)*(1-k)+np.array(b[1:],float)*k
    return np.array(L[-1][1:],float)
SG=.80 # scala del felino negli scontri
CG=.80 # altezza del suo centro
def gatto(k,p,c,yaw=0.,giro=None,sc=SG):
    """felino messo per il centro del corpo, cosi' puo' girare su se stesso in aria"""
    G=giro if giro is not None else np.eye(3); return W.smi.posa(k,p,A(*c)-G@(rz(yaw)@A(0,0,CG)*sc),yaw=yaw,sc=sc,giro=G)
def attera(x,y=0.,z=0.,sc=SG): return A(x,y,CG*sc+z)
def fermo_s(t): return {**fermo(t),'t':t,'codaamp':.30,'bocca':.05}
def basso(t): return {**fermo(t),'t':t,'dz':-.20+.01*math.sin(t*3),'collo':-.22,'testa':.26,'sch1':.05,'bocca':.35,'codaamp':.5}
def corre(t,v=1.): return {**andatura('galoppo',t*v),'t':t,'bocca':.30}
def cammina_s(t,v=1.): return {**andatura('passo',t*v),'t':t,'bocca':.04}
VOLO=lambda t:dict(t=t,**{'as':dict(fk=(1.20,.35,-.3),apri=.12),'ad':dict(fk=(1.05,.45,-.3),apri=.12),'ps':dict(fk=(-.85,-.35,-.5),apri=.08),'pd':dict(fk=(-.70,-.45,-.5),apri=.08)},collo=-.05,testa=.18,bocca=.95,coda=.5)
PRESA=lambda t:dict(t=t,**{'as':dict(fk=(.62,.25,.1),apri=.78),'ad':dict(fk=(.50,.35,.1),apri=.78),'ps':dict(fk=(.30,.35,.1),apri=.72),'pd':dict(fk=(.15,.45,.1),apri=.72)},collo=-.10,testa=-.15,bocca=.55,coda=.3,codav=9.,codaamp=.5)
AGITA=lambda t:dict(t=t,**{'as':dict(fk=(.7+.6*math.sin(t*15),.4,0),apri=.35),'ad':dict(fk=(.5+.6*math.sin(t*14+2),.5,0),apri=.35),'ps':dict(fk=(-.2+.6*math.sin(t*13+1),-.2,0),apri=.35),'pd':dict(fk=(.1+.6*math.sin(t*16+3),-.1,0),apri=.35)},collo=.1,testa=.1,bocca=1.0,coda=.2,codav=12.,codaamp=.6)
R_=lambda t0,**x:{**fermo_e(t0),**x}
SU_=[.95,.60,.45,.30,.10,-.20,-.45]
def alza(p,k,t): return miscela(p,{**p,'tro':[q+.04*math.sin(t*7+i) for i,q in enumerate(SU_)],'troz':[0]*NT,'ore':1.0+.12*math.sin(t*7),'bocca':.42,'collo':p.get('collo',0)+.08,'testa':p.get('testa',0)+.16},k)
# ---- le mosse dello scontro (mammut fermo in x=0, muso verso +x) ----
SPA=(-.20,0,1.62) # punto della schiena dove si aggrappa il felino (osso torace)
XA,XB=3.20,4.50   # dove atterra dopo il primo volo e dopo le zanne
ATT=[0.,0.]; PK_=A(2.1,-.2,1.2); XV,YV=2.85,.95
def su_schiena(t,pm,loc=(0,0,0),k=1.):
    q,R=telaio(pm,'torace',SPA,loc); w=math.sin(t*13)*k; G=R@ry(.17)@rx(.10*w); return q+R@A(0,0,.15),G
def schiena_(t,tb):
    s=max(0,t-tb); im=math.exp(-s*4)*(s>0); k=ls(s,.05,.35); p=R_(t+2,ore=.35+.2*math.sin(t*3),testaz=-.10*ls(t,.8,1.6)); p=miscela(p,{**p,'collo':.08+.05*math.sin(t*9),'testa':.10+.06*math.sin(t*9+1),'testaz':.22*math.sin(t*7.5),'ore':1.0+.2*math.sin(t*11),'bocca':.25,'roll':.055*math.sin(t*7.5),'piega':.12*math.sin(t*7.5+.8),'tro':[.5+.15*math.sin(t*8),.4,.3,.2,.1,-.1,-.3],'troz':[.20*math.sin(t*8+i*.5) for i in range(NT)]},k); p['dz']=p.get('dz',0)-.09*im; p['pitch']=p.get('pitch',0)+.03*im; return p,None
def salto1(t,ta,tl,tb,pm):
    """si acquatta dietro, corre, salta e atterra sulla schiena"""
    x0,xl=-4.35,-2.75; v=VEL['galoppo']*SG
    if t<tl:
        r=tl-t; x=max(x0,xl-v*r); mo=ls(x,x0,x0+.35); k=ls(t,ta-.05,ta+.12); p=miscela(basso(t),corre(t),k); p=miscela(p,{**basso(t),'dz':-.24,'pitch':.10},ls(t,tl-.13,tl)); return p,attera(x),0.,None
    qf,Gf=su_schiena(t,pm)
    if t<tb: u=(t-tl)/(tb-tl); a=attera(xl); c=a*(1-u)+qf*u+A(0,0,.62*4*u*(1-u)); pit=.62*(1-u)**1.0-.20*u; p=miscela(miscela(basso(t),VOLO(t),ls(u,0,.22)),PRESA(t),ls(u,.74,1.)); k=ls(u,.8,1.); G=ort(ry(pit)*(1-k)+Gf*k); return p,c,0.,G
    s=t-tb; w=math.sin(t*13); p=miscela(PRESA(t),{**PRESA(t),'collo':-.30+.05*w,'testa':-.45+.06*w,'bocca':.30},ls(s,.12,.35)); return p,qf-A(0,0,.05*math.exp(-s*6)),0.,Gf
def mam_lotta(t,to,tk):
    p,_=schiena_(t+2,1.); b=ls(t,to-.42,to-.06); f=ls(t,to-.04,to+.14); h=ls(t,to+.32,to+.62)
    ra={'pitch':.30,'as':dict(x=.10,z=.52,a=-.35),'ad':dict(x=.16,z=.62,a=-.35),'dz':-.02,'collo':.10,'testa':.12,'bocca':.35,'tro':list(SU_),'troz':[0]*NT,'ore':1.1}
    ca={'pitch':-.30,'dz':.02,'ps':dict(x=-.16,z=.46,a=-.7),'pd':dict(x=-.24,z=.58,a=-.8),'collo':-.05,'testa':-.30,'bocca':.3,'tro':[.2,.3,.4,.4,.3,.2,.1],'troz':[0]*NT,'ore':1.0}
    b0=R_(t,ore=.7+.2*math.sin(t*4),collo=-.02,testa=.02,testaz=.04*math.sin(t*2)); p=miscela(p,{**R_(t),**ra},b); p=miscela(p,{**R_(t),**ca},f); p=miscela(p,b0,h)
    giu={**b0,'collo':-.20,'testa':-.36,'tro':[-.55,-.35,-.2,.1,.3,.5,.6],'ore':.9,'dz':-.05,'pitch':-.03}; su={**b0,'collo':.20,'testa':.46,'testaz':-.05,'tro':[.55,.55,.5,.4,.2,-.1,-.3],'ore':1.1,'pitch':.05,'bocca':.35}
    p=miscela(p,giu,ls(t,tk-.75,tk-.22)); p=miscela(p,su,ls(t,tk-.13,tk+.10)); p=miscela(p,alza(b0,.7,t),ls(t,tk+.55,tk+1.1)); return p
def gatto_lotta(t,to,tr,tk,pm):
    tv=to+.06; ATT[0]=tv+.80; tz=tk-.50
    if t<tv: qf,Gf=su_schiena(t,pm); w=math.sin(t*13); k=ls(t,to-.40,to-.1); return miscela({**PRESA(t),'collo':-.30+.05*w,'testa':-.45+.06*w,'bocca':.30},AGITA(t),k*.7),qf+A(0,0,.10*k),0.,Gf
    if t<ATT[0]: # vola sopra la testa e si rigira
        qf,Gf=su_schiena(tv,mam_lotta(tv,to,tk)); u=(t-tv)/.80; e=attera(XA); c=qf*(1-u)+e*u+A(0,-.25*math.sin(math.pi*u),1.15*4*u*(1-u)); k=ls(u,0,.12); G=ort(Gf*(1-k)+np.eye(3)*k)@ry(-2*math.pi*ls(u,0,.96)) if u<.12 else ry(-2*math.pi*ls(u,0,.96)); p=miscela(AGITA(t),{**basso(t),'dz':-.10},ls(u,.80,1.)); return p,c,math.pi*ls(u,.15,.85),G
    if t<tz-.62: s=t-ATT[0]; k=math.exp(-s*3.5); return miscela({**basso(t),'dz':-.36*k-.18*(1-k),'bocca':.9*k+.3},{**basso(t),'bocca':.8},ls(s,.3,.8)),attera(XA+.35*(1-math.exp(-s*4))),math.pi,None
    xs=XA+.35; v=VEL['galoppo']*SG; pk=mam_lotta(tk,to,tk); q=puntom(pk,'zmezzod')*A(1,0,1)+A(.42,0,.20); PK_[:]=q+A(.10,-.25,.35)
    x1=2.95
    if t<tz: k=ls(t,tz-.62,tz-.40); x=xs-(xs-x1)*ls(t,tz-.42,tz+.10)/.93; p=miscela({**basso(t),'dz':-.26,'bocca':.6},corre(t),k); return miscela(p,{**basso(t),'dz':-.22,'pitch':.10},ls(t,tz-.10,tz)),attera(max(x1,x)),math.pi,None
    if t<tk: u=(t-tz)/(tk-tz); c=attera(x1)*(1-u)+q*u+A(0,0,.40*4*u*(1-u)); return miscela(miscela(basso(t),VOLO(t),ls(u,0,.25)),{**VOLO(t),'bocca':1.3,'testa':.3},u),c,math.pi,ry(-.50*(1-u*.4))
    ATT[1]=tk+.72; u=(t-tk)/.72; e=attera(XB,0,-.30)
    if u<1: c=q*(1-u)+e*u+A(0,0,1.10*4*u*(1-u)); return AGITA(t),c,math.pi,ry(-.30-(2*math.pi-.30)*u)@rx(1.35*ls(u,.45,1.)) # capriola all'indietro, cade su un fianco
    s=t-ATT[1]; sc=.50*(1-math.exp(-s*4)); al=ls(s,.55,1.15); p=miscela({**AGITA(t*.35),'bocca':.5},{**basso(t),'bocca':.5},al); return p,A(XB+sc,0,mix(CG*SG-.30,CG*SG,al)),math.pi,rx(1.35*(1-al))
def mam_x(t,tg):
    v=VEC*.88; t0=.72; return 0. if t<t0 else v*(t-t0)*min(1,(t-t0)/.5)**.8 if t<tg-.02 else mam_x(tg-.021,tg)+.30*(1-math.exp(-(t-tg+.021)*4))
def testata(t,k=1.): return {'collo':.04+.10*math.sin(t*8.5)*k,'testa':.04+.13*math.sin(t*8.5+.9)*k,'testaz':.20*math.sin(t*6.7)*k,'colloz':.10*math.sin(t*6.7)*k,'ore':1.1+.2*math.sin(t*12),'bocca':.35,'tro':[.25+.2*math.sin(t*9),.45,.5+.2*math.sin(t*9+1),.4,.2,-.1,-.3],'troz':[.25*math.sin(t*9+i*.5) for i in range(NT)]}
def mam_carica(t,tg):
    b0=R_(t,ore=.9+.15*math.sin(t*5),collo=-.04); ca={**passo_e(t*.88,EC),'collo':-.12+.04*math.sin(t*10),'testa':-.08,'ore':1.1,'bocca':.2,'tro':[.35,.45,.5,.4,.2,0,-.2],'troz':[0]*NT}; p=miscela(alza(b0,.7*(1-ls(t,.35,.75)),t),ca,ls(t,.62,.88)); s=t-tg; p=miscela(p,{**b0,**testata(t),'roll':.04*math.sin(t*6.7)},ls(s,-.04,.22)); im=math.exp(-max(0,s)*5)*(s>0); p['testa']=p.get('testa',0)+.18*im; p['dz']=p.get('dz',0)-.05*im; return p,A(mam_x(t,tg),0,0)
FRO=(1.22,0,1.66)
def su_muso(t,pm,lm,k=1.):
    q,R=telaio(pm,'testa',FRO,lm); w=math.sin(t*12)*k; return q+R@A(.15,0,.04),R@ry(-.98)@rx(.07*w)
PRM=lambda t:dict(t=t,**{'as':dict(fk=(.30,.45,.3),apri=.50),'ad':dict(fk=(.20,.55,.3),apri=.50),'ps':dict(fk=(.35+.10*math.sin(t*11),.25,.1),apri=.60),'pd':dict(fk=(.25+.10*math.sin(t*12+2),.35,.1),apri=.60)},collo=-.30,testa=-.50+.06*math.sin(t*12),bocca=.45,coda=-.2,codav=9.,codaamp=.5)
def gatto_carica(t,tg,pm,lm):
    X0=XB+.50; tz=tg-.52; xz=mam_x(tg,tg)+2.75
    if t<tz: k=ls(t,tz-.42,tz-.25); x=mix(X0,xz,ls(t,tz-.45,tz+.05)/.97 if t<tz else 1); p=miscela({**basso(t),'bocca':.7+.2*math.sin(t*4)},corre(t),k*.8); return miscela(p,{**basso(t),'dz':-.24,'pitch':.12},ls(t,tz-.12,tz)),attera(x),math.pi,None
    qf,Gf=su_muso(t,pm,lm)
    if t<tg: u=(t-tz)/(tg-tz); c=attera(xz)*(1-u)+qf*u+A(0,0,.35*4*u*(1-u)); k=ls(u,.45,1.); return miscela(miscela(basso(t),VOLO(t),ls(u,0,.25)),PRM(t),ls(u,.70,1.)),c,math.pi,ort(ry(-.50)*(1-k)+Gf*k)
    return PRM(t),qf,math.pi,Gf
def mam_vince(t,t0):
    b0=R_(t,ore=.9+.15*math.sin(t*4),collo=.03); p={**b0,**testata(t+9)}; g=ls(t,t0-.30,t0-.06); p=miscela(p,{**p,'collo':-.22,'testa':-.34,'testaz':0,'colloz':0},g); p=miscela(p,{**b0,'collo':.24,'testa':.50,'ore':1.2,'bocca':.5,'tro':list(SU_),'troz':[0]*NT,'pitch':.06},ls(t,t0-.06,t0+.12)); s=t-t0; ra=ls(s,.30,.75)*(1-ls(s,.88,1.02)); p=miscela(p,alza(b0,1.,t),ls(s,.25,.7)); p=miscela(p,{**p,'pitch':.22,'as':dict(x=.10,z=.40,a=-.3),'ad':dict(x=.16,z=.48,a=-.3)},ra); return p,A(0,0,0)
def gatto_vince(t,t0,pm,lm):
    if t<t0: qf,Gf=su_muso(t,pm,lm); return PRM(t),qf,math.pi,Gf
    q,G0=su_muso(t0,mam_vince(t0,t0)[0],lm); u=(t-t0)/.78; e=attera(XV,YV,-.30)
    if u<1: c=q*(1-u)+e*u+A(0,-.2*math.sin(math.pi*u),1.35*4*u*(1-u)); return AGITA(t),c,math.pi,ry(-.98-(4*math.pi-.98)*u)@rx(1.35*ls(u,.5,1.))
    s=t-t0-.78; al=ls(s,.35,.80); fu=max(0,s-.75); v=VEL['galoppo']*SG*.70; yw=mix(math.pi,1.95,ls(s,.45,.95)); p=miscela({**AGITA(t*.35),'bocca':.5},{**basso(t),'bocca':.2},al); p=miscela(p,{**corre(t,.75),'bocca':.05},ls(s,.75,.95)); x=XV+.25*(1-math.exp(-s*4)); return p,A(x+v*fu*math.cos(1.95)+lm[0],YV+v*fu*math.sin(1.95),mix(CG*SG-.30,CG*SG,al)),yw,rx(1.35*(1-al))
def scena(n,t,d,T):
    K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#f2f7ff'; togli=[]; corsia=[]; fio=1.; ven=.6
    for B in(W.mam,W.smi):
        for o in B.o: o.hide_render=True
    if n in('chi','squadra'):
        ambiente('sera'); W.SOLE.location=(-5.4,46.,17.); tt=t if n=='chi' else t-4.6; a=quando('squadra','mammoth')-.08 if n=='squadra' else 99; b=quando('squadra','saber')-.08 if n=='squadra' else 99
        k1=ls(t,a,a+.30)*(1-ls(t,a+1.0,a+1.6)); k2=ls(t,b,b+.25)*(1-ls(t,b+1.3,b+1.8)); ro=ls(tt,.05,.35)*(1-ls(tt,2.2,2.9)) if n=='chi' else 0
        K['m']=W.mam.posa(0,alza(R_(tt+3,testaz=.10+.05*math.sin(tt*1.3),colloz=.10,piega=.10,ore=.5+.18*math.sin(tt*2.3),bocca=.05),k1,t),(1.02,2.3,0),yaw=-2.05,sc=1.42)
        K['s']=W.smi.posa(0,miscela({**basso(tt),'bocca':.10,'testaz':-.06*math.sin(tt*1.1)},{**basso(tt),'bocca':1.25+.05*math.sin(t*30),'testa':.55,'collo':-.02,'dz':-.10},max(ro,k2)),(-1.02,-1.15,0),yaw=-1.02,sc=1.02)
        z=mix(8.3,7.6,ls(tt,-5,4)); camera((-.05,-z,1.15),(-.05,0,1.52),28,t=tt,luce=1.35,scossa=.010*max(ro,k1,k2),f=34); togli=[(-.9,-1.,1.7),(.6,1.7,2.4)]; c=(0,-.5,0)
        if n=='squadra': E=[(a+.02,(1.4,.6,.05),40,1.8),(b+.02,(-.6,-1.6,.05),40,1.6)]
    elif n=='mam':
        v=VEP; x=v*t-1.5; ambiente('neve'); K['m']=W.mam.posa(0,{**passo_e(t),'bocca':.05},(x,0,0)); th=quando(n,'covered')-.2; k=ls(t,.5,1.9); k2=ls(t,th,th+1.1); a=math.radians(mix(mix(-22,-62,k),-80,k2)); r=mix(mix(4.8,8.9,k),6.3,k2); cx=x+mix(mix(1.15,.55,k),.42,k2); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(-.1,6,EP['T']/4)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(.85,1.25,k),1.15,k2)),(cx,0,mix(mix(1.42,1.08,k),.98,k2)),mix(25,27,k),t=t,luce=1.1,scossa=.012*im,f=30); c=(x,0,0); E=[(q,(v*q-1.5+(.5 if i%2 else -.6),.28*(-1)**(i//2),.03),18,1.2) for i,q in enumerate(np.arange(-.1,6,EP['T']/4)) if -.1<t-q<1.3]; corsia=[(-.9,1.2)]
    elif n=='zanne':
        ambiente('sera'); W.SOLE.location=(-9.,46.,9.); z_=mix(.10,1.0,ls(t,.25,quando(n,'four')+.15)); K['m']=W.mam.posa(0,R_(t+1,testaz=-.12+.05*math.sin(t*1.2),collo=.06,testa=.10,tro=[-.16+.03*math.sin(t*1.6),-.12,-.05,.0,.05,.1,.2],ore=.35+.18*math.sin(t*2.4)),(0,0,0),zan=z_); a=math.radians(mix(-34,-62,u)); r=mix(5.0,5.7,u); camera((mix(1.0,1.45,ls(u,0,.7))+r*math.cos(a),r*math.sin(a),mix(1.0,1.20,u)),(mix(1.0,1.45,ls(u,0,.7)),0,1.14),26,t=t,luce=1.25,f=34); c=(1.4,0,.4); togli=[(.2,0,1.3),(1.8,-.4,1.4)]; q=K['m']; E=[(.35+.16*j,tuple(q['zbased']*(1-j/8)+q['zannad']*(j/8)+A(0,0,-.55*math.sin(math.pi*j/8))),8,.8) for j in range(9)]
    elif n=='smi':
        ambiente('bosco'); ta=quando(n,'arms')-.10; tc=ta+.62; v=VEL['passo']*1.0; k=ls(t,ta-.55,ta-.10); x=v*min(t,ta-.32)-1.7; p=miscela({**cammina_s(t),'testaz':.10*math.sin(t*1.3)},{**fermo_s(t),'testaz':.10*math.sin(t*1.3)},k); su=ls(t,ta-.05,tc-.18)*(1-ls(t,tc-.12,tc)); p=miscela(p,{**p,'ad':dict(fk=(1.35,.75,-.5),apri=.05),'dz':-.02,'testa':.12,'pitch':.05},su); gi=ls(t,tc-.05,tc+.05); p=miscela(p,{**fermo_s(t),'collo':-.12,'testa':.24,'dz':-.10,'bocca':.55*(1-ls(t,tc+.9,tc+1.5)),'ad':dict(x=.16,z=0,a=0),'testaz':-.10},gi)
        K['s']=W.smi.posa(0,p,(x,0,0),sc=1.35); k=ls(t,.4,1.7); k2=ls(t,ta-.4,ta+.3); a=math.radians(mix(mix(-18,-56,k),-40,k2)); r=mix(mix(3.6,6.2,k),4.7,k2); cx=x+mix(mix(1.35,.35,k),.75,k2); camera((cx+r*math.cos(a),r*math.sin(a),mix(mix(1.15,1.05,k),.75,k2)),(cx,0,mix(mix(1.40,.98,k),.92,k2)),27,t=t,luce=1.15,scossa=.045*urto(t,tc),f=28); c=(x,0,0); q=K['s']['manod']; E=[(tc,tuple(q*A(1,1,0)+A(0,0,.05)),70,2.2)]+[(j*.29,(v*j*.29-1.7+(.6 if j%2 else -.7),.2*(-1)**(j//2),.03),8,.8) for j in range(9)]; corsia=[(-1.0,1.1)]
        e=t-tc
        if 0<e<.5: an[0].append(anello(q*A(1,1,0)+A(0,0,.10),(.02,.01,1.),.12+e*2.0,.045*(1-e/.5)+.004,40))
    elif n=='fauci':
        ambiente('bosco'); tm=quando(n,'mouth')-.05; tw=quando(n,'twice'); op=ls(t,tm,tw); bo=.02+.10*max(0,math.sin(t*1.6))*(t<tm)+(1.62+.03*math.sin(t*26))*op; K['s']=W.smi.posa(0,{**fermo_s(t),'collo':.04-.02*op,'testa':-.02+.42*op,'testaz':.08*math.sin(t*1.1),'bocca':bo,'dz':-.02},(0,0,0),sc=1.35); k=ls(t,.1,1.9); a=math.radians(mix(mix(-14,-40,k),-42,op)); r=mix(mix(3.2,2.5,k),3.3,op); camera((1.55+r*math.cos(a),r*math.sin(a),mix(mix(1.55,1.42,k),1.32,op)),(1.55,0,mix(mix(1.52,1.45,k),1.50,op)),25,t=t,luce=1.2,f=24,scossa=.012*op*(1-ls(t,tw+.5,tw+1.2))); c=(1.4,0,.6); togli=[(.2,0,1.3),(1.6,-.5,1.3)]
    elif n=='scontro':
        ambiente('sera'); W.SOLE.location=(-7.,46.,10.); ta=quando(n,'attacks')-.15; tl=quando(n,'jumps')-.02; tb=quando(n,'back')+.02; pm,G=schiena_(t,tb)
        K['m']=W.mam.posa(0,pm); ps,cs,ys,gs=salto1(t,ta,tl,tb,pm); K['s']=gatto(0,ps,cs,ys,gs)
        q=traccia(t,[(0,-2.75,7.8,-130,1.00),(ta,-2.65,7.5,-127,.98),(tl-.08,-1.80,8.2,-104,1.16),(tb,-.10,7.4,-80,1.34),(d,.30,6.7,-66,1.40)]); a=math.radians(q[2]); q0=(cs[0]+.55) if t<tl else 0; cx=q[0]; camera((cx+q[1]*math.cos(a),q[1]*math.sin(a),mix(.95,1.15,u)),(cx,0,q[3]),30,t=t,luce=1.35,scossa=.055*urto(t,tb)+.010*ls(t,tb,tb+.2),f=34); c=(cx,0,0)
        fl=.65*max(0,1-(t-tb)/.09)*(t>tb); E=[(q_,(cs[0]-.4,.1*(-1)**j,.04),22,1.5) for j,q_ in enumerate(np.arange(ta+.05,tl,.12)) if 0<t-q_<.14]+[(tl,(-2.65,0,.05),50,2.0),(tb,(-.15,-.35,1.72),70,1.9)]+[(tb+.35*j,(-.3+.4*(j%3),-.4,1.5),16,1.2) for j in range(1,6)]; corsia=[(-1.0,1.4)]
        for j in range(2):
            e=t-tb-j*.09
            if 0<e<.45: an[j].append(anello(A(-.10,-.50,1.80),(.1,-1,.1),.12+e*2.2,.056*(1-e/.45)+.004,44))
    elif n=='lotta':
        ambiente('sera'); W.SOLE.location=(-7.,46.,10.); to,tr,tk=quando(n,'throws')+.05,quando(n,'leaps')-.05,quando(n,'smash')+.03
        pm=mam_lotta(t,to,tk); K['m']=W.mam.posa(0,pm); ps,cs,ys,gs=gatto_lotta(t,to,tr,tk,pm); K['s']=gatto(0,ps,cs,ys,gs)
        q=traccia(t,[(0,.30,6.7,-66,1.40),(to,.55,7.8,-70,1.50),(to+.70,1.95,9.0,-76,1.30),(tr,2.20,8.7,-75,1.15),(tk,2.05,7.6,-71,1.22),(tk+.70,3.05,8.8,-75,1.20),(d,3.05,8.5,-73,1.10)]); a=math.radians(q[2]); camera((q[0]+q[1]*math.cos(a),q[1]*math.sin(a),mix(1.15,1.0,u)),(q[0],0,q[3]),30,t=t,luce=1.35,scossa=.06*urto(t,to+.10)+.075*urto(t,tk)+.035*urto(t,ATT[0])+.045*urto(t,ATT[1])+.012*(t<to),f=36); c=(q[0],0,0); fl=.45*max(0,1-(t-to-.08)/.09)*(t>to+.08)+.85*max(0,1-(t-tk)/.10)*(t>tk)
        E=[(to+.10,(-.7,-.3,.05),60,2.2),(to+.10,(.2,-.4,1.8),40,1.8),(ATT[0],(XA,0,.05),80,2.1),(tk,tuple(PK_),90,2.4),(ATT[1],(XB,0,.05),110,2.5)]+[(tr+.12*j,(XA-.25*j,.1*(-1)**j,.04),18,1.4) for j in range(4)]+[(ATT[1]+.07*j,(XB+.16*j,-.1,.05),26,1.7) for j in range(1,6)]; corsia=[(-1.0,1.4)]
        for j in range(2):
            for t0,p0 in((tk,PK_),(to+.10,A(.1,-.4,1.9))):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(A(*p0)+A(0,-.35,0),(.1,-1,.1),.12+e*2.5,.060*(1-e/.45)+.004,44))
    elif n in('attacco','vince'):
        ambiente('sera'); vinc=n=='vince'; W.SOLE.location=(-7.,46.,10.) if not vinc else (-3.5,46.,14.)
        if not vinc:
            tg=quando(n,'grabs')+.12; pm,lm=mam_carica(t,tg); K['m']=W.mam.posa(0,pm,lm); ps,cs,ys,gs=gatto_carica(t,tg,pm,lm); K['s']=gatto(0,ps,cs,ys,gs)
            k=ls(t,tg-.9,tg); a=math.radians(mix(-73,-58,k)-6*ls(t,tg,d)); r=mix(8.5,6.6,k)-.5*ls(t,tg,d); cx=mix(3.05,mam_x(tg+.3,tg)+1.15,ls(t,.45,tg)); im=max([math.exp(-(t-q)*9)*(q<=t<tg) for q in np.arange(.85,tg,.21)]+[0]); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.0,1.15,k)),(cx,0,mix(1.12,1.40,k)),30,t=t,luce=1.4,scossa=.022*im+.070*urto(t,tg)+.012*ls(t,tg,tg+.2),f=36); fl=.75*max(0,1-(t-tg)/.10)*(t>tg); E=[(q,(mam_x(q,tg)+(.5 if i%2 else -.7),.28*(-1)**(i//2),.04),24,1.7) for i,q in enumerate(np.arange(.75,tg+.2,.13)) if 0<t-q<1.2]+[(tg,(lm[0]+1.5,-.3,1.6),80,2.2)]+[(tg+.3*j,(lm[0]+1.3,-.4,1.3),16,1.3) for j in range(1,5)]; pu=A(lm[0]+1.45,-.45,1.7); t0=tg
        else:
            t0=quando(n,'mammoth')-.04; pm,lm=mam_vince(t,t0); K['m']=W.mam.posa(0,pm,lm); ps,cs,ys,gs=gatto_vince(t,t0,pm,lm); K['s']=gatto(0,ps,cs,ys,gs); k=ls(t,t0-.02,t0+.9); a=math.radians(mix(-64,-50,k)); r=mix(6.1,8.4,k); cx=lm[0]+mix(1.05,1.20,k); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.15,.80,k)),(cx,0,mix(1.40,1.38,k)),30,t=t,luce=1.45,scossa=.012*(t<t0)+.080*urto(t,t0)+.05*urto(t,t0+1.02),f=36); fl=.85*max(0,1-(t-t0)/.10)*(t>t0); pu=A(lm[0]+1.5,-.45,1.8); E=[(t0,tuple(pu),90,2.5),(t0+.78,(lm[0]+XV,YV,.05),110,2.5),(t0+1.02,(lm[0]+.5,-.2,.05),60,2.2)]+[(t0+1.6+.13*j,(lm[0]+XV+.25-.20*j,YV+.50*j,.05),16,1.3) for j in range(14)]
        c=(cx,0,0); corsia=[(-1.1,1.5)]
        for j in range(2):
            e=t-t0-j*.10
            if 0<e<.5: an[j].append(anello(pu,(.1,-1,.12),.14+e*2.6,.062*(1-e/.5)+.004,44))
    elif n=='vero':
        tp=quando(n,'when')-.10
        if t<tp:
            ambiente('neve'); L=((-.55,.3,1.0,.0),(1.35,-.75,.50,.6),(-2.6,1.9,.92,1.3),(2.7,3.0,.86,2.)); v=VEP*.9; [K.__setitem__('m' if i==0 else f'g{i}',W.mam.posa(i,{**passo_e(t/(q[2]**.5)+q[3]),'testaz':.08*math.sin(t+i)},(q[0]+v*t-.6,q[1],0),yaw=-.10,sc=q[2],zan=.55 if i==1 else 1.)) for i,q in enumerate(L)]; k=t/tp; cx=v*t-.35; a=math.radians(mix(-70,-60,k)); r=mix(9.4,8.4,k); camera((cx+r*math.cos(a),r*math.sin(a),1.25),(cx,0,1.12),30,t=t,luce=1.15,f=40); c=(cx,-1,0); corsia=[(-2.,3.6)]
        else:
            s=t-tp; ambiente('deserto'); fio=0; tinta='#e8c07a'; ub=quando(n,'built')+.25-tp; piramidi(ls(s,-.25,ub)**.85 if s<ub else 1.); k=ls(s,0,d-tp); camera((mix(-2.2,-.4,k),-6.5,mix(1.0,2.2,k)),(.55,12,mix(4.6,4.9,k)),mix(31,33,k),t=t,luce=1.1,f=60,fuoco=28,scossa=.020*urto(s,ub-.05)); c=(0,-3,0); E=[(tp+.25*j,(-1.6+.55*(j%7),4.,.2),20,2.) for j in range(12)]
    if fio: erba(T,togli,corsia); nevica(T,(c[0],0,0),fio,ven)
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
