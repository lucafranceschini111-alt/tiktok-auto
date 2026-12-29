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
SI,SC=1.15,.80
I_=lambda t,**x:{**fermo_i(t),**x}
C_=lambda t,**x:{**fermo_c(t),**x}
TR=dict(tinta='#3f6f86',schiuma='#ffe2c0'); SP='#ffeeda'; RIVA=dict(z0=-.10,nin=False)
PEND={k:dict(fk=v) for k,v in {'as':(-.9,-.3,-.3,.5),'ad':(-.9,-.3,-.3,.5),'ps':(-.7,-.5,-.5,.5),'pd':(-.7,-.5,-.5,.5)}.items()}
def attorno(D,p,C,G,nome='centro',sc=1.):
    """loc perche' il punto 'nome' cada in C con rotazione G"""
    return np.array(C,float)-(G*sc)@punto(D,p,nome)
def base_testa(D,p,yaw): R,_=D.scheletro(p); return rz(yaw)@R[D.IX['testa']]
YA=math.pi-.72; DIR=A(math.cos(YA),math.sin(YA),0) # il coccodrillo arriva di sbieco verso la zampa
XI=-.60
def morde(p,gamba,sc=SC): # posizione del coccodrillo con la zampa tra i denti
    return gamba-(rz(YA)*sc)@((punto(W.coc.D,p,'zanna')+punto(W.coc.D,p,'bocca'))/2)+DIR*.10
