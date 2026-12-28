from mondo import *
import mondo as W
PAR=json.load(open(QUI+'/parole.json'))
def quando(n,parola,j=0): return [w['a'] for w in PAR if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
R_=lambda t0,**x:{**fermo_e(t0),**x}
C_=lambda t0,**x:{**fermo_n(t0),**x}
def miscela(a,b,k):
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if q in('codaw','codaf','t'): o[q]=x if x is not None else y; continue
        if q in('tro','troz'):
            x=x or [0]*NT; y=y or [0]*NT; o[q]=[i*(1-k)+j*k for i,j in zip(x,y)]; continue
        if isinstance(x,dict) or isinstance(y,dict):
            if 'fk' in (x or {}) or 'fk' in (y or {}): o[q]=x or y
            else: x=x or dict(x=0,z=0,a=0); y=y or dict(x=0,z=0,a=0); o[q]={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in {**x,**y}}
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def barrisce(p,k,t): return miscela(p,{**p,**tromba(t,1.),'ore':1.15+.10*math.sin(t*7),'bocca':.42+.03*math.sin(t*39),'collo':p.get('collo',0)+.10,'testa':p.get('testa',0)+.16+.010*math.sin(t*43)},k)
def punto(D,p,nome,yaw=0,sc=1.):
    R,Tr=D.scheletro(p); os_,q=D.CH[nome]; i=D.IX[os_]; return (rz(yaw)*sc)@(R[i]@A(*q)+Tr[i])
GIU_=[.02,-.06,-.02,.10,.34,.62,.80]; SU_=[.95,.42,.10,.05,.34,.62,.80]
def presa_z(D,c): return punto(D,dict(collo=c,testa=c*.6,tro=GIU_),'gancio')[2]
def trova(D):
    a,b=-.7,.3
    for _ in range(24):
        m=(a+b)/2
        if presa_z(D,m)>.135: b=m
        else: a=m
    return a
def cade(yaw,phi): return rz(yaw)@rx(phi)@rz(-yaw)
def scena(n,t,d,T):
    ele,rin=W.ele_,W.rin_; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; er=dict(togli=[],corsia=()); D=ele.D
    D.CH.setdefault('gancio',('tro7',(1.43+.180,0,.255)))
    for o in ele.o+rin.o: o.hide_render=True
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('sera',sole=(-3.4,46.,12.)); ro=ls(tt,.05,.35)*(1-ls(tt,1.5,2.1)) if n=='chi' else ls(t,1.75,2.1)
        K['e']=ele.posa(0,barrisce(R_(tt,testaz=.10+.05*math.sin(tt*1.3),colloz=.12,piega=.12,bocca=.06,ore=.75+.18*math.sin(tt*2.3)),ro,tt),(1.02,1.95,0),yaw=-2.22,sc=1.36)
        K['n']=rin.posa(0,C_(tt,testaz=-.10+.06*math.sin(tt*1.1),collo=.06,testa=.10+.03*math.sin(tt*1.6),bocca=.05+.05*math.sin(tt*2)),(-1.02,-.50,0),yaw=-.98,sc=1.40); z=mix(7.5,6.8,ls(tt,-3,3)); camera((.05,-z,1.0),(.05,0,1.36),26,t=tt,luce=1.35,scossa=.010*ro); er=dict(togli=[(-.7,-.7,1.25),(1.0,1.6,1.3)],corsia=())
    elif n=='ele':
        v=VEP; x=v*t-1.2; ambiente('savana'); K['e']=ele.posa(0,{**passo_e(t),'bocca':.05},(x,0,0)); k=ls(t,.7,2.2); a=math.radians(mix(-24,-60,k)); r=mix(4.3,7.9,k); cx=x+mix(1.05,.30,k); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(-.1,5,EP['T']/4)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.75,1.15,k)),(cx,0,mix(1.34,1.0,k)),mix(24,26,k),t=t,luce=1.05,scossa=.012*im); c=(x,0,0); E=[(q,(v*q-1.2+(.5 if i%2 else -.6),.28*(-1)**(i//2),.03),14,1.1) for i,q in enumerate(np.arange(-.1,5,EP['T']/4))]; er=dict(corsia=[(-.5,1.1)])
    elif n=='tro':
        ambiente('savana'); tl=quando(n,'lift')-.05; tg=tl-.42; cg=trova(D) if 'cg' not in W.rec_ else W.rec_['cg']; W.rec_['cg']=cg
        k1=ls(t,tg-.95,tg); al=ls(t,tl,tl+1.15); gi=dict(collo=cg,testa=cg*.6,tro=GIU_,troz=[0]*NT,dz=0,sch2=0,testaz=0); w=math.sin(t*2.2); on=[.30+.12*w,.10+.12*math.sin(t*2.2-.5),.05+.15*math.sin(t*2.2-1),.10+.18*math.sin(t*2.2-1.5),.16+.22*math.sin(t*2.2-2),.25+.25*math.sin(t*2.2-2.5),.3+.25*math.sin(t*2.2-3)]
        p=R_(t,tro=on,collo=.02+.02*w,testaz=.05*math.sin(t*1.2)); p=miscela(p,{**R_(t),**gi},k1); su={**R_(t),'collo':.10+.015*math.sin(t*3),'testa':.12,'tro':[q+.02*math.sin(t*3+i) for i,q in enumerate(SU_)],'troz':[0]*NT,'bocca':.22,'ore':.70+.2*math.sin(t*3),'testaz':.03*math.sin(t*1.6)}; p=miscela(p,su,al)
        K['e']=ele.posa(0,p,(0,0,0)); terra_=punto(D,{**R_(tg),**gi},'gancio'); q=K['e']['gancio'] if t>=tg else terra_; tronco(q,rz(.10*al*math.sin(t*1.3))@rx(.05*al*math.sin(t*2.1))); a=math.radians(mix(-62,-36,ls(t,tg-1.2,tl+1.2))); r=mix(mix(4.6,5.4,ls(t,.5,tg)),6.4,al); camera((1.30+r*math.cos(a),r*math.sin(a),mix(.95,1.25,al)),(1.28,0,mix(.92,1.30,al)),26,t=t,luce=1.05,f=24,scossa=.008*al*(1-ls(t,tl+1,tl+1.6))); c=(1.2,0,.2); er=dict(togli=[(0.2,0,1.05),(1.5,0,1.0)]); E=[(tl+.05,(terra_[0],q_*.5,.06),22,1.2) for q_ in(-1,0,1)]
    elif n=='zanne':
        ambiente('savana'); z_=mix(.16,1.0,ls(t,.55,3.05)); K['e']=ele.posa(0,R_(t,testaz=-.10+.05*math.sin(t*1.2),collo=.10,testa=.06,tro=[-.10+.03*math.sin(t*1.6),-.10,-.05,.0,.05,.1,.2],ore=.35+.18*math.sin(t*2.4)),(0,0,0),zan=z_); a=math.radians(mix(-66,-34,u)); r=mix(3.5,3.9,u); camera((1.40+r*math.cos(a),r*math.sin(a),mix(1.10,1.25,u)),(1.36,0,1.28),25,t=t,luce=1.05,f=28); c=(1.2,0,.6); er=dict(togli=[(.2,0,1.1),(1.5,-.4,1.)])
        if .55<t<3.2:
            f=D.CH; q=K['e']['zbased']*(1-z_)**2+2*z_*(1-z_)*(K['e']['zmezzod']+A(0,0,-.10))+K['e']['zannad']*z_*z_; E=[(.6+j*.24,tuple(q),7,.7) for j in range(int((t-.6)/.24)+1) if t-.6-j*.24<.5]; tinta='#fff0b8'
    elif n=='rin':
        tc=quando(n,'charges')-.10; ambiente('savana'); g=ls(t,tc-.05,tc+.40); x0=-1.0; x=x0+VNP*min(t,tc)+(VNC*.92*(t-tc-.12*(1-math.exp(-(t-tc)/.12))) if t>tc else 0); p=miscela({**quattro(t,**NP),'testa':.05,'collo':.02},corsa_n(t),g); K['n']=rin.posa(0,p,(x,0,0),sc=1.25); k=ls(t,.35,1.5); a=math.radians(mix(mix(-26,-62,k),-50,g)); r=mix(mix(3.1,5.6,k),6.0,g); cx=x+mix(.85,.12,k)+.10*g; im=max([math.exp(-(t-q)*12)*(tc<q<=t) for q in np.arange(tc,6,.21)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.62,.72,k)-.15*g),(cx,0,mix(.66,.62,k)),mix(25,28,g),t=t,luce=1.05,scossa=.016*im*g); c=(x,0,0); er=dict(corsia=[(-1.0,1.6)])
        E=[(q,(x0+VNP*tc+VNC*.92*(q-tc)-.5,.2*(-1)**i,.04),34,2.0) for i,q in enumerate(np.arange(tc+.05,6,.14)) if -.1<t-q<1.2]
    elif n=='corno':
        ambiente('savana'); K['n']=rin.posa(0,C_(t,testaz=.06*math.sin(t*1.1),collo=.10,testa=.14+.02*math.sin(t*1.5),bocca=.03+.04*math.sin(t*2.2)),(0,0,0),sc=1.35); tk=quando(n,'keratin')-.05; tu=quando(n,'nails')-.10; a=math.radians(mix(-72,-30,ls(t,0,4.8))); r=mix(3.7,3.1,ls(t,0,tk)); camera((1.46+r*math.cos(a),r*math.sin(a),mix(.95,1.15,u)),(1.44,0,.98),25,t=t,luce=1.05,f=26); c=(1.3,0,.4); er=dict(togli=[(.2,0,1.0),(1.6,-.5,1.0)]); b0,c0=K['n']['cbase'],K['n']['corno']; m0=K['n']['cmezzo']
        for t0 in(tk,tk+.35,tu,tu+.3):
            e=(t-t0)/.75
            if 0<e<1: q=b0*(1-e)**2+2*e*(1-e)*(2*m0-(b0+c0)/2)+c0*e*e; an[0].append(anello(q,(.25*(1-e),0,1.),.20-.13*e,.026*(1-e**3)+.003,26))
    elif n=='scontro':
        ambiente('sera',sole=(-6.5,46.,8.5)); tc=quando(n,'rhino')-.06; tg=quando(n,'but')-.02; ta=tg+.62; s=t-tc
        if s<0:
            k=ls(t,0,tc); za=dict(x=.13*math.sin(t*7.5),z=.10*max(0,math.cos(t*7.5)),a=0); K['n']=rin.posa(0,C_(t,collo=-.10,testa=-.05+.04*math.sin(t*3),testaz=.10,ad=za),(-1.05,-.55,0),yaw=.62,sc=1.25); K['e']=ele.posa(0,R_(t,ore=.6+.3*math.sin(t*3),testaz=.05,collo=.02),(1.75-.1*t,3.7,0),yaw=-2.35,sc=1.12); camera((mix(-1.15,-.85,k),-5.3,.80),(mix(.10,.16,k),0,1.10),28,t=t,luce=1.25,f=38); c=(-.6,-.5,0); E=[(q,(-1.0,-.65,.04),14,1.2) for q in(.25,.65,1.05)]; er=dict(togli=[(-1.,-.7,1.3),(1.6,3.4,1.3)])
        else:
            xf=-2.05; b_=.60; uu=max(0,ta-t); v=VNC*.92; rem=v*uu*uu/(2*b_) if uu<b_ else v*(uu-b_/2); xr=xf-rem; q=ls(t,ta-.42,ta+.05); fr=math.exp(-((t-ta+.18)/.24)**2); po=miscela(corsa_n(t*.98),C_(t,pitch=-.03-.12*fr,collo=.02,testa=.10*fr,dz=-.03-.03*fr,ps=dict(x=.16*fr,z=0,a=0),pd=dict(x=.20*fr,z=0,a=0)),q); K['n']=rin.posa(0,po,(xr,0,0),sc=1.18); g=ls(t,tg-.05,tg+.35); K['e']=ele.posa(0,barrisce(R_(t,ore=.35+.2*math.sin(t*3),collo=-.02),g*(1-.35*ls(t,ta+1.2,ta+1.8)),t),(1.62,.08,0),yaw=math.pi)
            k=ls(t,tc,tg+.3); cx=mix(xr+.75,-.02,ls(t,tc+.45,tg+.10)); a=math.radians(mix(-52,-84,k)); r=mix(5.4,8.3,k); im=max([math.exp(-(t-w)*12)*(tc<=w<=t<ta) for w in np.arange(tc,ta,.21)]+[0]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.55,1.05,k)),(cx,0,mix(.95,1.10,k)),mix(27,30,k),t=t,luce=1.25,scossa=.016*im+.010*g*(1-ls(t,ta+.8,ta+1.4))); c=(cx,0,0); er=dict(corsia=[(-.9,1.7)]); E=[(tc+j*.15,(xf-(v*max(0,ta-tc-j*.15-b_/2))-.4,.2*(-1)**j,.04),20,1.6) for j in range(int((ta-tc)/.15)) if -.1<t-tc-j*.15<1.2]+[(ta-.40+.1*j,(xf+.2-.2*j,.22*(-1)**j,.05),40,2.1) for j in range(4)]
            for j in range(3):
                e=t-tg-.40-j*.28
                if 0<e<1.: an[0].append(anello(K['e']['punta']+A(-1,0,.35)*(.1+e*.9),(-1,-.35,.3),.10+e*.7,.045*(1-e)+.005,30))
    elif n=='lotta':
        ambiente('sera',sole=(-6.5,46.,8.5)); tb=quando(n,'swings')+.30; tk=quando(n,'tusks')-.02; tp=quando(n,'push')-.02; v=VNC*.92; xc=-1.62; r0=max(0,t-tk); r1=max(0,t-tp); im=math.exp(-r0*6)*(r0>0); ip=math.exp(-r1*5)*(r1>0); st=ls(t,tk,tk+.12)*(1-ls(t,tp-.05,tp+.12))
        b_=.55; uu=max(0,tb-t); rem=v*uu*uu/(2*b_) if uu<b_ else v*(uu-b_/2); q=ls(t,tb-.35,tb+.05); su=ls(t,tb-.02,tk); tr_=.022*math.sin(t*41)*st; sp=1.30*(1-math.exp(-r1*2.3)); xr=xc-.42-rem+.42*ls(t,tb,tk)-.10*(1-math.exp(-r0*14))*(r0>0)+.07*math.sin(r0*9)*st+tr_-sp
        giuR=dict(collo=-.20,testa=-.22,pitch=-.05); suR=dict(collo=.10,testa=.20,pitch=.04,bocca=.16,testaz=.07*math.sin(t*13)*st)
        pr=miscela(corsa_n(t*.98),{**C_(t),**giuR},q); chu={k_:w_ for k_,w_ in corsa_n(t*1.25).items() if k_ in('as','ad','ps','pd')}
        pr=miscela(pr,{**C_(t),**suR},su); pr=miscela(pr,{**pr,**chu},ls(t,tk-.06,tk+.08))
        if r1>0: fi={**C_(t),'collo':.02,'testa':.12,'bocca':.22*math.exp(-r1)}; pr=miscela(miscela(pr,{**fi,**chu},ls(r1,.05,.5)),fi,ls(r1,.5,1.0))
        K['n']=rin.posa(0,pr,(xr,-.06,0),sc=1.18)
        xe=1.62-.14*ls(t,tb-.2,tk)+.10*(1-math.exp(-r0*14))*(r0>0)*(1-ls(r1,0,.2))-.05*math.sin(r0*9)*st+tr_-.72*(1-math.exp(-r1*3.2)); bl={'collo':-.10,'testa':-.06,'testaz':.05*math.sin(t*13+.6)*st,'ore':1.0+.12*math.sin(t*8),'bocca':.18,'tro':[1.05+.04*math.sin(t*9),.85,.55,.35,.1,-.3,-.6],'troz':[0]*NT}
        w=R_(t,ore=.55+.25*math.sin(t*3),collo=-.02); w=miscela(w,{**w,**bl},ls(t,tb-.75,tb-.02)); w=miscela(w,{**passo_e(t,EC),**bl,'testa':.16*math.exp(-r1*2)-.02},ls(r1,0,.15)*(1-ls(r1,.75,1.15))) if r1>0 else w
        K['e']=ele.posa(0,w,(xe,.05,0),yaw=math.pi)
        k=ls(t,tb-.9,tk); cx=mix(xr+.75,-.50,ls(t,tb-1.0,tb))-.92*ls(r1,.0,.7); a=math.radians(mix(-58,-72,k)-12*ls(t,tk,tp)-6*ls(r1,0,1.)); r=mix(6.0,6.7,k)+.9*ls(r1,.0,.8); ca_=max([math.exp(-(t-w_)*12)*(w_<=t<tb) for w_ in np.arange(0,tb,.21)]+[0]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.62,.90,k)),(cx,0,mix(.88,1.06,k)),28,t=t,luce=1.25,scossa=.016*ca_+.060*im+.045*ip+.008*st)
        fl=.75*max(0,1-r0/.10)*(r0>0); c=(cx,0,0); er=dict(corsia=[(-.9,1.7)]); ct=tuple((K['n']['corno']+K['n']['cmezzo'])/2)
        W.rec_.setdefault('ct',None); E=[(j*.15,(xc-.42-v*max(0,tb-j*.15-b_/2)-.4,.2*(-1)**j,.04),20,1.6) for j in range(int(tb/.15)) if -.1<t-j*.15<1.2]+[(tk+.02,(xc+1.40,-.35,1.0),60,2.0)]+[(tk+.10+.13*j,(xc-.55-.1*j,.24*(-1)**j,.05),24,1.6) for j in range(6)]+[(tp+.02+.13*j,(xc-.3-.24*j,.24*(-1)**j,.05),34,1.9) for j in range(6)]
        for j in range(2):
            e=r0-j*.10
            if 0<e<.5: an[1 if j else 0].append(anello(A(xc+1.42,-.45,1.0),(.05,-1,.1),.10+e*2.1,.060*(1-e/.5)+.004,40))
    elif n=='attacco':
        ambiente('sera',sole=(-6.5,46.,8.5)); tl=quando(n,'lowers')-.05; tp=quando(n,'pushes')+.02; r1=max(0,t-tp); im=math.exp(-r1*5)*(r1>0); gi=ls(t,tl,tl+.55); ca=ls(t,tp-.80,tp); ro=ls(r1,1.10,1.40)
        yn=.0+.95*ls(t,tp-.75,tp+.02); sp=1.25*(1-math.exp(-r1*2.6)); xe=1.62+.10*ls(t,tl,tp-.8)-1.62*ca**1.35-.80*(1-math.exp(-r1*2.4)); phi=-1.42*ls(r1,.10,.74)-.06*math.exp(-max(0,r1-.74)*6)*math.sin(max(0,r1-.74)*16); lift=.36*abs(math.sin(phi)); xr=-2.05-sp
        giu={'collo':-.26,'testa':-.20,'tro':[.35,.45,.55,.6,.6,.5,.4],'troz':[0]*NT,'ore':.75,'bocca':.05}; w=R_(t,ore=.8+.2*math.sin(t*3)); w=miscela(w,{**w,**giu},gi); w=miscela(w,{**passo_e(t,EC),**giu},ca*(1-ls(r1,.5,1.0))); sp_=ls(r1,0,.10)*(1-ls(r1,.6,1.1)); w={**w,'testa':w.get('testa',0)+.40*sp_,'collo':w.get('collo',0)+.14*sp_}; w=barrisce(w if ro<=0 else miscela(w,R_(t),ro),ro,t)
        K['e']=ele.posa(0,w,(xe,.05,0),yaw=math.pi)
        z_=t*9; sc_=ls(r1,.12,.5); fuori=lambda i:dict(x=.10*math.sin(z_+i)*sc_*math.exp(-r1*.5),z=(.07+.06*math.sin(z_*1.1+i*1.7)*math.exp(-r1*.5))*sc_,a=-.3*sc_)
        pr=C_(t,collo=-.06,testa=.05,testaz=.12*ls(t,tl,tp)); pr=miscela(pr,{**C_(t),'collo':.12,'testa':.16,'bocca':.28*math.exp(-r1*.8),'as':fuori(0),'ad':fuori(1.5),'ps':fuori(3),'pd':fuori(4.5),'testaz':.12*math.sin(t*3)*math.exp(-r1)},sc_)
        K['n']=rin.posa(0,pr,(xr,.0,lift*1.18),yaw=yn,sc=1.18,giro=cade(yn,phi)); k=ls(t,tp-.8,tp); cx=mix(mix(-.05,-.20,u),-1.25,k)-1.36*ls(r1,.05,.8); a=math.radians(mix(-88,-72,u)-14*ls(r1,.1,.9)); r=mix(mix(8.0,7.3,u),6.2,k)+1.3*ls(r1,.2,1.0); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.0,.85,k)),(cx,0,mix(1.08,1.0,k)),30,t=t,luce=1.25,scossa=.065*im+.035*math.exp(-max(0,r1-.74)*7)*(r1>.74)+.008*ro); fl=.8*max(0,1-r1/.10)*(r1>0); c=(cx,0,0); er=dict(corsia=[(-.9,1.9)])
        E=[(tp,(-1.75,-.25,.62),70,2.3),(tp+.10,(-2.2,0,.05),60,2.2),(tp+.74,(-3.3,.1,.05),110,2.4)]+[(tp-.72+j*.185,(1.4-j*.5,.25*(-1)**j,.05),24,1.6) for j in range(4)]
        for j in range(2):
            e=r1-j*.10
            if 0<e<.6: an[1 if j else 0].append(anello(A(-1.72,-.35,.72),(.15,-1,.1),.15+e*2.6,.075*(1-e/.6)+.005,44))
    elif n=='vince':
        ambiente('sera',sole=(4.2,46.,10.5)); tr=quando(n,'elephant')-.02; g=ls(t,tr-.06,tr+.28); K['e']=ele.posa(0,barrisce(R_(t,ore=.75+.2*math.sin(t*3),testaz=.08,collo=.03),g,t),(-.22,.85,.0),yaw=-math.pi/2+.20,sc=1.12); xx=-1.9-1.9*t; K['n']=rin.posa(0,corsa_n(t),(xx,5.2+.9*t,0),yaw=math.pi-.44,sc=1.1); camera((mix(.70,.45,u),-5.9,mix(.75,.55,u)),(.06,0,mix(1.08,1.60,g)),mix(28,28,u),t=t,luce=1.3,scossa=.012*g*(1-ls(t,2.4,3.))); er=dict(togli=[(.15,.2,1.35)]); E=[(tr+.05,(q*.5,.2,.05),50,2.0) for q in(-1,1)]+[(q,(-1.9-1.9*q+.8,5.2+.9*q,.1),14,1.4) for q in np.arange(0,3,.25)]
        for j in range(6):
            e=t-tr-.18-j*.30
            if 0<e<1.4: av=U(.10,-1.,.55); an[0].append(anello(K['e']['punta']+av*(.15+e*1.5),av,.14+e*1.0,.050*(1-e/1.4)+.006,28))
    elif n=='vero':
        ty=quando(n,'young')-.05; tr=quando(n,'rangers')-.10; ts=quando(n,'attacks')-.12; ambiente('savana'); gio=lambda i,tt:{**passo_e(tt+i*.31,{**EC,'T':.56,'S':.80}),'ore':.85+.2*math.sin(tt*6+i*2),'bocca':.2,**tromba(tt+i,.55+.25*math.sin(tt*3+i*2))}; G_=((-2.35,.55,.60),(-3.55,-.45,.64),(-4.5,.75,.56))
        if t<ty:
            k=t/ty; [ele.posa(i,{**passo_e(t+i*.4,{**EP,'T':1.1}),'testaz':.12*math.sin(t*1.5+i)},(q[0],q[1]-.33*t,0),yaw=-math.pi/2+q[3],sc=q[2],zan=.42) for i,q in enumerate(((-.15,.35,.80,.18),(-1.02,1.75,.72,.34),(.98,1.95,.76,-.10)))]; camera((mix(.5,.1,k),-5.0,.62),(0,0,.98),27,t=t,luce=1.1); er=dict(togli=[(0,0,1.7),(0,1.5,1.4)])
        elif t<tr:
            s=t-ty; v=VNC*.80; x=v*s; K['n']=rin.posa(0,corsa_n(t*.95),(x+.95,-.05,0),sc=1.12); [ele.posa(i,gio(i,t),(x+q[0]+1.05+.22*s,q[1],0),sc=q[2]*1.12,zan=.42) for i,q in enumerate(G_)]; k=ls(s,0,2.6); a=math.radians(mix(-34,-70,k)); r=mix(6.4,8.6,k); cx=x+mix(.35,.0,k); im=max([math.exp(-(t-w)*12)*(w<=t) for w in np.arange(ty,ty+4,.21)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.70,1.0,k)),(cx,0,.92),28,t=t,luce=1.05,scossa=.012*im); c=(x-.5,0,0); er=dict(corsia=[(-.6,1.9)],dx=x); E=[(ty+j*.16,(v*j*.16-1.3+(.9 if j%2 else -1.),.4*(-1)**(j//2),.05),20,1.6) for j in range(22) if -.1<s-j*.16<1.2]
        elif t<ts:
            s=t-tr; [ele.posa(i,{**passo_e(t+i*.47),'testaz':.05*math.sin(t+i),'ore':.45+.25*math.sin(t*2.5+i*1.3)},(q[0],q[1]-VEP*.9*s,0),yaw=-math.pi/2+q[2],sc=1.12) for i,q in enumerate(((.05,.55,.10),(-1.42,2.0,.16),(1.55,2.3,-.08),(-2.75,4.3,.20),(2.95,4.6,-.14),(.42,4.9,.02)))]; im=max([math.exp(-(s-w)*7)*(w<=s) for w in np.arange(.02,3,.24)]); camera((mix(-.55,-.2,s/2.2),-6.9-.25*s,mix(.70,1.0,s/2.2)),(.05,0,1.22),30,t=t,luce=1.1,scossa=.016*im,f=40,fuoco=6.8); c=(0,-1,0); er=dict(togli=[(0,-.2,1.3),(0,-1.4,1.2),(-1.4,.8,.9),(1.5,1.,.9)]); E=[(j*.24+tr,(.05+.3*(-1)**j,.2-VEP*.9*j*.24,.04),18,1.3) for j in range(10)]
        else:
            s=t-ts; ele.posa(0,R_(t,testaz=.16+.04*math.sin(t),collo=.02,ore=.45+.2*math.sin(t*2.2)),(-.05,1.7,0),yaw=-math.pi+.62,sc=1.22); [ele.posa(i+1,R_(t+i*2,testaz=.10*math.sin(t*1.2+i*2),ore=.4+.25*math.sin(t*3+i*2)),(q[0],q[1],0),yaw=q[2],sc=q[3],zan=.42) for i,q in enumerate(((1.42,.35,-2.55,.62),(-1.75,2.6,-.60,.62)))]; K['n']=rin.posa(0,C_(t,collo=-.20,testa=-.10+.03*math.sin(t*2.6),bocca=.08+.08*math.sin(t*7)),(-.95,-.55,0),yaw=-.42,sc=1.02); camera((mix(.35,.15,s/1.7),-6.3,1.05),(.05,0,1.08),28,t=t,luce=1.1,f=34); er=dict(togli=[(-.8,-.6,1.15),(0,1.4,1.3),(1.4,.3,.8)])
    erba(T,1.,**er)
    polvere(E,t,T,c,tinta); anelli(0,an[0][-5:] if n not in('attacco','lotta') else an[0]); anelli(1,an[1]); bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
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
