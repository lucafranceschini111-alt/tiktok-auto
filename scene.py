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
def zompo(t,t0,t1): u=(t-t0)/(t1-t0); return 4*u*(1-u) if 0<u<1 else 0.
def urto(t,t0,v=6.): return math.exp(-max(0,t-t0)*v)*(t>=t0)
def traccia(t,L):
    if t<=L[0][0]: return np.array(L[0][1:],float)
    for a,b in zip(L,L[1:]):
        if t<b[0]: k=ls(t,a[0],b[0]); return np.array(a[1:],float)*(1-k)+np.array(b[1:],float)*k
    return np.array(L[-1][1:],float)
SK=.85; Rg=.19
C0=A(-.90,.15,0) # centro delle spire dell'anaconda nello scontro
def lingua_(t,f=3.1): return (.55+.45*math.sin(t*f))*(math.sin(t*f)>-.1)
def spire_(c,yaw,r0=.36,r1=.70,giri=1.45,n=20,fine=-1.9,resp=0.):
    """corpo arrotolato a terra, dalla coda (fuori) al centro"""
    o=[]
    for i in range(n): k=i/(n-1); a=fine-(1-k)*giri*2*math.pi+yaw; r=(r0+(r1-r0)*(1-k)**.8)*(1+resp); o.append((c[0]+r*math.cos(a),c[1]+r*math.sin(a),Rg*(1-.55*(1-k)**3)+.17*k**3))
    return o
def gira_(P,c,yaw): R=rz(yaw); return [tuple(R@A(*p)+A(c[0],c[1],0)) for p in P]
def boa_su(t,c=C0,yaw=0.,h=1.45,on=.10,av=0.,lato=0.,bocca=0.,verso=(1,0,-.10),r1=.70,**k):
    """arrotolata col collo alzato a esse che dondola"""
    s=lambda f:on*math.sin(t*1.7-f); N=[(-.02,-.22,.46),(-.20,-.06+.3*s(.3)+lato*.1,h*.50),(-.24+av*.2,.5*s(.7)+lato*.4,h*.74),(-.02+av*.7,.8*s(1.1)+lato*.8,h*.94),(.24+av,s(1.4)+lato,h)]
    v=rz(yaw)@A(*verso)+A(0,.10*math.sin(t*1.9),.04*math.sin(t*1.3)); return dict(t=t,C=filo(spire_(c,yaw,r1=r1,resp=.012*math.sin(t*2.2))+gira_(N,c,yaw)),dir=v,bocca=bocca,lingua=lingua_(t)*(bocca<.1),testaz=.06*math.sin(t*2.3),**k)
def boa_tesa(t,m,c=C0,yaw=0.,alza=.30,bocca=.6,dirz=0.,r1=.70,onda=0.,**k):
    """collo lanciato: la bocca arriva sul punto m"""
    m=A(*m); b=A(c[0],c[1],0)+rz(yaw)@A(-.02,-.22,.46); d=m-b; d/=np.linalg.norm(d); d=d+A(0,0,dirz); d/=np.linalg.norm(d); f=m-d*.40; e=f-b; n=np.cross(e/np.linalg.norm(e),A(0,0,1)); q=[tuple(b+e*u+A(0,0,alza*math.sin(math.pi*min(1,u*1.04)))+n*onda*math.sin(u*5.5-t*9)) for u in(.0,.2,.4,.6,.8,1.)]; return dict(t=t,C=filo(spire_(c,yaw,r1=r1)+q),dir=d,bocca=bocca,lingua=0,**k)
class Via:
    """sentiero fisso: il serpente ci scorre sopra, la testa e' a distanza s dall'inizio"""
    def __init__(v,P): v.S=dolce(P); v.s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v.S,axis=0),axis=1))]; v.L=v.s[-1]
    def in_(v,q): q=np.asarray(q,float); o=np.stack([np.interp(q,v.s,v.S[:,i]) for i in range(3)],-1); d=v.S[4]-v.S[0]; d=d/np.linalg.norm(d); return o+np.minimum(q,0)[...,None]*d
    def C(v,s): return v.in_(np.linspace(s-Boa.L,s,NC))
    def dir(v,s): d=v.in_(s)-v.in_(s-.12); return d/np.linalg.norm(d)
