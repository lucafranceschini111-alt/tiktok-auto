from mondo import *
import mondo as W
PAR=json.load(open(QUI+'/parole.json'))
def quando(n,parola,j=0): return [w['a'] for w in PAR if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
def miscela(a,b,k):
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if q=='C': o[q]=np.asarray(x)*(1-k)+np.asarray(y)*k if x is not None and y is not None else (x if x is not None else y); continue
        if q=='dir': x=np.asarray(x if x is not None else y,float); y=np.asarray(y if y is not None else x,float); o[q]=x*(1-k)+y*k; continue
        if q in('codaw','codaf','t'): o[q]=x if x is not None else y; continue
        if q in('tro','troz'):
            x=x or [0]*NT; y=y or [0]*NT; o[q]=[i*(1-k)+j*k for i,j in zip(x,y)]; continue
        if isinstance(x,dict) or isinstance(y,dict):
            if 'fk' in (x or {}) or 'fk' in (y or {}): o[q]=x or y
            else: x=x or dict(x=0,z=0,a=0); y=y or dict(x=0,z=0,a=0); o[q]={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in {**x,**y}}
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def punto(D,p,nome,yaw=0,sc=1.):
    R,Tr=D.scheletro(p); os_,q=D.CH[nome]; i=D.IX[os_]; return (rz(yaw)*sc)@(R[i]@A(*q)+Tr[i])
SALTO_=dict(collo=.10,testa=-.05,sch1=.10,sch2=.12,coda=.35,codam=.12,codaw=8.,pelo=.8,**{'as':dict(x=.22,z=.16,a=-.6),'ad':dict(x=.16,z=.20,a=-.6),'ps':dict(x=-.24,z=.10,a=-.9),'pd':dict(x=-.18,z=.13,a=-.9)})
def zompo(t,t0,t1): u=(t-t0)/(t1-t0); return 4*u*(1-u) if 0<u<1 else 0.
def traccia(t,L):
    """L: (istante, x, y, giro) ; tra due righe si sposta dolcemente"""
    if t<=L[0][0]: return np.array(L[0][1:],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=ls(t,a[0],b[0]); return np.array(a[1:],float)*(1-k)+np.array(b[1:],float)*k
    return np.array(L[-1][1:],float)
def velo(t,L): e=.02; return float(np.hypot(*(traccia(t+e,L)-traccia(t-e,L))[:2])/(2*e))
def alza_muso(yaw,a): return rz(yaw)@ry(a)@rz(-yaw)   # + naso in su
def colpo_(t,t0,su=.16,sta=.14,giu=.55): return ls(t,t0-su,t0)*(1-ls(t,t0+sta,t0+sta+giu))
def cobra(t,h=2.35,on=.10,verso=(1,0,0),colpi=(),cappa=1.,av=0.,lato=0.,bocca=.0):
    """in piedi che dondola; colpi: (istante, punto nel suo riferimento, forza della bocca)"""
    ca=sum(math.exp(-((t-c[0]+.34)/.16)**2) for c in colpi); C=rizzata(t,h,on,av-.30*ca,lato); d=A(*verso)+A(0,.10*math.sin(t*1.7),-.05); p=dict(t=t,C=C,cappa=cappa,dir=d,bocca=bocca,lingua=(.5+.5*math.sin(t*3.1))*(math.sin(t*3.1)>-.2)*(bocca<.1),gonfia=1,testaz=.05*math.sin(t*2.3))
    for t0,m,b in colpi:
        k=colpo_(t,t0); L=lancio(m,.42); e=L[-1]-L[-3]; p=miscela(p,{**p,'C':L,'dir':e/np.linalg.norm(e),'cappa':.45,'testaz':0},k); p['bocca']=max(p['bocca'],b*ls(t,t0-.22,t0-.06)*(1-ls(t,t0+.16,t0+.42))); p['lingua']=p['lingua']*(1-ls(t,t0-.4,t0-.25)*(1-ls(t,t0+.7,t0+.9)))
    return p
def appoggia(D,p,nome,m,yaw,giro=None,sc=1.):
    """dove mettere la mangusta perche' il punto 'nome' tocchi m"""
    q=punto(D,p,nome,yaw,sc); return A(*m)-((giro@q) if giro is not None else q)
def scena(n,t,d,T):
    cob,man,naj=W.cob_,W.man_,W.naj_; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; er=dict(togli=[],corsia=()); D=man.D; V8='#b6ff3a'
    for o in cob.o+man.o+naj.o: o.hide_render=True
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('sera',sole=(-3.4,46.,12.))
        K['c']=cob.posa(0,cobra(tt+9,h=2.75,on=.07,verso=(1,-.05,-.10),bocca=.55*ls(tt,-.2,.25)*(1-ls(tt,1.5,2.1)) if n=='chi' else .55*ls(t,1.9,2.3)),(.88,1.35,0),yaw=-1.98,sc=1.12)
        K['m']=man.posa(0,{**fermo_m(tt),'pelo':.55+.15*math.sin(tt*2),'bocca':.10+.10*math.sin(tt*2.6),'testaz':-.12+.10*math.sin(tt*1.3),'colloz':-.10,'testa':-.04,'coda':.22},(-.50,-.62,0),yaw=-.95,sc=1.30); z=mix(7.2,6.5,ls(tt,-3,3)); camera((.05,-z,1.05),(.05,0,1.42),27,t=tt,luce=1.35); er=dict(togli=[(-.7,-.6,1.15),(.8,1.3,1.25)],corsia=())
    elif n=='cob':
        v=1.55; x=v*t+.2; ambiente('savana'); gira(math.radians(36)); su=.22+.08*math.sin(t*2.); K['c']=cob.posa(0,dict(t=t,su=0,C=striscia(x,A_=.80,k=1.25,su=su,dx=.36,n=30),cappa=.0,lingua=(.5+.5*math.sin(t*4))*(math.sin(t*4)>-.3)),(0,0,0)); k=ls(t,.9,2.7); a=math.radians(mix(-62,-35,k)); r=mix(3.9,8.0,k); cx=x+mix(-.20,-2.05,k); camera((cx+r*math.cos(a),r*math.sin(a),mix(.60,2.9,k)),(cx,0,mix(.42,.50,k)),mix(25,30,k),t=t,luce=1.05); c=(x-1,0,0); er=dict(corsia=[(0.,1.25)]); E=[(q*.3,(v*q*.3-2.2,.80*math.sin(1.25*(v*q*.3-2)),.04),5,.7) for q in range(int(t/.3)+1) if t-q*.3<1.2]
    elif n=='occhi':
        ambiente('savana'); tl=quando(n,'lift')-.10; tk=quando(n,'look')-.10; su=ls(t,tl,tl+1.25); g=ls(t,tk-.35,tk+.35); b=np.array(spira(-math.pi/2+.08)+[(-.12,.0,.24),(.06,.02,.29),(.23,.02,.32),(.40,0,.33),(.56,0,.34),(.72,0,.36),(.90,0,.42)]); p=cobra(t,h=2.55,on=.05,verso=(1,0,0),cappa=ls(t,tl+.5,tl+1.5)); p=miscela({**p,'C':b,'dir':A(1,.0,.05)},p,su)
        yw=mix(-.35,-math.pi/2+.10,g); p['dir']=np.asarray(p['dir'])+A(0,0,.10)*su; K['c']=cob.posa(0,p,(0,0,0),yaw=yw); f=ls(t,tk-.1,d); z_=mix(.75,1.30,su); camera((mix(1.5,.12,g),-mix(mix(5.8,7.2,su),4.0,f*g),mix(z_,2.42,g)),(mix(.25,.0,su),0,mix(mix(.75,1.36,su),2.18,g)),mix(27,28,su),t=t,luce=1.1,f=24); er=dict(togli=[(0,0,1.45),(0,-1.6,.9)])
    elif n=='ven':
        ambiente('savana'); tb=.15; te=quando(n,'elephant')-.1; ap=ls(t,tb,tb+.40); p=cobra(t,h=2.4,on=.02,verso=(1,0,.10),bocca=.95*ap+.05*math.sin(t*5)*ap); K['c']=cob.posa(0,p,(0,0,0),yaw=-.15); q=K['c']['naso']; k=ls(t,0,d); a=math.radians(mix(-66,-34,k)); r=mix(2.35,2.0,k); q0=A(.44,0,2.33); camera((q0[0]+r*math.cos(a),r*math.sin(a),2.42),tuple(q0+A(.02,0,.02)),26,t=t,luce=1.15,f=30,mano=.5); c=tuple(q0-A(0,0,1.2)); er=dict(togli=[(0,0,1.4)])
        W.rec_['gocce']=[(K['c']['dente']+A(0,.052*2*s_ if s_ else 0,0),t0) for s_ in(0,1) for t0 in np.arange(.62+.3*s_,5,.62)]
    elif n=='man':
        tc=quando(n,'insanely')-.12; ambiente('savana'); g=ls(t,tc-.06,tc+.25); x0=-7.0; x=x0+VMP*min(t,tc)+(VMC*.95*(t-tc-.10*(1-math.exp(-(t-tc)/.10))) if t>tc else 0); p=miscela({**passo_m(t),'testaz':.12*math.sin(t*2)},corsa_m(t),g); K['m']=man.posa(0,p,(x,0,0),sc=1.12); k=ls(t,.2,1.3); a=math.radians(mix(mix(-30,-58,k),-64,g)); r=mix(mix(2.5,4.5,k),5.2,g); cx=x+mix(mix(.72,.14,k),.12,g); camera((cx+r*math.cos(a),r*math.sin(a),mix(.62,.70,k)-.12*g),(cx,0,mix(.50,.46,k)),mix(26,29,g),t=t,luce=1.05,scossa=.006*g); c=(x,0,0); er=dict(corsia=[(-.35,.85)],dx=x); E=[(q,(x0+VMP*tc+VMC*.95*(q-tc-.09)-.45,.12*(-1)**i,.03),22,1.5) for i,q in enumerate(np.arange(tc+.05,6,.135)) if -.1<t-q<1.2]
    elif n=='scudo':
        ambiente('savana'); tv=quando(n,'cobra')-.1; tl=quando(n,'lock')-.05; ti=quando(n,'immune')-.15; th=quando(n,'hard')-.1; su=ls(t,.15,.75); p=miscela(fermo_m(t),{**dritta(t),'testaz':.20*math.sin(t*1.5)-.15},su); p['pelo']=mix(.12,.75,ls(t,th,th+.3)); p['bocca']=.35*ls(t,th,th+.2)*(1-ls(t,th+.8,th+1.2)); K['m']=man.posa(0,p,(0,0,0),yaw=mix(-.35,-.95,ls(t,0,5)),sc=1.22); r=mix(4.6,3.9,u); camera((mix(.9,.35,u),-r,.95),(.0,0,mix(.62,.88,su)),28,t=t,luce=1.1,f=26); er=dict(togli=[(0,0,1.05),(.2,-.9,.8)])
        ce=A(-.02,-.05,.86); L=[]
        for j in range(26):
            t0=tv+j*.17; e=t-t0; a_=(j*2.399); dv=U(math.cos(a_)*1.0,-.55-.3*abs(math.sin(a_*1.7)),math.sin(a_)*.8+.15); R0=.72
            if 0<e<.55: L.append((ce+dv*(R0+1.9*(1-e/.55)),.040))
            elif .55<=e<1.25: s=(e-.55)/.7; w_=U(*(dv+A(math.sin(j*5.)*.8,0,.7))); L.append((ce+dv*R0+w_*1.5*s+A(0,0,-.9*s*s),.040*(1-s)))
            if .55<=e<.95 and len(an[0])<5: an[0].append(anello(ce+dv*R0,dv,.06+(e-.55)*.75,.030*(1-(e-.55)/.4)+.003,26))
        W.rec_['veleno']=L
    elif n=='scontro':
        ambiente('sera',sole=(-6.5,46.,8.5)); ts=quando(n,'strikes')+.12; X=-.95; L=[(0,2.45,.30,2.9),(.45,2.15,-.28,3.30),(.9,2.30,.25,2.95),(ts-.10,1.95,.0,math.pi),(ts+.36,3.05,.10,math.pi),(ts+.75,2.95,.15,3.0),(ts+1.2,2.45,-.30,3.35),(d,2.10,.0,3.05)]; x,y,yw=traccia(t,L); z=.62*zompo(t,ts-.10,ts+.36)+.16*(zompo(t,.02,.42)+zompo(t,.48,.86)); s_=velo(t,L); p=miscela({**fermo_m(t),'pelo':.65,'bocca':.18+.1*math.sin(t*7),'coda':.35},corsa_m(t*.9),min(1,s_/2.4)*(z<.05)); p['pelo']=.75; p=miscela(p,{**SALTO_,'t':t,'bocca':.4},ls(z,.02,.20)); K['m']=man.posa(0,p,(x,y,z),yaw=yw,giro=alza_muso(yw,.55*zompo(t,ts-.1,ts+.36)))
        mira=(.98-X,.0,.22); K['c']=cob.posa(0,cobra(t,h=2.35-.10*ls(t,ts-.6,ts-.2),on=.11,verso=(1,0,-.28),colpi=[(ts,mira,1.)],bocca=.30*ls(t,.1,.3)*(1-ls(t,.7,.9))),(X,0,0)); im=math.exp(-max(0,t-ts)*7)*(t>=ts); k=ls(t,0,ts); a=math.radians(mix(-50,-41,k)-10*ls(t,ts+.3,d)); r=mix(8.0,7.3,k)+.3*ls(t,ts-.05,ts+.35); cx=mix(.66,.64,k)+.30*ls(t,ts-.05,ts+.3)-.22*ls(t,ts+.6,d); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.25,.95,k)),(cx,0,mix(1.06,.98,k)),29,t=t,luce=1.3,scossa=.045*im,f=38); fl=.45*max(0,1-(t-ts)/.08)*(t>=ts); c=(cx,0,0); er=dict(corsia=[(.55,2.2)]); E=[(ts,(.98,-.05,.05),75,1.9),(ts+.38,(2.9,.05,.04),30,1.3),(.42,(2.1,-.3,.03),12,.9),(.86,(2.3,.2,.03),12,.9),(ts-.10,(2.0,0,.03),24,1.5)]
    elif n=='lotta':
        ambiente('sera',sole=(-6.5,46.,8.5)); X=-.95; t1=quando(n,'again')+.10; t2=quando(n,'hit')+.12; tb=quando(n,'bites')+.05; tj=quando(n,'jumps')-.05
        L=[(0,2.10,.0,3.05),(t1-.12,1.95,.05,math.pi),(t1+.34,1.95,.85,3.85),(t1+.62,1.80,.80,4.0),(t2-.12,1.42,.45,4.15),(t2+.06,1.44,.46,4.2),(t2+.44,2.0,.95,3.75),(tb-.42,1.9,.55,3.45),(tb,1.0,.0,3.32),(tj+.12,1.0,.0,3.32),(tj+.62,2.75,-.05,math.pi),(d,2.45,.0,3.05)]; x,y,yw=traccia(t,L); hu=math.exp(-max(0,t-t2)*6)*(t>=t2)
        kb=ls(t,tb-.34,tb)*(1-ls(t,tj,tj+.22)); z=.55*zompo(t,t1-.12,t1+.34)+.42*zompo(t,t2+.06,t2+.44); zj=.85*zompo(t,tj,tj+.62); s_=velo(t,L); p=miscela({**fermo_m(t),'pelo':.8,'bocca':.2+.1*math.sin(t*7),'coda':.35},corsa_m(t*.9),min(1,s_/2.4)*(z+zj<.05)*(1-kb)); p['pelo']=.85; p=miscela(p,{**SALTO_,'t':t,'bocca':.4,'piega':-.55*zompo(t,t2+.06,t2+.44)},ls(z+zj,.02,.20))
        # morso al collo: ci si aggrappa mentre il cobra scuote
        sc_=ls(t,tb-.05,tb+.05)*(1-ls(t,tj-.02,tj+.10)); sw=math.sin((t-tb)*17)*sc_; m2=(1.10-X,.34,.42); pc=cobra(t,h=2.25-.55*ls(t,tb-.1,tb+.2)*(1-ls(t,tj+.1,tj+.7)),on=.11*(1-sc_),verso=(1,-.15,-.28),colpi=[(t1,(1.05-X,.0,.24),1.),(t2,m2,1.)],bocca=.55*sc_,lato=.32*sw,av=.45*sc_)
        K['c']=cob.posa(0,pc,(X,0,0)); mt=K['c']['cappuccio']+A(.12,-.03,-.10); ag={**SALTO_,'t':t,'bocca':.42-.30*ls(t,tb-.03,tb+.05),'pelo':.9,'collo':.12,'testa':.10+.10*sw,'testaz':.16*sw,'as':dict(x=.30,z=.30,a=-.4),'ad':dict(x=.28,z=.36,a=-.4),'ps':dict(x=-.20+.06*sw,z=.02,a=-.7),'pd':dict(x=-.12-.06*sw,z=.05,a=-.7)}; p=miscela(p,ag,kb); ti_=.78*kb+.50*hu*0+.45*zompo(t,tj,tj+.62)-.0; G=alza_muso(yw,ti_)@(rz(yw)@rx(-.75*zompo(t,t2+.06,t2+.44))@rz(-yw)); lo=A(x,y,z+zj)*(1-kb)+appoggia(D,p,'naso',mt,yw,G)*kb; lo[2]=max(lo[2],z+zj)
        K['m']=man.posa(0,p,lo,yaw=yw,giro=G); i1=math.exp(-max(0,t-t1)*7)*(t>=t1); ib=math.exp(-max(0,t-tb)*6)*(t>=tb); k=ls(t,tb-.6,tb); k2=ls(t,tj,tj+.5); a=math.radians(mix(-51,-43,ls(t,0,t1))-14*ls(t,t1+.2,t2)+8*k); r=mix(7.3,6.8,ls(t,t1,t2))-.4*k+1.2*k2; cx=mix(mix(.66,.62,ls(t,t1,t2)),.14,k)+.62*k2; camera((cx+r*math.cos(a),r*math.sin(a),mix(.95,1.15,k)),(cx,0,mix(.98,1.05,k)),29,t=t,luce=1.3,scossa=.040*i1+.055*hu+.045*ib+.006*sc_,f=38); fl=.75*max(0,1-(t-t2)/.10)*(t>=t2)+.6*max(0,1-(t-tb)/.09)*(t>=tb)+.3*max(0,1-(t-t1)/.08)*(t>=t1); c=(cx,0,0); er=dict(corsia=[(.50,2.3)])
        hp=A(1.12,.28,.50); E=[(t1,(1.05,0,.05),60,1.8),(t1+.36,(1.95,.85,.04),20,1.2),(t2,tuple(hp),95,1.7,'#c9b083',.62),(t2+.03,tuple(hp+A(.2,0,.1)),55,1.2,'#7a6240',.55),(t2+.44,(2.0,.95,.04),34,1.5),(tb-.34,(1.9,.55,.04),24,1.4),(tb,(-.70,-.2,1.35),26,1.2,'#f2dc9a',.6),(tj+.64,(2.75,-.05,.04),36,1.5)]
        for j in range(2):
            for t0,p0 in((t2,hp),(tb,A(-.62,-.35,1.30))):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.15,0),(.05,-1,.1),.08+e*1.9,.050*(1-e/.45)+.004,40))
    elif n=='attacco':
        ambiente('sera',sole=(-6.5,46.,8.5)); X=-.95; ts=quando(n,'strike')+.10; tg=quando(n,'grabs')+.02; st=ls(t,.1,1.3); L=[(0,2.45,.0,3.05),(.5,2.0,.75,3.70),(1.0,2.2,-.25,3.0),(ts-.35,2.0,.05,3.15),(ts-.12,1.90,.0,3.2),(ts+.30,1.65,1.0,3.95),(tg-.30,1.45,.95,4.05),(tg,1.3,.6,3.9),(d,1.3,.6,3.9)]; x,y,yw=traccia(t,L); kb=ls(t,tg-.26,tg); z=.50*zompo(t,ts-.12,ts+.30)+.45*zompo(t,tg-.30,tg+.02); s_=velo(t,L)
        r1=max(0,t-tg); lo_=math.exp(-r1*.50); sw=math.sin(r1*13.5)*lo_*(r1>0); sw2=math.sin(r1*13.5-1.3)*lo_*(r1>0); H=A(1.02+.10*sw2,-.10+.24*sw,.24+.13*abs(sw2)); pc=cobra(t,h=2.25-.45*st,on=.13,verso=(1,0,-.30),av=.18*st,cappa=1-.45*st,colpi=[(ts,(1.02-X,-.05,.24),.8)],bocca=.22*st*(1-ls(t,ts-.5,ts-.3))*(1+.4*math.sin(t*5)))
        kk=ls(t,tg-.16,tg+.02); gi=lancio((H[0]-X,H[1],H[2]),.30+.38*abs(math.sin(r1*5.5))*lo_); m_=np.arange(20); gi=gi+np.stack([.05*np.sin(r1*9-m_*.7),.17*np.sin(r1*10.5-m_*.8)*np.clip((19-m_)/4,0,1),.10*np.clip(np.sin(r1*8-m_*.9),0,1)*(m_<13)],1)*lo_*(r1>0); pc=miscela(pc,{**pc,'C':gi,'dir':A(1,.25*sw,-.10),'bocca':.55+.20*math.sin(r1*15)*lo_,'cappa':.30,'lingua':0},kk); K['c']=cob.posa(0,pc,(X,0,0))
        p=miscela({**fermo_m(t),'pelo':.7,'bocca':.2+.1*math.sin(t*7),'coda':.35},corsa_m(t*.9),min(1,s_/2.4)*(z<.05)*(1-kb)); p['pelo']=.8; p=miscela(p,{**SALTO_,'t':t,'bocca':.45},ls(z,.02,.20)); yb=3.88+.10*sw; pi={**fermo_m(t),'t':t,'pelo':1.,'bocca':.40-.24*ls(t,tg-.03,tg+.05),'collo':-.34+.05*sw2,'testa':-.42+.06*sw,'testaz':.20*sw,'pitch':-.10,'dz':-.05+.03*sw2,'coda':.5,'codam':.2,'codaw':11.,'as':dict(x=.10,z=0,a=0),'ad':dict(x=.02,z=0,a=0),'ps':dict(x=-.10+.05*sw,z=0,a=-.2),'pd':dict(x=.06-.05*sw,z=0,a=-.1)}; p=miscela(p,pi,kb); yw=mix(yw,yb,kb); mt=K['c']['cima']+A(.02,0,-.045); q=appoggia(D,p,'naso',mt,yw); lo=A(x,y,z)*(1-kb)+q*kb; lo[2]=max(0,mix(z,lo[2],kb)); K['m']=man.posa(0,p,lo,yaw=yw)
        i1=math.exp(-max(0,t-ts)*7)*(t>=ts); ig=math.exp(-r1*5)*(r1>0); k=ls(t,tg-.4,tg+.2); a=math.radians(mix(-52,-45,ls(t,0,ts))-26*ls(t,tg-.3,tg+1.6)); r=mix(mix(7.4,7.0,ls(t,0,ts)),4.6,k)+.4*ls(r1,.5,2.); cx=mix(.69,1.04,k); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.05,.95,k)),(cx,mix(0,.15,k),mix(.98,.56,k)),29,t=t,luce=1.3,scossa=.040*i1+.060*ig+.010*lo_*(r1>0),f=34); fl=.35*max(0,1-(t-ts)/.08)*(t>=ts)+.8*max(0,1-r1/.10)*(r1>0); c=(cx,0,0); er=dict(corsia=[(.50,2.3)]); E=[(ts,(1.02,-.05,.05),55,1.7),(ts+.32,(1.65,1.,.04),22,1.3),(tg-.30,(1.45,.95,.04),24,1.4),(tg+.02,(1.0,-.1,.10),80,2.0)]+[(tg+.24*j,(.9-.35*(j%4),-.2+.3*(-1)**j,.05),26,1.3) for j in range(1,10)]
        for j in range(2):
            e=r1-j*.09
            if 0<e<.5: an[j].append(anello(A(1.05,-.30,.35),(.05,-1,.25),.10+e*2.1,.055*(1-e/.5)+.004,44))
    elif n=='vince':
        ambiente('sera',sole=(4.2,46.,10.5)); tr=quando(n,'mongoose')-.02; g=ls(t,tr-.06,tr+.24); p=miscela({**fermo_m(t),'pelo':.45,'testaz':.15*math.sin(t*1.4),'coda':.4},{**dritta(t),'pelo':.65,'bocca':.30*ls(t,tr+.1,tr+.3)*(1-ls(t,tr+1.,tr+1.3)),'testa':-.66,'testaz':.10*math.sin(t*2.)},g); K['m']=man.posa(0,p,(-.12,.25,0),yaw=-math.pi/2+.42,sc=1.42); xx=.4+1.35*t; C_=striscia(0,A_=.42,k=1.5,su=.10); K['c']=cob.posa(0,dict(t=t,su=0,C=striscia(xx,A_=.42,k=1.5,su=.1),cappa=0.),(.2,4.6,0),yaw=.10); camera((mix(.60,.35,u),-4.8,mix(.62,.55,u)),(.02,0,mix(.72,1.10,g)),28,t=t,luce=1.35,scossa=.012*g*(1-ls(t,tr+.3,tr+.7))); er=dict(togli=[(-.1,.0,1.2)],corsia=[(4.7,.9)]); E=[(tr+.05,(q*.4,.1,.05),40,1.7) for q in(-1,1)]
        for j in range(2):
            e=t-tr-.12-j*.35
            if 0<e<1.3: av=U(.05,-.4,1.); an[j].append(anello(A(-.10,.15,.10+e*1.6),(.02,0,1.),  .72+e*.35,.034*(1-e/1.3)+.004,95))
    elif n=='vero':
        tn=quando(n,'scientific')-.12; tm=quando(n,'eater')-.45; te=quando(n,'because')-.10; tk=quando(n,'even',1)-.05; ambiente('savana')
        if t<tn: k=t/tn; K['c']=cob.posa(0,cobra(t+3,h=2.55,on=.07,verso=(1,.0,0)),(-.05,0,0),yaw=-1.15); camera((mix(.9,.3,k),-mix(6.6,5.6,k),1.25),(.0,0,1.42),28,t=t,luce=1.1); er=dict(togli=[(0,0,1.5)])
        elif t<te: s=t-tn; k=s/(te-tn); p=cobra(t+3,h=2.4,on=.03,verso=(1,0,.0),bocca=.75*ls(t,tm,tm+.25)); K['c']=cob.posa(0,p,(0,0,0),yaw=-.35); a=math.radians(mix(-80,-48,k)); r=mix(3.0,2.4,k); camera((.38+r*math.cos(a),-.1+r*math.sin(a),2.40),(.36,-.1,2.24),27,t=t,luce=1.15,f=26,mano=.6); c=(.3,0,1.2); er=dict(togli=[(0,0,1.4)])
        else:
            s=t-te; k=ls(s,0,d-te); z_=ls(t,tk+.12,tk+.55); X=-1.35; p=cobra(t+3,h=2.45-.35*z_,on=.05,verso=(1,0,-.45),av=.15*k+.85*z_,bocca=.25+.70*z_); K['c']=cob.posa(0,p,(X,0,0)); f_=ls(t,tk-.25,tk+.5); pn=cobra(t*1.3+1,h=2.0-.55*f_,on=.12,verso=(1,0,.35),av=-.30*f_,bocca=.35*(1-f_)+.1); K['n']=naj.posa(0,pn,(1.12,-.10,0),yaw=math.pi,sc=.70); a=math.radians(mix(-84,-66,k)); r=mix(8.0,7.2,k); camera((.05+r*math.cos(a),r*math.sin(a),1.15),(.05,0,1.10),29,t=t,luce=1.1,scossa=.008*z_,f=34); er=dict(corsia=[(-.4,1.5)])
    erba(T,1.,**er)
    polvere(E,t,T,c,tinta)
    # gocce di veleno / molecole respinte: usano gli ultimi cubetti della polvere
    G_=[]
    if n=='ven':
        for p0,t0 in W.rec_['gocce']:
            e=t-t0
            if 0<e<.30: G_.append((p0+A(.004,0,-.004-.02*e/.3),.026*e/.30))
            elif .30<=e<.95: G_.append((p0+A(.004,0,-.024-1.9*(e-.30)**2),.026))
    if n=='scudo': G_=W.rec_['veleno']
    W.VEL_.hide_render=not G_
    if G_: m=W.VEL_['n']; q=np.zeros((m,3)); z=np.zeros(m); G_=G_[:m]; q[:len(G_)]=[g[0] for g in G_]; z[:len(G_)]=[g[1] for g in G_]; cubi(W.VEL_,q,z*(1.9 if n=='scudo' else 1.25))
    anelli(0,an[0][-5:] if n in('chi','vince','scudo') else an[0]); anelli(1,an[1]); bpy.context.view_layer.update(); o={'flash':round(float(min(1,fl)),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def CAM_(): return np.array(W.CAM.location)
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__': # scene nomi.. larghezza cartella frazioni
    nomi=sys.argv[1].split(','); w=int(sys.argv[2]); out=sys.argv[3]; fr=[float(x) for x in sys.argv[4].split(',')]; prepara(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 6,2)
    for q in J:
        if q['n'] in nomi:
            for f in fr: T=q['a']+f*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(f*1000):03d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],f,flush=True)