def sferza(t,k): return dict(colloz=.11*k*math.sin(t*15),testaz=.09*k*math.sin(t*15+.5),testax=.42*k*math.sin(t*15+.9),piega=-.10*k*math.sin(t*15),codaamp=.12+.30*k,codav=11. if k>.05 else 2.)
def scena(n,t,d,T):
    ipp,coc=W.ipp,W.coc; Di,Dc=ipp.D,coc.D; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; bo=[]; lib=[]; sp=0
    for o in ipp.o+coc.o: o.hide_render=True
    W.NIN.location=(0,0,0); LIB=lambda X:[(X+q*1.1,w,1.0) for q in range(-5,6) for w in(-2.2,-1.1,0.,1.1)]; RIVE=[(q*1.0,3.6+w,1.0) for q in range(-6,7) for w in(0,1.2,2.4,3.4)]
    def cam_(*a,**k): camera(*a,**k); lib.append((CAM_()[0],CAM_()[1],2.4))
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('tramonto',sole=(6.5,46,17)); W.ERBA.location=(0,8.2,0); fiume(tt+3,**TR,z0=-.02,urti=[(-.2,-1.0,tt+3-(tt*1.0)%1.6,.35)])
        b=.98+.12*math.sin(tt*2.0); K['i']=ipp.posa(0,I_(tt,bocca=b,testa=.42+.03*math.sin(tt*2.),collo=.14,testaz=-.10+.04*math.sin(tt*1.3)),(.66,1.45,0),yaw=-1.92,sc=1.55)
        K['c']=coc.posa(0,{**nuota_c(tt,.5),'pitch':.20,'collo':.08,'testa':.20,'testaz':.16,'bocca':.50+.10*math.sin(tt*2.6+1)},(-.92,-.50,-.20),yaw=-1.16,sc=1.05); z=mix(7.1,6.4,ls(tt,-3,3)); cam_((.02,-z,1.20),(.02,0,1.16),24.5,t=tt,luce=1.7)
    elif n=='ippo':
        v=VIP*SI; x=v*t-1.; ambiente('riva'); K['i']=ipp.posa(0,{**passo_i(t),'testaz':-.10*math.sin(t*1.3),'bocca':.06+.05*math.sin(t*2)},(x,0,0),sc=SI); k=ls(t,.5,1.9); a=math.radians(mix(-14,-58,k)); r=mix(3.3,5.9,k); cx=x+mix(.95,.16,k); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(1.9,5,.43)]+[0])
        cam_((cx+r*math.cos(a),r*math.sin(a),mix(.60,.95,k)),(cx,0,mix(.62,.62,k)),mix(24,26,k),t=t,luce=1.7,scossa=.014*im); E=[(q,(v*q-1.+(.4 if i%2 else -.55),.25*(-1)**(i//2),.03),16,1.2) for i,q in enumerate(np.arange(1.9,5,.215))]; c=(x,0,0); fiume(T,y0=6.6,**RIVA,da=2.3); lib+=LIB(x)+RIVE
    elif n=='zanne':
        ambiente('riva'); o=ls(t,.15,1.05); b=.08+1.10*o+.03*math.sin(t*3.); k=ls(t,1.15,2.0); K['i']=ipp.posa(0,I_(t,bocca=b,testa=.46*o,collo=.14*o,testaz=-.12+.05*math.sin(t*1.1)),(0,0,0),sc=SI); f0=A(1.12,0,.72); f1=(K['i']['zbase']+K['i']['zpunta'])/2+A(-.12,.10,.22); p=f0*(1-k)+f1*k; a=math.radians(mix(mix(-14,-26,ls(t,0,1.2)),-44,k)); r=mix(mix(3.7,3.4,ls(t,0,1.2)),2.75,k)
        cam_(p+A(r*math.cos(a),r*math.sin(a),mix(-.05,.14,k)),p,mix(26,24,k),t=t,luce=2.1,f=34,mano=mix(1,.5,k)); fiume(T,y0=7.4,**RIVA,da=3.0); lib+=[(0,0,3.8)]
    elif n=='fondo':
        q=dict(T=1.30,S=.36,d=.50,fasi=IP['fasi'],alz=.13); v=q['S']/(q['d']*q['T'])*SI; x=v*t-1.1; ambiente('sotto'); g=2*math.pi*t/q['T']; w=.5-.5*math.cos(2*g); K['i']=ipp.posa(0,{**quattro(t+.2,**q),'dz':.05+.07*w,'pitch':.05*math.sin(2*g),'testaz':.08*math.sin(t*1.5),'testa':.06*math.sin(2*g+.5),'bocca':.05+.05*math.sin(t*2.3)},(x,0,0),sc=SI)
        k=ls(t,.2,2.2); a=math.radians(mix(-34,-66,k)); r=mix(4.7,5.9,k); cx=x+mix(.55,.15,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(.75,.95,k)),(cx,0,mix(.95,1.02,k)),26,t=t,luce=1.7,f=26); fiume(T,x0=x,z0=2.35,tinta='#8fe8e0',schiuma='#ffffff',nin=False,onde=1.6); fondale(T)
        for i,(a_,y_,z_,s_) in enumerate(((1.9,1.2,1.55,1),(1.5,1.7,1.78,1),(-1.6,-1.0,.95,-1))): salmone(i,(x+a_-s_*.55*(t-1.8)-.55*(t)*0,y_,z_+.05*math.sin(t*3+i)),.06*math.sin(t*2+i),math.pi if s_>0 else 0.,t+i)
        bo=[(j*.42+.1,(v*(j*.42+.1)-1.1+1.36,-.10,.74),11,.035) for j in range(9)]+[(q_,(v*q_-1.1+(.35 if i%2 else -.6),-.25,.05),6,.06) for i,q_ in enumerate(np.arange(.2,4,.33))]; E=[(q_,(v*q_-1.1+(.35 if i%2 else -.6),.25*(-1)**i,.03),14,.8) for i,q_ in enumerate(np.arange(.1,4,.33))]; tinta='#cfc598'; c=(x,0,.4); lib+=[(x+j*.7,w_,.9) for j in range(-4,5) for w_ in(-1.6,-.6,.4)]
    elif n=='cocco':
        ta=quando(n,'and')-.06; ambiente('riva')
        if t<ta:
            v=VELC*SC*1.1; x=v*t; K['c']=coc.posa(0,{**cammina(t),'bocca':.10+.08*math.sin(t*1.7)},(x-.75,0,0),sc=SC*1.1); k=ls(t,.3,1.35); a=mix(-14,-56,k); r=mix(2.7,5.5,k); cx=mix(1.35,.18,k)-.75; cam_((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.50,1.85,k)),(x+cx,0,mix(.40,.42,k)),mix(23,28,k),t=t,luce=1.9); fiume(T,y0=6.6,z0=-.10,nin=True,da=2.3); W.NIN.location=(0,1.2,0); lib+=LIB(x)+RIVE; c=(x,0,0)
        else:
            s=t-ta; W.ERBA.location=(0,8.2,0); K['c']=coc.posa(0,{**fermo_c(0.),'t':0.,'bocca':.0,'dz':.004*math.sin(t*1.2)},(.55,.75,-.300),yaw=-math.pi/2-.42,sc=1.1); fiume(T,onde=.55); k=u; cam_((mix(.45,.15,ls(s,0,2.6)),mix(-4.3,-3.5,ls(s,0,2.6)),.62),(.20,0,.30),21,t=t,luce=2.0,f=30,mano=.5); e=(s-.95)/1.05
            if 0<e<1: salmone(0,(-1.0+1.9*e,.95,.05+3.3*e*(1-e)*.75),math.atan2(3.3*.75*(1-2*e),1.9)*.9,0.,t); 
            tinta='#e9fff6'; E=[(ta+.95,(-.95,.95,.2),36,1.6),(ta+2.0,(.92,.95,.2),36,1.6)]
    elif n=='morso':
        tg=quando(n,'grabs')-.02; ts=quando(n,'spins')-.16; t1=quando(n,'when')-.22; ambiente('riva')
        if t<t1:
            sn=quando(n,'strongest')+.02; r1=max(0,t-sn); b=(.10+.72*ls(t,.05,.75)+.03*math.sin(t*4))*(1-ls(t,sn-.07,sn)); im=math.exp(-r1*8)*(r1>0); K['c']=coc.posa(0,C_(t,bocca=b,testa=b*.42,collo=.06,testaz=-.06),(0,0,0),sc=1.15); a=math.radians(mix(-50,-34,ls(t,0,1.9))); r=mix(3.3,2.9,ls(t,0,1.2)); f0=A(1.30,0,.50); cam_(f0+A(r*math.cos(a),r*math.sin(a),.22),f0,25,t=t,luce=2.1,f=32,scossa=.05*im); fiume(T,y0=7.4,**RIVA,da=3.0); lib+=[(0,0,3.8)]; fl=.6*max(0,1-r1/.08)*(r1>0); c=(1.,0,.2); E=[(sn,(1.75,-.12*q,.42),26,1.6) for q in(-1,1)]; tinta='#fff2d0'
            for j in range(2):
                e=(r1-j*.12)/.6
                if 0<e<1: an[j].append(anello(A(1.62,-.10,.42),(.5,-1,.1),.12+e*1.1,.055*(1-e)+.004,34))
        else:
            W.ERBA.location=(0,8.2,0); W.NIN.location=(0,4.,0); s=max(0,t-tg); g=ls(t,ts,ts+.18)*(1-ls(t,d-.35,d+.3)); an_=0 if t<ts else 15.5*(t-ts-.09*(1-math.exp(-(t-ts)/.09))); C=A(-.45,0,mix(.04,.27,ls(t,ts-.2,ts+.1))); pre=1-ls(t,tg-.30,tg); G=rx(an_); lo=1. if t>=tg else 0; p={**nuota_c(t,.4),'bocca':.62*ls(t,t1,tg-.12)*(1-ls(t,tg-.07,tg))+.20*(t>=tg-.07),'codaamp':.10+.22*g,'codav':9. if g>.02 else 3.,'piega':.16*g*math.sin(t*15)}
            l=attorno(Dc,p,C,G,sc=1.05)+A(-.55,0,0)*pre; K['c']=coc.posa(0,p,l,sc=1.05,giro=G); m=(K['c']['zanna']*.5+K['c']['bocca']*.5) if t>=tg else (G*1.05)@((punto(Dc,p,'zanna')+punto(Dc,p,'bocca'))/2)+l+A(.55,0,0)*pre; m=m+A(-.03,0,0); tronco(m if t>=tg else A(m[0],0,.17+.02*math.sin(t*3)),0,G@rz(.1)); q_=int(t/.13)
            fiume(T,onde=1+.9*g,urti=[(m[0],0,T-t+tg,.8)]*(t>tg)+[((.7 if j%2 else -1.2),.12*(-1)**j,T-t+ts+j*.24,.42) for j in range(7)]); a=math.radians(mix(-36,-50,ls(t,t1,d))); r=mix(4.5,4.9,ls(t,t1,ts+.5)); cam_((-.12+r*math.cos(a),r*math.sin(a),1.30),(-.12,0,.42),27,t=t,luce=1.9,scossa=.035*math.exp(-s*6)*(s>0)+.010*g); E=[(tg,(1.35,.2*q,.2),40,1.8) for q in(-1,1)]+[(ts+j*.15,((.8 if j%2 else -1.2)+.3*math.sin(j*2.),.25*(-1)**(j//2),.2),24,2.0) for j in range(9)]; tinta='#e9fff6'
    elif n=='scontro':
        ambiente('tramonto',sole=(-5.5,46,12)); tv=quando(n,'crocodile')-.27; ta=quando(n,'attacks')+.06; tm=quando(n,'bites')+.06; r1=max(0,t-tm); im=math.exp(-r1*6)*(r1>0); k_=ls(r1,.15,.45)
        pi_=I_(t,testaz=-.10*ls(t,tv,ta),bocca=.05+.04*math.sin(t*2)); su=I_(t,testaz=-.35,colloz=-.12,collo=.10+.03*math.sin(t*15),testa=.32,bocca=.80+.06*math.sin(t*21),pitch=.03+.012*math.sin(t*15),roll=.03*math.sin(t*15),ad=dict(x=.03+.045*math.sin(t*15)*k_,z=.0,a=0)); pi_=miscela(pi_,su,ls(r1,.0,.28)); li=A(XI+.02*math.sin(t*15)*k_,0,0); K['i']=ipp.posa(0,pi_,li,sc=SI); ga=K['i']['gambad']
        if t<ta: dist=2.05+.55*(ta-t)/ta*1.6; zc=-.245; pc={**nuota_c(t,.45),'bocca':0.}
        else:
            e=min(1,(t-ta)/(tm-ta)); dist=2.05*(1-e**1.25); zc=-.245*(1-ls(t,ta,ta+.30)); pc={**cammina((t-ta)*2.6,1.1),'bocca':(.80*ls(t,ta,ta+.4)*(1-ls(t,tm-.06,tm+.01))+.22*ls(t,tm-.06,tm)),'testa':.24*ls(t,ta,ta+.4)*(1-ls(t,tm-.06,tm+.01)),'pitch':.10*math.sin(min(1,(t-ta)/.5)*math.pi)}
            if r1>0: pc=miscela(pc,{**cammina(t*1.7,.6),**sferza(t,1.),'bocca':.24},ls(r1,0,.2))
        lc=morde(pc,A(ga[0],ga[1],0))*A(1,1,0)-DIR*dist+A(0,0,zc+.015); K['c']=coc.posa(0,pc,lc,yaw=YA,sc=SC); FI=dict(**TR,z0=-.10,nin=False,xa=.55,onde=1.); tinta=SP if ta<=t<ta+1.1 else '#d9b27a'; ps=lc+DIR*1.2
        if t<tv: k=t/tv; fiume(T,**FI,urti=[(lc[0]-.3,lc[1]+.2,T-(t%.55),.30)]); h=lc-DIR*mix(2.1,1.7,k); cam_((h[0]+.55,h[1]-.75,.95),(mix(.35,.15,k),-.25,mix(.42,.48,k)),30,t=t,luce=1.7,f=30,fuoco=3.6)
        else: k=ls(t,tv,tm); q=ls(r1,.3,1.8); a=math.radians(mix(mix(-88,-80,k),-72,q)); r=mix(mix(7.0,6.3,k),5.4,q); cx=mix(.42,.02,k); fiume(T,**FI,urti=[(1.9,-1.35,T-t+ta,1.3),(1.4,-1.0,T-t+ta+.15,1.)]*(t>ta)); cam_((cx+r*math.cos(a),r*math.sin(a),mix(1.25,1.0,k)),(cx,-.2,mix(.62,.66,k)),29,t=t,luce=1.75,scossa=.06*im+.006*k_)
        p0=(1.55,-1.15,.15); E=[(ta,p0,70,2.5),(ta+.10,(1.25,-.95,.15),50,2.2),(ta+.05,(2.1,-1.6,.15),50,2.2)]; fl=.7*max(0,1-r1/.09)*(r1>0)
        if r1>0: E=E[:1]+[(tm,tuple(ga),40,1.8)]+[(tm+.25+j*.22,(-.05+.15*(-1)**j,-.55,.05),18,1.4) for j in range(7)]
        for j in range(2):
            e=(r1-j*.10)/.5
            if 0<e<1: an[j].append(anello(A(ga[0],ga[1]-.15,ga[2]+.05),(.1,-1,.1),.10+e*1.2,.055*(1-e)+.004,36))
        W.ERBA.location=(0,8.2,0)
    elif n=='lotta':
        ambiente('tramonto',sole=(-5.5,46,12)); tk=quando(n,'shakes')+.10; tv=quando(n,'opens')-.10; r1=max(0,t-tk); im=math.exp(-r1*6)*(r1>0); st=1-ls(t,tk-.02,tk+.10); W.ERBA.location=(0,8.2,0); ca=ls(t,tk-.55,tk-.10); W0=t+5.22 # continua il ritmo della scena prima
        def ippo_(t):
            r1=max(0,t-tk); st=1-ls(t,tk-.02,tk+.10); ca=ls(t,tk-.55,tk-.10); W0=t+5.22
            su=I_(t,testaz=-.35,colloz=-.12,collo=.10+.03*math.sin(W0*15)*st,testa=.30,bocca=.55+.06*math.sin(t*21),pitch=.03+.012*math.sin(W0*15)*st,roll=.03*math.sin(W0*15)*st,ad=dict(x=.03+.045*math.sin(W0*15)*st-.10*ca*st,z=.0,a=0)); g_=ls(r1,0,.10)*(1-ls(r1,.40,.75)); ca_=dict(x=.03-.10*ca+.36*g_,z=.05*ca+.18*g_,a=.35*g_); pi_=miscela(su,{**su,'ad':ca_,'bocca':.25,'pitch':.05*ca+.06*g_,'collo':.02,'testa':.05},ls(t,tk-.35,tk)); go=ls(t,tv+.05,tv+.65); pi_=miscela(pi_,I_(t,bocca=1.24+.03*math.sin(t*34),testa=.46+.02*math.sin(t*37),collo=.15,testaz=-.42+.08*math.sin(t*2.2),colloz=-.14),go); li=A(XI+.02*math.sin(W0*15)*st+.25*ls(t,tv-.2,tv+.6),0,0); return pi_,li,go
        pi_,li,go=ippo_(t); K['i']=ipp.posa(0,pi_,li,sc=SI); ga=K['i']['gambad']; pk,lk,_=ippo_(tk); gk=SI*punto(Di,pk,'gambad')+lk
        pc={**cammina(W0*1.7,.6),**sferza(W0,1.),'bocca':.24}; g0=A(ga[0],ga[1],0) if r1<=0 else A(gk[0],gk[1],0); lc=morde(pc,g0)*A(1,1,0)+A(0,0,.015); roll=0; G=np.eye(3)
        if r1>0: # volo all'indietro, rotolando
            f=min(1,r1/.62); D_=1.30*(1-(1-f)**1.6); z=4*f*(1-f)*.42; roll=2*math.pi*ls(f,0,1); pv=C_(t,**PEND,bocca=.55,codaamp=.4,codav=11.); po=miscela({**pc,'bocca':.45},pv,ls(r1,0,.12)); po=miscela(po,C_(t,bocca=.34+.14*math.sin(t*3),testa=.12,collo=.05,codaamp=.22,codav=4.),ls(r1,.56,.85)); G=rz(YA)@rx(roll); p0=morde(pc,g0)*A(1,1,0)+(rz(YA)*SC)@punto(Dc,C_(0),'centro'); re=.30*ls(t,tv+.3,tv+1.4); C=p0*A(1,1,0)-DIR*(D_+re)+A(0,0,.28*SC+z); K['c']=coc.posa(0,po,attorno(Dc,po,C,G,sc=SC),sc=SC,giro=G)
        else: K['c']=coc.posa(0,pc,lc,yaw=YA,sc=SC)
        fiume(T,**TR,z0=-.10,nin=False,xa=.55,urti=[(1.6,-1.2,T-t+tk+.62,1.0)]*(r1>.6))
        if t<tv: k=ls(t,.0,1.5)*(1-ls(t,tk-.45,tk-.05)); q=ls(t,tk-.3,tk+.3); a=math.radians(mix(-72,-62,k)-10*q); r=mix(5.4,3.7,k)+1.1*q; cx=mix(.02,-.10,k)+.50*q; cam_((cx+r*math.cos(a),r*math.sin(a),mix(1.0,.72,k)),(cx,-.2,mix(.66,.48,k)),29,t=t,luce=1.75,scossa=.055*im+.007*st)
        else: k=ls(t,tv,d); f0=A(.62,-.46,.74); a=math.radians(mix(-36,-28,k)); r=mix(4.9,4.2,k); cam_(f0+A(r*math.cos(a),r*math.sin(a),mix(-.10,-.18,k)),f0,27,t=t,luce=1.8,f=34,scossa=.012*go)
        for j in range(5):
            e=(t-tv-.62-j*.30)/1.2
            if 0<e<1: av=U(1,-.45,.25); an[0].append(anello((K['i']['palato']+K['i']['lingua'])/2+av*(.25+e*1.7),av,.18+e*1.0,.050*(1-e)+.005,29))
        E=[(tk,tuple(g0+A(0,0,.25)),60,2.2)]*(r1>0)+[(tk+.60,(1.05,-.95,.08),50,2.0)]+[(j*.22,(-.05+.15*(-1)**j,-.55,.05),18,1.4) for j in range(int(tk/.22))]; fl=.55*max(0,1-r1/.09)*(r1>0)
        for j in range(2):
            e=(r1-j*.10)/.5
            if 0<e<1: an[1].append(anello(g0+A(.05,-.15,.30),(.1,-1,.1),.10+e*1.4,.060*(1-e)+.004,36))
    elif n=='attacco':
        ambiente('tramonto',sole=(-2.5,46,12)); W.ERBA.location=(0,8.2,0); tc=quando(n,'bite')+.16; tl=quando(n,'flies')-.02; tf=quando(n,'river')+.10; r1=max(0,t-tc); im=math.exp(-r1*6)*(r1>0); te=t<tl; ro=1-ls(t,tl-.30,tl); w=math.sin((t-tc)*11.5)
        x0=mix(-.62,-.12,ls(t,.0,tc)); ap=1.22*(1-ls(t,tc-.10,tc)); ch=.66; pi_=I_(t,bocca=max(ap,ch),testa=.40*(1-ls(t,tc-.10,tc))+.02,collo=.06,ps=dict(x=-.10*ls(t,0,tc),z=0,a=0))
        if r1>0: s_=ls(r1,.05,.35); ca=ls(t,tl-.34,tl-.12); wh=ls(t,tl-.12,tl+.10); pi_=miscela(pi_,I_(t,bocca=ch,testa=.26-.22*ca+.60*wh,collo=.16-.10*ca+.12*wh,testaz=.28*w*ro+.50*ca-.75*wh,colloz=.14*w*ro+.18*ca-.26*wh,testax=.16*w*ro,roll=.05*w*ro,pitch=.04+.03*wh,piega=.10*w*ro),s_)
        if t>=tl: pi_=miscela({**pi_,'bocca':ch+.45*ls(t,tl,tl+.12)},I_(t,bocca=.30+.75*ls(t,tf+.45,tf+.95)+.04*math.sin(t*20),testa=.10+.28*ls(t,tf+.45,tf+.95),collo=.08,testaz=-.12),ls(t,tl+.45,tl+1.1))
        K['i']=ipp.posa(0,pi_,(x0,0,0),sc=SI); M=(K['i']['palato']+K['i']['lingua'])/2
        def presa(p_,xx,tt):
            q=(rz(0)*SI)@((punto(Di,p_,'palato')+punto(Di,p_,'lingua'))/2)+A(xx,0,0); G=base_testa(Di,p_,0)@ry(-ch*.5)@rz(-math.pi/2+.10); return q,G
        fuga=C_(t,**PEND,bocca=.45+.25*math.sin(t*13),testa=.2,piega=.34*w,colloz=.25*w,codaamp=.42,codav=11.,codac=.12)
        if t<tc: qf,Gf=presa(I_(tc,bocca=ch,testa=.02,collo=.06),-.12,tc); k=ls(t,0,tc); pc=C_(t,bocca=.5,testa=.15,codaamp=.3,codav=8.); G=rz(-math.pi/2+.10); C=A(qf[0],qf[1]-.12*(1-k),.28*SC); C=C*(1-ls(t,tc-.08,tc))+qf*ls(t,tc-.08,tc); K['c']=coc.posa(0,pc,attorno(Dc,pc,C,G,sc=SC),sc=SC,giro=G)
        elif te: q,G=presa(pi_,x0,t); pc=fuga; K['c']=coc.posa(0,pc,attorno(Dc,pc,q,G,sc=SC),sc=SC,giro=G)
        else:
            f=(t-tl)/(tf-tl); pl=miscela(I_(tl,bocca=ch,testa=.02,collo=.06),I_(tl,bocca=ch,testa=.26-.22+.60*ls(tl,tl-.12,tl+.10),collo=.16-.10+.12*ls(tl,tl-.12,tl+.10),testaz=.50-.75*ls(tl,tl-.12,tl+.10),colloz=.18-.26*ls(tl,tl-.12,tl+.10),pitch=.04+.03*ls(tl,tl-.12,tl+.10)),1.); q,G0=presa(pl,-.12,tl); L_=A(2.55,.95,.0)
            if f<1: C=q*(1-f)+L_*f+A(0,0,4*f*(1-f)*1.75); G=ry(5.0*f)@rz(-1.6*f)@G0; pc=C_(t,**PEND,bocca=.6,codaamp=.5,codav=12.,piega=.3*math.sin(t*12)); K['c']=coc.posa(0,pc,attorno(Dc,pc,C,G,sc=SC),sc=SC,giro=G)
            else:
                s=t-tf
                if s>.55: K['c']=coc.posa(0,{**nuota_c(t,1.),'bocca':0.},(2.15+.30*(s-.55),1.35+1.15*(s-.55),-.225-.20*(1-ls(s,.55,.95))),yaw=1.25,sc=SC)
        s=t-tf; is_=math.exp(-max(0,s)*5)*(s>0); fiume(T,**TR,z0=-.10,nin=False,xa=.55,onde=1+.7*is_,urti=[(2.55,.95,T-t+tf+j*.14,1.9-.3*j) for j in range(4)]*(s>0)); k=ls(t,tl-.10,tl+.55); a=math.radians(mix(mix(-40,-30,ls(t,0,tl)),-72,k)); z_=ls(t,tf+.35,d); r=mix(mix(mix(4.5,4.8,ls(t,tc,tc+.5)),7.5,k),6.1,z_); cx=mix(mix(.62,1.12,k),.80,z_); cam_((cx+r*math.cos(a),mix(-.1,.3,k)+r*math.sin(a),mix(.95,1.35,k)),(cx,mix(-.1,.3,k),mix(.88,1.05,k)),mix(29,29,k),t=t,luce=1.75,scossa=.070*im+.010*ro*(r1>.1)+.060*is_)
        fl=.8*max(0,1-r1/.10)*(r1>0); tinta=SP; E=[(tc,tuple(M),70,2.4)]*(t<tf)+[(tf+.0,(2.55+.3*q_,.9,.15),75,3.4) for q_ in(-1,0,1)]+[(tf+.12,(2.55,.95,.2),70,4.2)]
        for j in range(2):
            e=(r1-j*.10)/.55
            if 0<e<1: an[j].append(anello(A(1.12,-.35,.72),(.75,-.7,.1),.15+e*1.9,.075*(1-e)+.005,44))
    elif n=='vince':
        ambiente('tramonto',sole=(3.4,46,13)); W.ERBA.location=(0,8.2,0); tr=quando(n,'hippo')-.02; g=ls(t,tr-.10,tr+.25); K['i']=ipp.posa(0,miscela(I_(t,testaz=-.12,bocca=.06,collo=.02),I_(t,bocca=1.20+.03*math.sin(t*36),testa=.48+.02*math.sin(t*33),collo=.18,testaz=-.12+.12*math.sin(t*2.4)),g),(-.12,.75,0),yaw=-math.pi/2+.34,sc=1.42); fiume(T,**TR,z0=-.02,urti=[(-.1,-.6,T-t+tr,1.2)]*(t>tr)+[(-.1,-.6,T-t+tr+.35,.9)]*(t>tr+.35)); K['c']=coc.posa(0,{**nuota_c(t*1.3,1.),'bocca':0.},(-1.4-.5*t,4.6+.5*t,-.18),yaw=math.pi-.7,sc=SC); cam_((mix(.55,.30,u),-5.3,mix(.80,.62,u)),(-.02,0,mix(.95,1.15,g)),mix(27,26,u),t=t,luce=1.7,scossa=.014*g*(1-ls(t,2.3,2.8))); E=[(tr+.02,(q*.55-.1,-.35,.15),50,2.1) for q in(-1,1)]; tinta=SP
        for j in range(6):
            e=(t-tr-.18-j*.30)/1.3
            if 0<e<1: av=U(.28,-1.,.30); an[0].append(anello((K['i']['palato']+K['i']['lingua'])/2+av*(.2+e*1.8),av,.20+e*1.15,.055*(1-e)+.006,25))
    elif n=='vero':
        tr=quando(n,'closest')-.42; tw=quando(n,'whales')-.32
        if t<tr:
            ambiente('riva'); k=t/tr; q=ls(t,.1,.7); m=.5+.5*math.sin(t*9.5); giu=1-ls(t,1.25,1.75); K['i']=ipp.posa(0,I_(t,collo=-.20*giu+.04,testa=-.42*giu+.06,bocca=.10+.16*m,testaz=.10*math.sin(t*2.2)-.10),(-.45,0,0),sc=SI*1.05); b=K['i']['bocca']; ramo(b+A(-.02,-.10,.03),rz(-.9)@ry(1.25+.25*math.sin(t*9.5)),1.15,1.); a=math.radians(mix(-40,-56,k)); r=mix(4.3,4.0,k); cam_((.35+r*math.cos(a),r*math.sin(a),.85),(.35,0,.55),26,t=t,luce=1.8,f=26); fiume(T,y0=6.6,**RIVA,da=2.3); lib+=[(q_*.55,w_,.62) for q_ in range(-3,2) for w_ in(-.4,.3)]+[(q_*.6,w_,.62) for q_ in range(-1,6) for w_ in(-2.8,-2.2,-1.6)]+RIVE+[(.75,-.75,.5)]; E=[(j*.33,tuple(A(.85,-.1,.12)),7,.8) for j in range(9)]; tinta='#8fc04a'
        else:
            s=t-tr; ambiente('mare'); fondale(T); x=.30*s; q=dict(T=1.30,S=.36,d=.50,fasi=IP['fasi'],alz=.13); g=2*math.pi*t/q['T']; k=ls(t,tw-.35,tw+.45); K['i']=ipp.posa(0,{**quattro(t,**q),'dz':.05+.05*math.sin(2*g),'testaz':-.35*math.sin(s*1.6)*(1-k)-.2*k,'collo':.10*k,'testa':.05+.22*k,'bocca':.10+.35*k},(x-.70,-.6,0),yaw=-.10,sc=SI*.92)
            nuotatore(0,t,(mix(-4.4,.15,ls(t,tw-1.1,tw+.75))+.22*max(0,t-tw-.4),1.9,2.98),-.22,2.05,amp=.12,vel=2.0,giro=rx(.38)); e=t-tw; nuotatore(1,t,(mix(-3.4,.55,ls(t,tw-.2,tw+1.05))+.30*max(0,e-.8),-.55,1.44+.10*math.sin(t*2.4)),-.20,.80,amp=.16,vel=8.,giro=ry(.10*math.cos(t*2.4))@rx(.15)); r=mix(5.0,8.0,k); a=math.radians(mix(-58,-74,k)); cx=mix(x-.45,.15,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(.85,1.45,k)),(cx,0,mix(.75,1.70,k)),mix(26,27.5,k),t=t,luce=1.8,f=40); bo=[(tr+j*.4,(.30*j*.4-.70+1.1,-.72,.66),10,.035) for j in range(10) if tr+j*.4<tw-.3]; W.ERBA.location=(0,2.,0); lib+=[(j*.7,w_,1.0) for j in range(-5,6) for w_ in(-3.6,-2.6,-1.6,-.6)]; tinta='#cfe8ff'
    if n in('fondo',) or(n=='vero' and W.AMBO=='mare'): pass
    erba(T,dx=c[0] if n in('ippo','cocco','fondo') and abs(c[0])>.01 else 0.,togli=lib,alta=1.35 if W.AMBO in('sotto','mare') else 1.); bolle(bo,t)
    polvere(E,t,T,c,tinta); anelli(0,an[0][-5:]); anelli(1,an[1][-4:]); bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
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