def muso(p,yaw=0.,sc=SK,D=None): D=D or W.kom.D; return (punto(D,p,'zanna',yaw,sc)+punto(D,p,'bocca',yaw,sc))/2
def china(p,z,sc=SK,lz=0.):
    """abbassa o alza il collo finche' la bocca sta all'altezza z"""
    a,b=-1.15,.75
    for _ in range(18):
        c=(a+b)/2
        if muso({**p,'collo':c,'testa':p.get('testa',0)},0,sc)[2]+lz<z: a=c
        else: b=c
    return {**p,'collo':(a+b)/2}
def scuoti(t,k,w=15.): return dict(colloz=.16*k*math.sin(t*w),testaz=.12*k*math.sin(t*w+.6),testax=.30*k*math.sin(t*w+1.),piega=-.12*k*math.sin(t*w),codaamp=.12+.30*k,codav=9. if k>.05 else 2.,lingua=0.)
FKZ=lambda t,k=1.:{'as':dict(fk=(-.4+.35*k*math.sin(t*13),-.5,-.2,.35)),'ad':dict(fk=(-.3+.35*k*math.sin(t*12+2),-.5,-.2,.35)),'ps':dict(fk=(-.2+.3*k*math.sin(t*11+1),-.4,-.3,.30)),'pd':dict(fk=(-.3+.3*k*math.sin(t*14+3),-.4,-.3,.30))}
def cuore(E,p,n,f,i): E.append((p,n,f,i))
TR=dict(tinta='#3f6f86',schiuma='#ffe2c0')
# lotta: sequenza del drago, cosi' si sa in anticipo dove passa la coda
HZ=.31
def lott(): return quando('lotta','neck')+.02,quando('lotta','spins')-.10,quando('lotta','tail')+.02
def drago_lotta(t):
    ts,tg,tw=lott(); XK=1.42; t0=tw-.70; x=min(1,max(0,(t-t0)/.70)); yaw=math.pi+.10+.22*ls(t,tg,t0)*(1-min(1,x*3))-(math.pi-.42)*x**1.7
    if t>tw: yaw-=.64*(1-math.exp(-(t-tw)*7))
    vel=ls(t,t0,t0+.25)*(1-ls(t,tw+.1,tw+.6)); su=ls(t,t0+.05,tw-.05)*(1-ls(t,tw+.2,tw+.8))
    k=ls(t,ts-.02,ts+.12)*(1-ls(t,tg-.1,tg+.2)); p=miscela({**fermo_k(t),'bocca':.20+.12*math.sin(t*6),'lingua':0},{**fermo_k(t),**scuoti(t,1.),'bocca':.62+.12*math.sin(t*17),'collo':.10+.06*math.sin(t*13),'testa':.22},k); q=cammina_k(t*2.4,1.); p=miscela(p,{**q,'bocca':.15,'codaamp':.05,'codav':2.},ls(t,tg,tg+.25)*(1-ls(t,tw+.15,tw+.5)))
    p['coda']=.30*su; p['codapiega']=.20*vel*(1-ls(t,tw-.20,tw+.02))-.20*ls(t,tw-.20,tw+.06)*(1-ls(t,tw+.35,tw+.9)); p['piega']=p.get('piega',0)*(1-vel)+.45*vel; c=punto(W.kom.D,{**p,'dz':0},'centro',yaw,SK); loc=A(XK-.10*ls(t,tg,tw),.10,0)-A(c[0],c[1],0); return p,loc,yaw
_CP={}
def colpo_coda():
    """punto e verso della coda nell'istante della frustata"""
    if 'c' not in _CP:
        tw=lott()[2]; f=lambda t:(lambda p,l,y:punto(W.kom.D,p,'codaf',y,SK)+l)(*drago_lotta(t)); a,b=f(tw),f(tw-.03); v=a-b; _CP['c']=(a,v/np.linalg.norm(v))
    return _CP['c']
_VI={}
AX=A(.10,.10,.60); RE=.385 # asse delle spire attorno al drago (che guarda a destra)
def avvolgi(ax,R,x0,x1,giri,su,avvicina):
    """sentiero: arriva da terra davanti a noi, gira attorno all'asse e la testa esce verso l'alto dal nostro lato"""
    n=int(giri*14); H=[]
    for i in range(n+1): f=-.62*math.pi+2*math.pi*giri*i/n; H.append((ax[0]+x0+(x1-x0)*i/n,ax[1]+R*math.sin(f),ax[2]+R*math.cos(f)))
    h=H[0]; G=[(h[0]+x,h[1]+y,Rg+z) for x,y,z in avvicina]; q=H[-1]; return Via(G+H+[(q[0]+x,q[1]+y,q[2]+z) for x,y,z in su]),Via(G+H).L
