from mondo import *
import mondo as W
from scene_tempi import quando
def nuoto(t,hz): return 2*np.pi*hz*t
def pdir(a,b,k): v=np.array(a,float)*(1-k)+np.array(b,float)*k; return v/np.linalg.norm(v)
def mx(a,b,k): return np.array(a,float)*(1-k)+np.array(b,float)*k
def su_giu(t,a,b,c,d): return ls(t,a,b)*(1-ls(t,c,d))
def colpo_(t,t0,v): return math.exp(-(t-t0)*v) if t>t0 else 0.
def cerchi(L,i=0):
    c=[];d=[]
    for q in L[-5:]: a,b=anello(i,*q,30); c.append(a); d.append(b)
    if c: a,b=np.concatenate(c),np.concatenate(d); return np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))])
def cam_giro(c,r,a,z,ang=36,**k): a=math.radians(a); camera((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z),c,ang,**k)
def onda_colpo(p,e,g=1.): return [(tuple(p),(.15,1,.1),.35+e*5.0*g,.13*(1-e*1.7)),(tuple(p),(.15,1,.1),.18+e*3.0*g,.08*(1-e*1.7))] if 0<e<.56 else []
TERRA=-3.37
_a={q['n']:q['a'] for q in J}; _d={q['n']:q['b']-q['a'] for q in J}
TG=quando('scontro','grab')+.12; TS=quando('scontro','slide')+.02; TA=quando('scontro','armor')+.02
P0=int(round((_a['scontro']+TG)*FPS))-12      # primo fotogramma del video: 12 fotogrammi prima della presa
def scena(n,t,d,T):
    dk,sc=W.dunk_,W.scor; nascondi(); W.SUP.hide_render=False; W.FONDO.hide_render=False; K={}; E=[]; G=[]; SA=[]; an=None; c=(0,0,0); fl=0; ris=None
    if n=='fine':  # stessa scena dello scontro, tempo all'indietro: l'ultimo fotogramma scorre nel primo
        T=P0/FPS-(d-t); t=T-_a['scontro']; n='scontro'
    W.tempo(T)
    if n=='chi':
        k=ls(t,-1,3.4); K['d']=dk.posa(0,(-.35,.5,1.9),(1,-.62,-.06),.08+.05*math.sin(t*1.6),nuoto(t,.7),.9,bocca=.42+.16*math.sin(t*2.3)); K['s']=sc.posa((.75,-.3,-1.45),(-1,-.50,.10),rollio=-.95+.05*math.sin(t*1.8),fase=nuoto(t,1.),amp=1,apri=.42+.08*math.sin(t*2),chela=(.5+.25*math.sin(t*4.2),.5+.25*math.sin(t*4.2+1.5)),codav=.45+.15*math.sin(t*2.2),sc=1.0); camera((.1,-mix(11.9,11.1,k),.1),(.05,0,-.05),36,t=t,f=2.6,luce=2.0)
    elif n=='squadra':
        ta=quando(n,'dunk')-.06; tb=quando(n,'scorpion')-.06; sa=su_giu(t,ta-.18,ta,ta+.10,ta+.24); sb=su_giu(t,tb-.14,tb,tb+.16,tb+.30); K['d']=dk.posa(0,(-.45+.35*ls(t,ta-.2,ta+.2),.5,1.9),(1,-.62,-.06),.08*math.sin(t*1.5),nuoto(t+3.42,.7),.9,bocca=.20+.85*sa+.05*math.sin(t*3)); K['s']=sc.posa((.85-.35*ls(t,tb-.2,tb+.2),-.3,-1.45),(-1,-.50,.10),rollio=-.95,fase=nuoto(t+3.42,1.),apri=.42+.30*sb,chela=.25+.55*sb+.10*math.sin(t*5),codav=.45+.5*sb); camera((.1,-11.0+.1*t,.1),(.05,0,-.05),36,t=t,f=2.6,luce=2.0)
    elif n=='dunk':
        ta=quando(n,'teeth')-.1; tb=quando(n,'blades')-.05; te=quando(n,'bone')+.06; x=1.0*t; k=ls(t,.35,1.55); b=.10+.10*math.sin(t*3)*(1-k)+.95*ls(t,ta-.1,ta+.25); b=b*(1-ls(t,te-.05,te))+.06*ls(t,te-.05,te); K['d']=dk.posa(0,(x,0,0),(1,0,.02),.05*math.sin(t*1.5),nuoto(t,.8),.95,bocca=b); a=mix(-96,-38,k); r=mix(10.6,5.3,k)-.7*ls(t,tb,te); cx=mix(.1,1.75,k); foc=(x+cx,0,mix(-.1,-.35,k)); cam_giro(foc,r,a,mix(.3,-.15,k),t=t,f=mix(2.4,3.6,k),luce=2.2,scossa=.10*colpo_(t,te,7)); c=foc; pesci(t,(x*.4+5.5,4.2,1.9),(-1,.1,0),(4,2,1.4),vel=.6); p=K['d']['bocca']; E=[(te-.03,tuple(p),40,1.6)]; fl=.25*colpo_(t,te,10)
    elif n=='scorp':
        ta=quando(n,'longer')-.1; tb=quando(n,'eighteen')-.35; te=quando(n,'claws')+.10; x=-.9*t; k=ls(t,tb-.15,tb+.55); q=ls(t,tb,tb+.4); z=.5*math.exp(-((t-te)/.06)**2)
        cl=.25+.12*math.sin(t*5); cl=cl*(1-q)+(.85*(1-ls(t,te-.06,te))+.06)*q
        K['s']=sc.posa((x,0,0),(-1,mix(-.05,-.42,k),0),rollio=mix(-1.12,-.62,k)+.04*math.sin(t*2),fase=nuoto(t,1.3),amp=1.,apri=mix(.25,.40,k),chela=cl,codav=.15+.1*math.sin(t*2)+.4*k); foc=mx((x-.15,0,0),np.mean([K['s']['presas'],K['s']['presad']],0)+[.35,0,-.1],k); cam_giro(foc,mix(11.6,6.4,k),mix(-90,-112,k),mix(.3,.7,k),t=t,f=mix(2.4,3.6,k),luce=2.2,scossa=.10*colpo_(t,te,7)); c=tuple(foc); E=[(te-.02,tuple(K['s']['presas']),22,1.2),(te-.02,tuple(K['s']['presad']),22,1.2)]; fl=.25*colpo_(t,te,10)
    elif n in('scontro','lotta','presa','vince'): K,E,G,SA,an,c,fl,ris=lotta_(n,t,d,T)
    bolle(E,t); schegge(G,t); sabbia(SA,t); neve(c,T)
    if ris: risucchio(*ris)
    if an is not None: W.ANELLI[1].hide_render=False; cubi(W.ANELLI[1],*an)
    bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