LUNGA=[(-.55*i,-.28+.30*math.sin(i*1.1),0) for i in range(16,1,-1)]+[(-.52,-.20,0),(-.20,-.08,.04)]
def via_spire():
    if 'v' not in _VI: _VI['v'],_VI['s2']=avvolgi(AX,RE,-.62,.72,2.06,[(.06,-.06,.30),(.10,-.20,.60),(.16,-.42,.84),(.30,-.72,.92)],LUNGA)
    return _VI
_VC={}
def via_caimano():
    if 'v' not in _VC: v,s=avvolgi(A(0,.10,.52),.355,-.42,.40,2.06,[(.05,-.05,.26),(.12,-.20,.42),(.30,-.40,.46)],LUNGA); _VC.update(v=v,s0=s-5.6,s1=v.L)
    return _VC
def stringi(C,ax,dr,R):
    """le spire si chiudono di dr"""
    C=C.copy(); q=C[:,1:]-ax[1:]; r=np.linalg.norm(q,axis=1)+1e-6; w=np.exp(-((r-R)/.10)**2); C[:,1:]-=q/r[:,None]*(dr*w)[:,None]; return C
def scena(n,t,d,T):
    ana,kom,cai=W.ana,W.kom,W.cai; Dk=kom.D; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; lib=[]; G_=[]
    for B in(ana,kom,cai,W.anb,W.kob):
        for o in B.o: o.hide_render=True
    if getattr(kom,'sporco',0) and n!='ferro': colora(kom.o[0],kom.c); kom.sporco=False
    W.NIN.location=(0,0,0); LIB=lambda X:[(X+q*1.1,w,1.0) for q in range(-5,6) for w in(-2.2,-1.1,0.,1.1)]; RIVE=[(q*1.0,3.6+w,1.0) for q in range(-6,7) for w in(0,1.2,2.4,3.4)]
    def cam_(*a,**k): camera(*a,**k); lib.append((CAM_()[0],CAM_()[1],2.6)); q=CAM_(); lib.append((q[0]*.6,q[1]*.6,1.3))
    def sera(sole=(-5.5,46.,12.)): ambiente('tramonto',sole=sole); fiume(T,y0=6.6,z0=-.10,nin=False,da=2.7,**TR); lib.extend(LIB(0)+RIVE)
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; sera((4.6,46.,17.)); K['a']=ana.posa(0,boa_su(tt+9,c=(.62,1.0,0),yaw=-1.95,h=2.05,on=.08,bocca=.85+.08*math.sin(tt*2.2),verso=(1,.10,-.06),r1=.66))
        K['k']=kom.posa(0,{**fermo_k(tt),'bocca':.62+.08*math.sin(tt*2.6),'collo':.16,'testa':.24,'testaz':.22,'colloz':.12,'lingua':0,'piega':.2},(-.50,-.42,0),yaw=-1.02,sc=1.0); z=mix(7.3,6.6,ls(tt,-3,3)); cam_((.05,-z,1.15),(.05,0,1.26),27,t=tt,luce=1.7)
    elif n=='squadra':
        sera((4.6,46.,17.)); a=quando(n,'snake')-.05; b=quando(n,'dragon')-.05; ka=urto(t,a,2.2); kb=urto(t,b,2.2); K['a']=ana.posa(0,boa_su(t+12,c=(.95,1.15,0),yaw=-2.35,h=1.95,on=.07,av=.30*ls(t,a-.15,a+.05)*ka,bocca=.10+.95*ls(t,a-.12,a+.05)*ka,verso=(1,.0,-.04),r1=.66))
        K['k']=kom.posa(0,{**fermo_k(t),'bocca':.08+.80*ls(t,b-.12,b+.05)*kb,'collo':.10+.10*kb,'testa':.05+.30*ls(t,b-.12,b+.05)*kb,'testaz':.10,'lingua':(lingua_(t,3.6) if t<b-.2 else 0)},(-1.15,-.50,0),yaw=-.62,sc=1.0); cam_((.10,-mix(6.2,5.8,u),1.15),(.10,0,1.16),25,t=t,luce=1.8,scossa=.02*(urto(t,a)+urto(t,b)))
    elif n=='ana':
        v=1.15; x=v*t; ambiente('giungla'); X=lambda s:x-s; A_=.72; k_=1.75; P=[(X(s),A_*math.sin(k_*X(s))*(1-.55*math.exp(-s*1.5)),Rg+.17*math.exp(-(s/.40)**2)+.02) for s in np.arange(7.5,-.01,-.25)]; C=filo(P); e=C[-1]-C[-4]; e=A(e[0],e[1]*.5,.02); K['a']=ana.posa(0,dict(t=t,C=C,dir=e/np.linalg.norm(e),lingua=lingua_(t,3.8),testaz=.05*math.sin(t*2)))
        k=ls(t,.9,3.0); a=math.radians(mix(-34,-43,k)); r=mix(2.7,6.0,k); cx=x+mix(.10,-1.35,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(.62,2.5,k)),(cx,0,mix(.36,.20,k)),mix(24,30,k),t=t,luce=1.75); lib+=[(x-j*.6,0,1.05) for j in range(-3,13)]; c=(x-1,0,0); E=[(q*.3,(v*q*.3-1.8,.72*math.sin(1.75*(v*q*.3-1.8)),.04),6,.7) for q in range(int(t/.3)+1) if t-q*.3<1.2]
    elif n=='stretta':
        ambiente('giungla'); t1=quando(n,'wraps')-.35; ts=quando(n,'squeezes')-.08; tf=quando(n,'stops')-.05
        if t<t1: b=.95*ls(t,.05,.42)+.04*math.sin(t*5); K['a']=ana.posa(0,boa_su(t+3,c=(-.25,.25,0),yaw=-.25,h=1.15,on=.05,bocca=b,verso=(1,0,.05))); q=K['a']['cima']+A(.18,0,-.04); a=math.radians(mix(-52,-34,u*3)); r=mix(2.7,2.3,ls(t,0,t1)); cam_(q+A(r*math.cos(a),r*math.sin(a),.10),q,25,t=t,luce=2.0,f=30); lib+=[(0,0,3.0)]
        else:
            s=t-t1; g=via_caimano(); st=ls(t,ts,ts+.35); pu=.5+.5*math.sin((t-ts)*7); vivo=1-ls(t,tf-.5,tf); p={**fermo_c(t),'bocca':.10+.45*st*vivo*pu+.12*(1-vivo),'testa':.18*st*vivo-.10*(1-vivo),'collo':.05*st,'codaamp':.10+.22*vivo*ls(s,.3,.8),'codav':7.,'piega':.10*vivo*math.sin(t*9),**FKZ(t,vivo)}; K['c']=cai.posa(0,p,(.10,.10,mix(.02,.27,ls(s,.2,.8))),yaw=0,sc=.92,giro=rx(.05*vivo*math.sin(t*10)))
            v=g['v']; sh=mix(g['s0'],g['s1'],ls(s,-.9,ts-t1+.1)); C=v.C(sh); C=stringi(C,A(0,.10,.52),.050*st*(.6+.4*pu*vivo),.355); K['a']=ana.posa(0,dict(t=t,C=C,dir=v.dir(sh)*(1-st*.6)+A(.9,-.45,.10)*st*.6,bocca=.0,lingua=lingua_(t,4)*(s>.8),torna=.0,fuori=(.10,.52,.355,-.55,.52))); k=ls(s,0,3.2); a=math.radians(mix(-72,-54,k)); r=mix(4.7,3.9,k); cam_((.42+r*math.cos(a),r*math.sin(a),mix(1.35,1.10,k)),(.42,0,mix(.46,.50,k)),29,t=t,luce=1.85,scossa=.012*st*pu*vivo+.03*urto(t,tf,8)); lib+=LIB(0)+[(0,0,2.6)]; fl=.35*max(0,1-(t-tf)/.1)*(t>tf)
    elif n=='kom':
        ambiente('riva'); v=VELK; x=v*t; K['k']=kom.posa(0,{**cammina_k(t),'bocca':.0,'lingua':lingua_(t,4.2)},(x-.5,0,0)); k=ls(t,.5,1.9); a=math.radians(mix(-22,-60,k)); r=mix(2.9,6.9,k); cx=x-.5+mix(1.0,-.06,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(.62,1.35,k)),(cx,0,mix(.50,.34,k)),mix(24,31,k),t=t,luce=1.8); fiume(T,y0=6.6,z0=-.10,nin=True,da=2.7); W.NIN.location=(0,1.2,0); lib+=LIB(x)+RIVE; c=(x,0,0); E=[(q*.24,(v*q*.24-.5+(.4 if q%2 else -.4),.3*(-1)**(q//2),.03),9,.8) for q in range(int(t/.24)+1) if t-q*.24<1.2]
    elif n=='ferro':
        ambiente('riva'); ti=quando(n,'iron')-.10; tv=quando(n,'venom')-.45; o=ls(t,.05,.60); b=(.16+.62*o+.03*math.sin(t*3.2)); K['k']=kom.posa(0,{**fermo_k(t*.6),'bocca':b,'testa':.30*o,'collo':.02,'testaz':-.08,'lingua':0},(0,0,0),sc=1.); g=ls(t,ti-.15,ti+.15); pu=.65+.35*math.sin((t-ti)*8); cc=kom.c.copy(); i=Dk.ferro; cc[i]=cc[i]*(1-g)+lin('#ff6a00')*(1.0+1.6*pu)*g; colora(kom.o[0],np.clip(cc,0,3.)); kom.sporco=True
        z_=K['k']['zanna']; bo=K['k']['bocca']; f0=(z_+bo)/2+A(-.26,0,.05); f1=z_+A(-.10,-.05,-.02); k=ls(t,ti-.6,ti+.1)*(1-ls(t,tv-.35,tv+.25)); a=math.radians(mix(mix(-22,-38,ls(t,0,1.2)),-52,k)); r=mix(mix(2.9,2.5,ls(t,0,1.)),1.35,k); q=f0*(1-k)+f1*k; cam_(q+A(r*math.cos(a),r*math.sin(a),mix(.12,-.04,k)),q,mix(27,24,k),t=t,luce=2.2,f=34,mano=mix(1,.4,k)); fiume(T,y0=7.4,z0=-.10,nin=False,da=3.0); lib+=[(0,0,3.8)]
        for w_ in range(6):
            for t0 in np.arange(tv+.09*w_,9,.60):
                e=t-t0; p0=(bo if w_%2 else z_)+A(-.05-.10*(w_//2),(-.04 if w_%3 else .05),(.01 if w_%2 else -.04))
                if 0<e<.28: G_.append((p0+A(0,0,-.02*e/.28),.036*e/.28))
                elif .28<=e<.95: G_.append((p0+A(.05*(e-.28),0,-.02-1.9*(e-.28)**2),.036))
    elif n=='scontro':
        sera(); ta=quando(n,'attacks')-.10; tb=quando(n,'bites')+.06; r1=max(0,t-tb); m=A(-.24,-.16,.22); sw=ls(r1,.05,.25); yaw=math.pi+.10
        pm={**fermo_k(t),'bocca':.30,'testa':-.12}; pm=china(pm,m[2]); L=m-rz(0)@A(*muso(pm,yaw)); L[2]=0; w=math.sin(t*15)*sw; e=ls(t,ta,tb-.02); lon=1.75*(1-e)+.30*(1-ls(t,0,ta))
        p=miscela({**fermo_k(t),'bocca':.10+.10*math.sin(t*3),'collo':-.10},{**cammina_k((t-ta)*2.6,1.1),'bocca':.72,'lingua':0,'testa':.12},ls(t,ta,ta+.25)); k=ls(t,tb-.16,tb); p=miscela(p,{**pm,'bocca':.30},k); p=miscela(p,{**p,**scuoti(t,.75),'bocca':.30,'dz':.02*math.sin(t*15)},sw); K['k']=kom.posa(0,p,L+A(lon,.18*lon,.16*zompo(t,tb-.42,tb)),yaw=yaw,sc=SK)
        ri=ls(r1,.0,.18); s0=boa_su(t+5,h=1.42,on=.09,av=.12-.42*ri,lato=.20*ri*math.sin(t*6),bocca=.55*ls(t,.2,.6)*(1-ls(t,ta-.2,ta))+.95*ri*(.8+.2*math.sin(t*9)),verso=(1,-.10,-.10+.30*ri)); C=s0['C'].copy(); q=np.exp(-((np.linalg.norm(C-m,axis=1))/.35)**2)*sw; C[:,0]+=(.07+.05*w)*q; C[:,1]+=.09*w*q; C[:,2]+=.07*abs(w)*q; s0['C']=C; K['a']=ana.posa(0,s0)
        k=ls(t,ta-.2,tb); a=math.radians(mix(-62,-52,k)+4*ls(r1,.2,2)); r=mix(6.4,5.1,k); cx=mix(.40,-.05,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(1.20,.95,k)),(cx,0,mix(.72,.60,k)),29,t=t,luce=1.75,scossa=.055*urto(t,tb)+.008*sw,f=36); fl=.6*max(0,1-r1/.09)*(r1>0); E=[(ta+.02,(1.6,.3,.05),30,1.5),(tb,tuple(m+A(.05,-.1,0)),80,1.9)]+[(tb+.25*j,(.5+.3*(j%3),-.25+.4*(j%2),.04),18,1.3) for j in range(1,8)]
        for j in range(2):
            e=r1-j*.09
            if 0<e<.45: an[j].append(anello(m+A(0,-.3,.05),(.15,-1,.1),.10+e*2.0,.052*(1-e/.45)+.004,44))
    elif n=='lotta':
        sera(); ts,tg,tw=lott(); p,L,yaw=drago_lotta(t)
        if t<ts: # e' ancora attaccato alle spire, poi molla
            m=A(-.24,-.16,.22); pm=china({**fermo_k(t),'bocca':.30,'testa':-.12},m[2]); y0=math.pi+.10; L0=m-A(*muso(pm,y0)); L0[2]=0; k=ls(t,ts-.10,ts+.0); p=miscela({**pm,**scuoti(t,.75),'bocca':.30},p,k); L=L0*(1-k)+L*k
        K['k']=kom.posa(0,p,L,yaw=yaw,sc=SK); pdk,ldk,yk=drago_lotta(max(ts,min(t,tg))); nk=punto(Dk,pdk,'collo',yk,SK)+ldk+A(0,-.10,.07); hp,hv=colpo_coda()
        s0=boa_su(t+5,h=1.45,on=.09,av=-.30+.25*ls(t,.2,.9)-.35*ls(t,ts-.50,ts-.2),bocca=.75,verso=(1,-.1,-.12)); w=math.sin(t*15)*ls(t,ts,ts+.15); s1=boa_tesa(t,nk,bocca=.80-.45*ls(t,ts-.05,ts+.05),alza=.34,dirz=-.25,onda=.04*(t>ts)); k=ls(t,ts-.20,ts)*(1-ls(t,tg+.05,tg+.55)); s=miscela(s0,s1,k)
        # si ritira e resta alzata: li' la prende la coda
        te=hp+A(.02,0,.02); s2=boa_su(t+5,h=float(te[2])+.03,on=.0,bocca=.45+.2*math.sin(t*5),verso=(1,-.25,-.02)); C=s2['C'].copy(); v_=s2['dir']/np.linalg.norm(s2['dir']); q=np.clip((np.arange(NC)-(NC-20))/19,0,1)**1.5; C+=q[:,None]*(te-v_*.20-C[-1]); s2['C']=C; s=miscela(s,s2,ls(t,tg+.15,tw-.45)); r2=max(0,t-tw); bo=(1-math.exp(-r2*11))*math.exp(-r2*.75)*(r2>0); C=s['C'].copy(); C+=q[:,None]*A(-.72,-.12,.85)*bo+q[:,None]*A(0,.10*math.sin(r2*14)*bo,0); s['C']=C; s['dir']=np.asarray(s['dir'])*(1-.9*bo)+A(-.25,-.55,.80)*bo; s['bocca']=max(s['bocca'],.95*bo); s['lingua']=0; K['a']=ana.posa(0,s)
        k=ls(t,tg,tw); a=math.radians(mix(-54,-64,k)); r=mix(5.1,6.1,k); cx=mix(.05,.02,k); cam_((cx+r*math.cos(a),r*math.sin(a),mix(.95,1.35,k)),(cx,0,mix(.60,.62,k)),29,t=t,luce=1.75,scossa=.055*urto(t,ts)+.075*urto(t,tw)+.008*(ts<t<tg),f=36); fl=.55*max(0,1-(t-ts)/.09)*(t>ts)+.8*max(0,1-r2/.10)*(r2>0); E=[(ts,tuple(nk),60,1.6),(tw,tuple(hp),55,2.0)]+[(tw-.62+.10*j,(1.35+.6*math.cos(j*.9),-.5*math.sin(j*.9),.05),24,1.4) for j in range(7)]
        for j in range(2):
            for t0,p0 in((ts,nk),(tw,hp)):
                e=t-t0-j*.09
                if 0<e<.45: an[j].append(anello(p0+A(0,-.25,0),(.15,-1,.1),.10+e*2.2,.054*(1-e/.45)+.004,44))
    elif n in('spire','vince'):
        sera((3.8,46.,12.5)); g=via_spire(); v=g['v']; s2=g['s2']; vinc=n=='vince'
        if not vinc: t1=quando(n,'once')+.05; t2=quando(n,'twice')+.05; tq=quando(n,'squeezes')-.05; A1=s2-2*math.pi*RE*1.12; sh=np.interp(t,[0,t1,t2,tq+.15,d],[A1-1.9,A1,A1+(s2-A1)*.60,s2-.02,s2]); st=ls(t,tq,tq+.3); forza=1.; tb=99.
        else: tb=quando(n,'anaconda')-.04; sh=mix(s2,v.L,ls(t,tb-.05,tb+.75)); st=1.; forza=1-ls(t,tb+.05,tb+.7); t1=t2=tq=-9
        pu=.5+.5*math.sin(t*8); li=ls(t,t1-.75,t1-.10) if not vinc else 1.; lim=1-forza; p0={**fermo_k(t),'bocca':.25+.1*math.sin(t*6),'collo':.05,'lingua':0}; pf={**fermo_k(t),**FKZ(t,forza),'bocca':.30+.45*forza*(.4+.6*pu),'collo':.22*forza-.55*lim,'testa':.25*forza-.30*lim,'colloz':.16*math.sin(t*9)*forza,'testaz':.10*math.sin(t*9+1)*forza,'codaamp':.10+.30*forza,'codav':8.,'piega':.10*forza*math.sin(t*8),'lingua':.9*lim,'coda':-.10*lim}; p=miscela(p0,pf,li); K['k']=kom.posa(0,p,(AX[0]-.02,AX[1],.27*li-.02*lim),yaw=0.,sc=SK,giro=rx(.06*math.sin(t*9)*forza*li))
        C=v.C(sh); C=stringi(C,AX,.045*st*(.5+.5*pu*forza)+.05*urto(t,tb,1.2)*(t>tb),RE); D_=v.dir(sh); vd=A(.85,-.75,-.12); kv=ls(t,tb+.25,tb+.8) if vinc else 0; D_=D_*(1-kv)+vd*kv; K['a']=ana.posa(0,dict(t=t,C=C,dir=D_,bocca=.95*ls(t,tb+.35,tb+.6)*(1-ls(t,tb+1.6,tb+2.0)) if vinc else 0.,lingua=(lingua_(t,4) if t>tb+2.1 or not vinc else 0),torna=0.,fuori=(AX[1],AX[2],RE,AX[0]-.75,AX[0]+.74),testaz=.08*math.sin(t*2.4)))
        if not vinc: k=ls(t,0,tq); a=math.radians(mix(-66,-56,k)); r=mix(5.6,4.6,k)-.4*ls(t,tq,d); cam_((.18+r*math.cos(a),r*math.sin(a),mix(1.35,1.10,k)),(.18,0,mix(.56,.60,k)),29,t=t,luce=1.8,scossa=.04*(urto(t,t1)+urto(t,t2)+urto(t,tq))+.010*st,f=34); E=[(q,(.0+x_,-.35,.08),45,1.7) for q,x_ in((t1,-.4),(t2,.1),(tq,.3))]+[(.25*j,(-.9+.2*(j%4),-.5,.04),14,1.) for j in range(14)]
        else: k=ls(t,tb-.02,tb+.9); a=math.radians(mix(-54,-62,k)); r=mix(4.2,4.9,k); cam_((.18+r*math.cos(a),r*math.sin(a),mix(1.05,1.15,k)),(.22,0,mix(.62,.84,k)),29,t=t,luce=1.85,scossa=.006*forza+.075*urto(t,tb),f=34); E=[(tb,(.1,-.35,.6),95,2.3),(tb+.05,(-.5,-.3,.1),60,2.0),(tb+.6,(.9,-.2,.05),40,1.4)]; fl=.85*max(0,1-(t-tb)/.10)*(t>tb)
        for j in range(2):
            for t0,x_ in(((t1,-.35),(t2,.10),(tq,.15)) if not vinc else((tb,.12),(tb+.30,.12))):
                e=t-t0-j*.10
                if 0<e<.5: an[j].append(anello(A(AX[0]+x_,AX[1]-.55,AX[2]),(.1,-1,.12),.30+e*(2.2 if vinc else 1.5),.054*(1-e/.5)+.004,44))
    elif n=='vero':
        ambiente('riva'); fiume(T,y0=6.6,z0=-.10,nin=True,da=2.7); lib+=LIB(0)+RIVE; W.NIN.location=(0,1.2,0); tb=quando(n,'babies')-.10; tn=quando(n,'male',1)-.2; ts=quando(n,'scientists')-.25
        K['k']=kom.posa(0,{**fermo_k(t),'collo':-.05-.30*ls(t,tb,tb+.6),'testa':-.10*ls(t,tb,tb+.6),'colloz':-.35,'testaz':-.25,'bocca':.04},(-.75,1.75,0),yaw=-.45,sc=.95); K['a']=ana.posa(0,boa_su(t+2,c=(.72,.55,0),yaw=-2.35,h=mix(1.10,.88,ls(t,tb,tb+.7)),on=.05,verso=(1,0,-.10-.25*ls(t,tb,tb+.6)),r1=.62))
        for i,(x,y) in enumerate(((-1.18,.35),(-.92,-.35),(-.52,.30),(-.30,-.45))): # uova che si schiudono
            t0=tb+.10+.17*i; e=t-t0; o=W.UOV[i]; o.hide_render=False; G=W.rec_['uov']; tr=.10*math.sin(t*26+i)*ls(t,t0-.7,t0)
            if e<0: cubi(o,G@rx(tr).T*1.0+A(x,y,.13),.0235)
            else: r_=np.random.default_rng(i); V_=G/np.linalg.norm(G,axis=1)[:,None]*r_.uniform(.5,1.5,len(G))[:,None]*1.2; q=G+A(x,y,.13)+V_*(1-math.exp(-4*e))/2.6+A(0,0,1)*(1.0*e-3.6*e*e); q[:,2]=np.maximum(q[:,2],.012); cubi(o,q,.0235*max(0,1-e/1.3))
            if e>0: z=ls(e,0,.22); v=.10; K[f'p{i}']=W.kob.posa(i,{**cammina_k(t*1.5+i*.4,.8),'bocca':.35*(math.sin(t*5+i*2)>.3)},(x+.05*e,y-.05*e-.0,.12*zompo(e,0,.4)),yaw=-1.55+.28*i+.2*math.sin(t+i),sc=.235*max(.05,z)); E.append((t0,(x,y,.14),16,1.2))
        for i in range(W.NCU): # serpentelli che escono dalle spire
            t0=tb+.05+.16*i; e=t-t0
            if e<=0: continue
            a0=-2.15+.27*i; pos=.70+.62*(1-math.exp(-e*1.1))*(1+.35*(i%2))+.03*e; ce=A(.72,.55,0); P=[(pos-s,.055*math.sin(s*9-t*7+i),.024+.05*max(0,1-s/.12)) for s in np.arange(1.0,-.001,-.05)]; R_=rz(a0); P=[ce+R_@A(*q) for q in P]; sc=.155; C=filo([(q)/sc for q in P]); e_=C[-1]-C[-5]; W.anb.posa(i,dict(t=t+i,C=C,dir=e_/np.linalg.norm(e_),lingua=lingua_(t+i,6)),(0,0,0),sc=sc*1.0)
        k=ls(t,tb-.6,ts); k2=ls(t,ts,ts+.8); a=math.radians(mix(-84,-92,k)+6*k2); r=mix(6.0,4.5,k)+.2*k2; cam_((-.12+r*math.cos(a),r*math.sin(a),mix(1.35,1.45,k)),(-.12,.2,mix(.62,.42,k)),mix(28,28,k),t=t,luce=1.85,f=34); c=(0,0,0)
    erba(T,togli=lib); polvere(E,t,T,c,tinta); W.VEL_.hide_render=not G_
    if G_: q=np.zeros((40,3)); z=np.zeros(40); G_=G_[:40]; q[:len(G_)]=[g[0] for g in G_]; z[:len(G_)]=[g[1] for g in G_]; cubi(W.VEL_,q,z)
    anelli(0,an[0][-3:]); anelli(1,an[1][-3:]); bpy.context.view_layer.update(); o={'flash':round(float(min(1,fl)),2)}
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