PRE=('presas','presad')
def _scontro(t,T,scrivi=True):
    """carica, chele che si chiudono sul muso, e scivolano via dalla corazza. Vale anche per tempi negativi"""
    dk,sc=W.dunk_,W.scor; s=max(0.,TG-t); g=ls(t,TG-.03,TG+.10); sl=ls(t,TS,TA+.10); tira=g*(1-ls(t,TS,TS+.5)); h=colpo_(t,TG,3.2); via=max(0,t-TA)
    off=.72*s+.27*s**1.6; D=np.array([-2.35-off+.55*(1-math.exp(-max(0,t-TG)*1.3)),.0+.5*ls(s,.5,2.5),.35+.42*off**.9-.10*math.sin(max(0,t-TG)*3)]); avd=pdir((1,-.16,-.10),(1,-.22,-.30),ls(s,0,1.5)); w=7.2
    kd=dict(rollio=.10*math.sin(T*1.7)*(1-tira)+tira*.34*math.sin((t-TG)*w),fase=nuoto(T,1.1),amp=.95,piega=tira*.35*math.sin((t-TG)*w+.5),testa=tira*.30*math.sin((t-TG)*w),bocca=.20+.38*ls(s,1.2,.25)*(1-g)+.10*tira*abs(math.sin(t*6))+.55*ls(t,TS+.3,TA+.2))
    KD=dk.posa(0,D,avd,scrivi=scrivi,**kd); i=mix(8.5,-9.0,sl**1.5); pr=dk.mappa([[dk.x0-i*.1,0,.10]])[0]+np.array([.9*(1-math.exp(-via*2)),0,-.35*sl])
    avs=pdir((-1,-.12,.10),(-1,-.20,.34),ls(s,0,1.5)); ks=dict(rollio=-1.22-.16*tira*math.sin((t-TG)*w),fase=nuoto(T,1.7),amp=.9+.5*tira,apri=(.95*ls(s,1.6,.4)+.28*(1-ls(s,1.6,.4)))*(1-g)+(.50-.14*sl)*g,chela=.72*(1-g)*ls(s,1.3,.35)+.25*(1-ls(s,1.3,.35))+.20*g*(1-sl)+.05*sl,codav=.25+.35*tira*math.sin((t-TG)*w+1)+.5*h,lungo=2.5*ls(s,.5,0)*(1-sl),piegav=.25*h)
    LO=pr-np.mean([sc.posa((0,0,0),avs,scrivi=False,**ks)[q] for q in PRE],0); LO=LO+np.array([2*off*.55,.2*off,-.62*off**.9]); KS=sc.posa(LO,avs,scrivi=scrivi,**ks); return KD,KS,D,avd,LO,avs,kd,ks
def lotta_(n,t,d,T):
    dk,sc=W.dunk_,W.scor; K={}; E=[]; G=[]; SA=[]; L=[]; fl=0; ris=None
    if n=='scontro':
        K['d'],K['s'],D,_,LO,_,_,_=_scontro(t,T); s=max(0.,TG-t); de=t-TG; p=np.mean([K['s'][q] for q in PRE],0); k=ls(t,TG-.3,TG+.5); k2=ls(t,TS,_d[n]); foc=np.array([mix(.10,.35,k)+.35*k2,0,mix(-.15,-.1,k)]); r=mix(10.4+1.15*min(s,2.5),9.2,k)+1.3*k2; cam_giro(foc,r,-90+10*k-6*k2,mix(.35,.0,k),t=T,f=2.6,luce=2.1,scossa=.24*colpo_(t,TG,5)+.04*(0<de<1.2)); fl=.6*colpo_(t,TG,9)
        if de>-.1: E=[(TG-.03,tuple(p),90,2.3)]+[(TS+.1*j,tuple(p),14,1.) for j in range(6)]; G=[(TG,tuple(p+[0,-.5,.5]),36,1.9)]+[(TS+.05+.15*j,tuple(p+[0,-.5,.35*(-1)**j]),14,1.7) for j in range(6)]; L=onda_colpo(p+[0,-.9,0],de)
    elif n=='lotta':
        ti=quando(n,'into')-.05; tt=quando(n,'seabed')+.10; tf=quando(n,'flips')-.05; tw=quando(n,'tail')+.06; kd0,ks0,D0,avd0,LO0,avs0,pd,ps=_scontro(_d['scontro'],_a['lotta'],False)
        # lo scorpione: spinto giu', sbatte sul fondo, si ribalta, e frusta con la coda
        k=ls(t,-.05,ti)**1.8; g=max(0.,t-ti); kt=ls(t,ti,tt)**1.25; b=max(0.,t-tt); kf=ls(t,tf-.12,tf+.75); av1=np.array([-.95,-.22,.10]); S0=mx(LO0,(1.05,0,-.75),ls(t,-.1,ti)); ST=np.array([1.15,-.1,TERRA+.34]); S1=mx(S0,ST,kt)+np.array([0,0,.22*abs(math.sin(min(b,1.)*7))*math.exp(-b*4)])
        avw=np.array([.93,-.28,.10]); Pw=np.array([-.75,-.55,-.70]); ksw=dict(rollio=.95,fase=nuoto(T,1.7),amp=.4,apri=.40,chela=.4); S2=Pw-sc.posa((0,0,0),avw,scrivi=False,codal=0.,codav=.15,**ksw)['coda']
        f=kf; gi=math.pi*f; avs=pdir(avs0,av1,ls(t,0,ti)) if f==0 else np.array([-math.cos(gi),-.22-.05*f-.75*math.sin(gi),.10]); S=mx(S1,S2,f)+np.array([0,0,.9*math.sin(math.pi*f)]); rol=mix(mix(ps['rollio'],-.80,ls(t,0,ti)),-.55,kt); rol=mix(rol,.95,f)+2*math.pi*f
        cw=ls(t,tw-.75,tw-.20); cs=ls(t,tw-.18,tw+.02); cod=1.25*cw*(1-cs)-1.1*cs*math.exp(-max(0,t-tw)*1.6)*ls(t,tw-.02,tw+.16); 
        rec=max(0.,t-tw); K['s']=sc.posa(S+np.array([.5,0,.15])*(1-math.exp(-rec*2)),avs,rollio=rol,fase=nuoto(T,1.7),amp=1-.6*cw,apri=mix(.45,.40,f)+.35*colpo_(t,ti,3)+.3*colpo_(t,tt,4),chela=.5,codav=.25+.55*colpo_(t,ti,2.5)-.1*f,codal=-cod,piegav=-.5*colpo_(t,ti,4)-.5*colpo_(t,tt,5),zampe=1+2*(g>0)*(1-f),remi=1.)
        # dunk: testata dall'alto, accompagna fino al fondo, risale, prende la codata sulla guancia
        giu=np.array([.80,-.16,-.60]); c_=S1+np.array([-.12,0,.42]); D1=c_-dk.posa(0,(0,0,0),giu,scrivi=False,bocca=.05)['naso']; D=mx(D0,D1,k); avd=pdir(avd0,giu,ls(t,-.05,ti*.8)); r1=ls(t,tt+.05,tf+.85); P2=Pw-dk.posa(0,(0,0,0),(1,-.20,-.12),scrivi=False,bocca=.25,rollio=0)['guancia']; D=mx(D,P2+[0,0,.0],r1); avd=pdir(avd,(1,-.20,-.12),r1); m=(1-math.exp(-rec*3.5)); D=D+np.array([-.85,.35,.45])*m; avd=pdir(avd,(.80,.25,.62),m*math.exp(-rec*.9)*.9)
        K['d']=dk.posa(0,D,avd,rollio=.35*math.sin(math.pi*ls(t,0,ti))-.55*m*math.exp(-rec*1.0),fase=nuoto(T,1.3),amp=.9,bocca=.55*(1-k)*(1-r1)+.05+.22*r1+.5*m*math.exp(-rec*1.2),testa=.5*colpo_(t,tw,2.2)*min(1,rec*12)); 
        k1=ls(t,0,ti); k2=ls(t,ti,tt+.1); k3=ls(t,tf,tw-.3); foc=mx(mx((.55,0,-.1),(.15,0,-.75),k1),(.05,0,-1.75),k2); foc=mx(foc,(.20,0,-.95),k3); cam_giro(foc,mix(mix(10.4,10.0,k1),10.6,k3),mix(-86,-96,k2)+10*k3,mix(mix(.0,.9,k2),.3,k3),t=T,f=2.6,luce=2.1,scossa=.22*colpo_(t,ti,6)+.34*colpo_(t,tt,5)+.30*colpo_(t,tw,5)); fl=.45*colpo_(t,ti,9)+.5*colpo_(t,tt,9)+.6*colpo_(t,tw,9)
        h1=np.array([.95,-.3,-.4]); h2=ST+[0,0,-.25]; E=[(ti-.03,tuple(h1),60,2.2),(tt,tuple(h2),60,1.6),(tw-.03,tuple(Pw),100,2.6)]; G=[(ti,tuple(h1),46,2.1),(tw,tuple(Pw),46,2.3)]; SA=[(tt-.02,tuple(h2+[-.6,0,0]),150,2.6,(-.5,0,.5)),(tt-.02,tuple(h2+[.7,-.3,0]),150,2.6,(.5,-.2,.5)),(tf+.05,tuple(h2),90,1.8,(0,0,.6))]; L=onda_colpo(h1+[0,-.8,0],t-ti)+onda_colpo(h2+[0,-1.0,.3],t-tt,1.1)+onda_colpo(Pw+[0,-.6,0],t-tw)
    elif n=='presa':
        # dunk sale quasi in verticale, lo scorpione gli si attacca alla coda senza corazza
        tg=quando(n,'weak')+.16; td=quando(n,'dig')+.10; s=max(0.,tg-t); g=ls(t,tg-.03,tg+.08); dig=ls(t,td-.04,td+.05); de=max(0,t-tg); w=6.4; sh=g*(.55+.45*dig)
        avd=pdir((.62,-.30,.66),(.42,-.34,.86),ls(t,tg,tg+1.2)); D=np.array([.55+.10*de,0,1.95+.22*t+.10*math.sin(t*2)]); kd=dict(rollio=.72+.30*sh*math.sin(de*w),fase=nuoto(T,1.2),amp=.8-.3*g,piega=.10*math.sin(t*2)+sh*.42*math.sin(de*w*.8),codaf=sh*.20*math.sin(de*w),testa=-sh*.35*math.sin(de*w*.8+1),bocca=.18+.55*colpo_(t,tg,1.6)+.75*colpo_(t,td,1.3)+.10*sh*abs(math.sin(de*5)))
        K['d']=dk.posa(0,D,avd,**kd); pr=dk.mappa([[dk.x0-4.75,0,.03]])[0]; avs=pdir((.35,-.25,.9),(.30,-.28,.92),g); ks=dict(rollio=2.15+.14*sh*math.sin(de*w+1),fase=nuoto(T,1.8),amp=1.2,apri=.62*(1-g)*ls(s,.9,.25)+.25*(1-ls(s,.9,.25))+(.215-.045*dig)*g,chela=.70*(1-g)+.22*g-.10*dig,codav=-.35-.35*sh*math.sin(de*w+2),codal=.3*sh*math.sin(de*w*.7),piegav=.3*colpo_(t,tg,3)+.35*colpo_(t,td,3),lungo=2.*ls(s,.4,0))
        q=sc.posa((0,0,0),avs,scrivi=False,**ks); LO=pr-np.mean([q[x] for x in PRE],0)+np.array([1.7,-.2,-.75])*(s*1.0+.5*s*s); K['s']=sc.posa(LO,avs,**ks)
        foc=np.array([.05,0,mix(.75,.85,ls(t,tg,d))+.22*t]); cam_giro(foc,mix(12.2,11.6,ls(t,0,tg))-.6*ls(t,td-.5,td),mix(-94,-80,ls(t,0,d)),mix(.6,.0,ls(t,0,d)),t=T,f=2.6,luce=2.1,scossa=.22*colpo_(t,tg,5)+.28*colpo_(t,td,5)+.03*g); fl=.5*colpo_(t,tg,9)+.55*colpo_(t,td,9); p=pr+[0,-.3,0]; E=[(tg-.03,tuple(p),70,2.2),(td-.03,tuple(p),80,2.4)]+[(tg+.4+.4*j,tuple(p),16,1.1) for j in range(4)]; G=[(tg,tuple(p),30,1.7),(td,tuple(p),40,2.)]; L=onda_colpo(p+[0,-.6,0],t-tg)+onda_colpo(p+[0,-.6,0],t-td)
    elif n=='vince':
        # faccia a faccia, bocca aperta in un lampo, risucchio, morso
        to=quando(n,'opens')-.02; tc=quando(n,'crunch')+.08; tn=quando(n,'dunkle')-.02; ap=ls(t,to-.02,to+.02); ch=ls(t,tc-.07,tc); de=max(0,t-tc); cal=math.exp(-de*.9); w=8.2; sh=(de>0)*min(1,de*6)*cal; tir=ls(t,to+.55,tc)
        avd=pdir((1,-.34,-.16),(1,-.24,-.05),ls(t,to,tc)); P=np.array([-3.0+.18*math.sin(t*1.3)+.35*ls(t,to,to+.3)+.25*ls(t,tc-.25,tc),0,.45+.06*math.sin(t*1.9)]); P=P+np.array([.15,0,.35])*ls(de,.5,1.6)
        kd=dict(rollio=.05*math.sin(t*2)+.45*sh*math.sin(de*w),fase=nuoto(T,.9),amp=.7,piega=.35*sh*math.sin(de*w+.4),testa=.40*sh*math.sin(de*w),bocca=.06+1.12*ap*(1-ch)+.27*ch+.03*ap*(1-ch)*math.sin(t*31)); K['d']=dk.posa(0,P,avd,**kd); pm=dk.mappa([[dk.x0-.62,0,-.235]])[0]; bo=dk.mappa([[dk.x0-.35,0,-.45]])[0]
        # scorpione: minaccia, si gira per scappare, viene tirato indietro
        gi=ls(t,to+.08,to+1.05)*math.pi; f=gi/math.pi; avs=np.array([-math.cos(gi),-.30-.45*math.sin(gi),mix(.14,-.10,f)]); avs=pdir(avs,(dk.M@np.array([.93,-.34,-.14])) if de>0 else np.array([.93,-.34,-.14]),f); lotta=f*(1-ch); ks=dict(rollio=mix(-1.0,.95,f)+.10*lotta*math.sin(t*11),fase=nuoto(T,1.2+1.6*0),amp=.6+.9*lotta-.5*ch,remi=(1+.6*lotta)*(1-.85*ls(de,0,.4)),zampe=(1+1.6*lotta)*(1-.8*ls(de,0,.4)),apri=(.48+.10*math.sin(t*3))*(1-f)+(.38+.20*math.sin(t*6)*lotta)*f,chela=.45+.30*math.sin(t*7)*(1-ch),codav=.45*(1-f)+.10*f,codal=.28*lotta*math.sin(t*8)+.5*sh*math.sin(de*w-.9),piega=-.35*sh*math.sin(de*w-.6),piegav=-.35*ls(de,.3,1.4)+.4*colpo_(t,tc,4))
        fac=np.array([2.95+.08*math.sin(t*2),-.1,-.55+.06*math.sin(t*2.4)]); fug=np.array([3.55,-.1,-.75]); L0=sc.posa((0,0,0),avs,scrivi=False,**ks)
        # punto del corpo che finisce tra le lame: segmento dietro
        mor=pm-(L0['centro']*.25+L0['codina']*.75); tug=.16*math.sin(t*5.2)*lotta*(1-tir); S=mx(mx(fac,fug,f),mor,tir**1.6*(1 if f>0 else 0))+np.array([tug,0,0]); K['s']=sc.posa(S,avs,**ks)
        k1=ls(t,to-.35,to+.10); k2=ls(t,to+.4,tc-.4); k3=ls(t,tc-.1,tc+.5); foc=mx(mx((.10,0,-.05),(-.25,0,.0),k1),(.35,0,-.15),k2); foc=mx(foc,(-.15,0,.0),k3); cam_giro(foc,mix(mix(mix(10.6,7.9,k1),9.7,k2),9.9,k3)+.5*ls(t,tn,d),mix(-90,-72,k1)-14*k2+4*k3,mix(.3,-.25,k1)+.3*k2,t=T,f=2.6,luce=2.1,scossa=.12*colpo_(t,to,5)+.03*lotta+.34*colpo_(t,tc,4.5)); fl=.35*colpo_(t,to,10)+.75*colpo_(t,tc,8)
        if to<t<tc+.1: ris=(t,bo,K['d']['naso']-K['d']['centro'],ls(t,to,to+.12)*(1-ls(t,tc-.05,tc+.1)))
        pp=np.array(pm)+[0,-.35,0]; E=[(tc-.03,tuple(pp),130,2.9),(tc+.5,tuple(pp),40,1.5),(tc+1.0,tuple(pp),40,1.5)]; G=[(tc,tuple(pp),90,2.8),(tc+.35,tuple(pp),40,2.),(tc+.75,tuple(pp),40,1.8)]; L=onda_colpo(bo+[0,-.6,0],t-to)+onda_colpo(pp+[0,-.6,0],t-tc,1.25)
    return K,E,G,SA,(cerchi(L) if L else None),tuple(W.CAM.location) if 0 else (0,0,0),fl,ris
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
