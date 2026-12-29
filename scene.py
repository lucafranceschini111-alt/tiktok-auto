from mondo import *
import mondo as W
from scene_tempi import quando
X0=8.4*.45; S36=36
def luci(k=1.,q=None):
    """k = quanta luce ha l'acqua, q = quanta ne prendono gli animali"""
    q=k if q is None else q; n=W.S_.world.node_tree.nodes['forza']; n.inputs[3].default_value=2.3*q; n.inputs[4].default_value=k
    for m in W.MAT:
        e=m.node_tree.nodes.get('neb')
        if e: e.inputs[1].default_value=k
    bpy.data.objects['sole'].data.energy=4.3*q; bpy.data.objects['contro'].data.energy=3.0*q
def nuoto(t,hz): return 2*np.pi*hz*t
def pdir(a,b,k): v=np.array(a,float)*(1-k)+np.array(b,float)*k; return v/np.linalg.norm(v)
def presa(t,XC=1.45,forza=1.):
    """linee delle braccia avvolte attorno alla testa del capodoglio (dopo capo.posa)"""
    s=np.linspace(0,1,NB); L=np.zeros((10,NB,3)); N=np.zeros((10,NB,3)); FO=W.cal.f
    for j in range(10):
        ph=FO.phi[j]; sg=1. if math.cos(ph)>0 else -1.
        if j<8: xx=XC+math.sin(ph)*(.12+(1.15 if math.sin(ph)>0 else .95)*s**.75)+.05*np.sin(s*9+t*3+j)*s; ps=np.pi/2+sg*(.10+2.75*s**.95)+.05*np.sin(s*7-t*4+j*2)*s; fu=.085*(1-s)+.035+.40*(1-s)**7+.03*np.maximum(0,np.sin(t*7+j*1.7+s*5))*s
        else: xx=XC+.10+1.55*s; ps=np.pi/2+sg*(.10+4.9*s); fu=.05+.40*(1-s)**9
        p,n=testa_capo(np.clip(xx,.05,3.6),ps,fu); L[j]=p; N[j]=n
    q=W.capo.mappa(L); q2=W.capo.mappa(L+N*.1); n=q2-q; return q,n/np.linalg.norm(n,axis=2)[...,None]
def in_testa(XC=1.45,alto=.60):
    """dove sta il calamaro aggrappato: punto e direzione (nel mondo)"""
    p,_=testa_capo(np.array([XC]),np.array([np.pi/2]),0.); a=W.capo.mappa(p+[0,0,alto])[0]; b=W.capo.mappa(p+[-.10,0,-.2])[0]; return a,(b-a)/np.linalg.norm(b-a)
def giro_dir(av): return base(av)
def cerchi(L,i=0):
    """L: [(centro, verso, raggio, spessore)] max 5"""
    c=[];d=[]
    for q in L[-5:]: a,b=anello(i,*q,30); c.append(a); d.append(b)
    if c: a,b=np.concatenate(c),np.concatenate(d); return np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))])
_S=['chi','balena','sonar','calamaro','occhio','ventose','scontro','lotta','attacco','vince','vero','fine']
def meduse_di(n):
    """poche meduse, disposte in modo diverso a ogni scena; lo scontro ne ha una sola disposizione"""
    k='scontro' if n in('lotta','attacco') else 'chi' if n=='fine' else n; r=np.random.default_rng(40+_S.index(k)); L=[]
    for i in range(7): y=r.uniform(7,26); m=3.2+.30*(y+10); L.append(((r.uniform(.35,1.)*(-1)**i*m,y,r.uniform(-1,1)*m*1.25),r.uniform(.42,.85)*(1+.02*y)))
    return L
CIC=abissi.CICATRICI
def cam_giro(c,r,a,z,ang=36,**k): a=math.radians(a); camera((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z),c,ang,**k)
def scena(n,t,d,T):
    capo,cal=W.capo,W.cal; nascondi(); luci(); K={}; E=[]; G=[]; an=[None,None]; u=t/d; c=(0,0,0); fl=0; med=meduse_di(n); mx=0.
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; k=ls(tt,-3,3.4); K['w']=capo.posa(0,(-.55,1.3,4.55-.10*tt),(.36,-.34,-1),-.55,nuoto(T if n=='chi' else tt,.30),.55,bocca=.42+.10*math.sin(tt*1.6))
        K['c']=cal.posa(0,(.95,-.1,-1.75+.08*math.sin(tt*2)),(-.20,-.30,1),.2,t=tt+3,apri=1.0+.10*math.sin(tt*1.8),curva_=.75,tent=.42,apt=.55,onda=.30); camera((.3,-mix(13.6,12.6,k),-.2),(.25,0,.12),36,t=tt,f=3.,luce=1.7)
    elif n=='balena':
        x=1.1*t; K['w']=capo.posa(0,(x,0,0),(1,0,.02),.06*math.sin(t*1.3),nuoto(t,.33),.75,bocca=.10+.10*math.sin(t*1.4)); k=ls(t,.75,2.3); a=mix(-24,-88,k); r=mix(6.2,14.3,k); cx=mix(2.7,-.32,k); camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(-1.3,.7,k)),(x+cx,0,mix(.05,.1,k)),36,t=t,f=2.6,luce=1.7); c=(x,0,0); mx=x
    elif n=='sonar':
        tb=quando(n,'total')-.08
        if t<tb:
            K['w']=capo.posa(0,(0,0,0),(.62,-1,.03),.05*math.sin(t*2),nuoto(t,.3),.5,bocca=.05); p=K['w']['naso']; v=capo.M[:,0]; L=[]
            for j in range(7):
                e=(t-.12-j*.30)/1.0
                if 0<e<1: L.append((p+v*(.15+e*3.0),v,.35+e*2.3,.11*(1-e)+.01))
            an[1]=cerchi(L,1); q=.028*sum(math.exp(-max(0,t-.12-j*.30)*14)*(t>.12+j*.30) for j in range(7)); camera(p+np.array([.55,-6.6,-.9]),p+np.array([-.45,.6,.0]),36,t=t,f=3.,luce=1.7,scossa=q)
        else:
            s=t-tb; luci(.42,.55); K['w']=capo.posa(0,(-1.7,.6,4.35),(.42,-.10,-1),-.6,nuoto(t,.3),.4,bocca=.0); p=K['w']['naso']; sp=np.array([1.30,.0,-2.45]); v=sp-p; D=float(np.linalg.norm(v)); v/=D; vv=4.4; ar=.10+D/vv; eco=sum(math.exp(-((s-ar-j*.38-.1)/.20)**2) for j in range(4)); K['c']=cal.posa(0,sp,(-.5,-.3,.75),0,t=t,apri=.55,tent=.35,luce=.32*min(1,eco),onda=.25); L=[];L2=[]
            for j in range(5):
                q=(s-.10-j*.38)*vv
                if 0<q<D-.5: L.append((p+v*q,v+np.array([.1,-1.1,0]),.42+.26*q,.10))
                q=(s-ar-.1-j*.38)*vv
                if 0<q<D-.6: L2.append((sp-v*(q+.5),v+np.array([.1,-.95,0]),1.05-.06*q,.085))
            an[0]=cerchi(L,0); an[1]=cerchi(L2,1); camera((.2,-13.2,.2),(-.1,0,.35),36,t=t,f=3.,luce=.62)
    elif n=='calamaro':
        k=ls(t,.95,2.0); tm=quando(n,'two')-.1; e=ls(t,tm,tm+.5); av=pdir((.25,-1,-.12),(.18,-.22,-1),k); K['c']=cal.posa(0,(mix(.0,.05,k),0,mix(.1,1.35,k)+.10*math.sin(t*2.1)),av,.25*math.sin(t*.9),t=t,apri=mix(1.05,.55,k)+.12*math.sin(t*2.2),curva_=mix(1.0,.35,k),tent=mix(.25,.62,k)+.38*e,apt=mix(.5,.16,k)+.05*math.sin(t*2),onda=.30); r=mix(6.6,10.2,k); a=mix(-78,-98,u); cam_giro((0,0,mix(0,-.15,k)),r,a,mix(-.6,.2,k),t=t,f=2.8,luce=1.9)
    elif n=='occhio':
        tw=quando(n,'see')-.35; k=ls(t,tw-.5,tw+.5); K['c']=cal.posa(0,(0,0,0),(1,-.06,.10),.05*math.sin(t*1.7),t=t,apri=.42,tent=.55,onda=.20,puls=.7); p=K['c']['occhio']; q=ls(t,tw-.5,d+.3)**1.25; K['w']=capo.posa(0,(mix(7.0,2.7,q),mix(20,5.6,q),mix(5.6,2.05,q)),(-.80,-1,-.22),.12*math.sin(t),nuoto(t,.42),.7,bocca=.10+.40*ls(t,tw+.6,d)); r=mix(1.75,5.6,k); a=mix(-104,-84,ls(t,0,tw))-6*k; cam_giro((p[0]+mix(.02,.15,k),p[1],p[2]+mix(0,1.05,k)),r,a,mix(.12,.30,k),t=t*.5,f=mix(9,5.,k),luce=2.2,fuoco=r+.02)
    elif n=='ventose':
        k=ls(t,.6,d); g=np.array([[math.cos(q),-math.sin(q),0] for q in(-.62,)])[0]; yw=mix(-.95,-.55,k); cs,sn=math.cos(yw),math.sin(yw); R1=np.array([[cs,-sn,0],[sn,cs,0],[0,0,1]]); tl=mix(.70,.95,k); ct,st=math.cos(tl),math.sin(tl); R2=np.array([[1,0,0],[0,ct,-st],[0,st,ct]]); ventose(t,(0,0,0),R2@R1); r=mix(6.4,4.3,ls(t,.1,d)); camera((.2*math.sin(t*.7),-r,.55),(.05,0,.20),36,t=t*.6,f=7,luce=2.1); K['v']=dict(centro=(0,0,0))
    elif n in('scontro','lotta','attacco'):
        o=lotta_(n,t,d,T); K,E,G,an,c,fl,mx=o
    elif n=='vince':
        k=ls(t,0,1.9); K['w']=capo.posa(0,(mix(-3.2,-1.75,k),mix(8.5,2.6,k),mix(-3.0,.15,k)),(.66,-1,.10),-.18*(1-k),nuoto(t,.45),.6,bocca=.20+.10*math.sin(t*3),ali=-.25*math.sin(t*2)); m=capo.mappa([[X0-1.35,0,ZT-.05]],0)[0]; K['c']=cal.posa(0,m,capo.M@np.array([1,0,-.16]),0,t=t,apri=.75,curva_=1.0,tent=.45,apt=.45,onda=.34); da=np.array([.9,-7.6,-1.15]); camera(da,(.45,0,mix(-.4,.10,k)),36,t=t,fuoco=float(np.linalg.norm(da-K['w']['naso'])),f=4,luce=2.0)
    elif n=='vero':
        ts=quando(n,'only')-.18
        if t<ts:
            luci(.62,.8); K['s']=dict(luce=sommergibile(t,(.75-.12*t,-.6,-1.25+.10*math.sin(t*1.7)),math.pi+.22,.10+.16*math.sin(t*1.5),1.15,6.5)); x=mix(-9.5,4.2,t/ts); K['w']=capo.posa(0,(x,7.5,3.9+.25*math.sin(t*2)),(1,-.10,-.06),.35*math.sin(t*4),nuoto(t,.6),.9,piega=.25*math.sin(t*4.4),bocca=.25); a,b=in_testa(); K['c']=cal.posa(0,a,b,0,t=t,presa=presa(t),kp=1.); camera((0,-12.2,-.1),(-.15,0,.55),36,t=t,f=5,luce=1.05); fondo(-6.6)
        else:
            s=t-ts; q=quando(n,'scars')-ts-.12; k=ls(s,0,d-ts); K['w']=capo.posa(0,(0,0,0),(1,-.10,.02),.10+.05*math.sin(t*1.4),nuoto(t,.3),.35,bocca=.05); r=mix(6.6,4.9,k); a=mix(-70,-88,k); p=K['w']['testa']; cam_giro((p[0]+.10,p[1],p[2]-.38),r,a,.35,t=t*.7,f=4,luce=2.0); L=[]
            for j,(x,z,R) in enumerate(CIC):
                e=s-q-j*.16
                if e>0: v=capo.mappa([[X0-x/10,-.95,z/10]])[0]; L.append((v,capo.M[:,1],R/10*1.12+.45*math.exp(-e*5),.05+.012*math.sin(t*8+j)))
            an[1]=cerchi(L,1)
    bolle(E,t); schegge(G,t); meduse(T,[((p[0]+mx*.85,p[1],p[2]),R) for p,R in med]); neve(c if n!='ventose' else (0,0,0),T)
    for i in(0,1):
        if an[i] is not None: W.ANELLI[i].hide_render=False; cubi(W.ANELLI[i],*an[i])
        else: W.ANELLI[i].hide_render=True
    bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def scuoti(t,g=1.): return dict(rollio=g*(.34*math.sin(t*5.2)+.10*math.sin(t*9.1)),piega=g*.42*math.sin(t*4.3+.6),piegav=g*.16*math.sin(t*3.7))
def lotta_(n,t,d,T):
    capo,cal=W.capo,W.cal; K={}; E=[]; G=[]; an=[None,None]; fl=0; c=(0,0,0); sc=0
    if n=='scontro':
        ta=quando(n,'charges')-.05; tg=quando(n,'grabs')-.02; k=ls(t,ta-.25,tg)**1.5; g=ls(t,tg-.16,tg+.16); dopo=max(0,t-tg); xw=mix(-7.2,-3.35,k)-.35*(1-math.exp(-max(0,dopo)*6))*1.+.25*dopo+.35*min(t,ta); q=scuoti(t,ls(dopo,.05,.6))
        K['w']=capo.posa(0,(xw,0,mix(1.9,-.25,k)+.12*math.sin(t*1.5)*(1-k)),(1,-.10,mix(-.22,.02,k)),q['rollio'],nuoto(t,mix(.35,.8,k)),mix(.7,.9,k),piega=q['piega'],piegav=q['piegav'],bocca=.10+.35*ls(t,ta,tg-.1)*(1-g)); a,b=in_testa(); p0=np.array([1.75+.10*math.sin(t*2.),-.05,.95+.10*math.sin(t*2.6)]); lo=p0*(1-g)+a*g; av=pdir((-1,-.12,-.12),b,g); K['c']=cal.posa(0,lo,av,0,t=t*mix(1.,1.3,g),apri=.55+.65*ls(t,ta-.2,tg-.2),curva_=.55,tent=.30+.45*ls(t,ta,tg-.1),apt=.35,onda=.26,presa=presa(t),kp=np.clip(g*1.5-np.arange(10)*.05,0,1),pinne=1.4); h=K['w']['testa']
        k2=ls(t,tg-.1,tg+1.1); r=mix(11.8,9.0,k2); foc=np.array([mix(-.9,h[0]+.25,k2),0,mix(.45,.75,k2)]); an_=mix(-90,-72,k2); sc=.22*math.exp(-dopo*5)*(t>tg); fl=.55*math.exp(-dopo*9)*(t>tg); cam_giro(foc,r,an_,.25,t=T,f=3.2,luce=1.8,scossa=sc); E=[(tg-.02,(-.1,-.4,.4),80,2.4),(tg+.6,(h[0],-.7,.3),50,1.2),(tg+1.3,(h[0],-.7,.6),50,1.2)]; G=[(tg+.02,(h[0]+.4,-.6,.7),60,2.2)]
        if t>tg: e=dopo; an[1]=cerchi([((.35,-.7,.8),(0,1,.1),.4+e*5.5,.13*max(0,1-e*1.7))] if e<.58 else [],1)
        return K,E,G,an,(0,0,0),fl,0.
    if n=='lotta':
        ts=quando(n,'shakes')-.02; tl=ts+.50; ti=quando(n,'vanishes')+.12; g=1-ls(t,ts-.25,ts+.1); q=scuoti(t,g); sp=2*math.pi*ls(t,ts-.10,ts+.85); de=max(0,t-tl); st=stacco(tl) if t>=tl else None; K['w']=capo.posa(0,(-3.1+.10*math.sin(t*2)*g-.55*(1-math.exp(-de*2.2)),0,-.25),(1,-.10,.02),q['rollio']-sp,nuoto(t,.75),.8,piega=q['piega'],piegav=q['piegav'],bocca=.10+.10*abs(math.sin(t*3))); a,b=in_testa()
        if t<tl: K['c']=cal.posa(0,a,b,0,t=t*1.3,presa=presa(t),kp=1.,apri=.7,tent=.6,pinne=1.6)
        else:
            # staccato: vola via girando; il punto di partenza e' calcolato all'istante del distacco
            a0,b0,pr=st; f=1-math.exp(-de*2.3); lo=a0*(1-f)+np.array([2.55,.35,1.25])*f+np.array([0,0,.10*math.sin(de*3)])+np.array([.95,.55,0])*ls(t,ti+.15,ti+1.7); gi=pdir(b0,(-1,-.25,-.10),ls(de,.0,.75)); kp=1-ls(de,0,.28); K['c']=cal.posa(0,lo,gi,1.6*math.sin(min(de,1.2)*2.6),t=t*1.2,apri=.95-.35*ls(de,.5,1.2),curva_=.6,tent=.55,apt=.4,onda=.34,presa=pr,kp=kp,pinne=1.4)
        h=K['w']['testa']; k2=ls(t,ts-.1,ts+1.0); r=mix(7.4,11.6,k2); foc=np.array([mix(-.75,.25,k2),0,mix(.62,.55,k2)]); sc=.05*g+.22*math.exp(-abs(t-tl)*6)*(t>tl-.02); cam_giro(foc,r,mix(-44,-90,k2)+5*math.sin(t*.8)*(1-k2),mix(-.35,.2,k2),t=T,f=3.2,luce=1.85,scossa=sc); fl=.40*math.exp(-de*9)*(t>tl)
        for j in range(5): 
            tj=.12+j*.42
            if tj<ts-.1: G.append((tj,(-.9+.35*((j*7)%4),-.72,.15+.25*((j*5)%3)),26,1.3)); E.append((tj,(-.7,-.7,.4),26,.8))
        E+=[(tl-.3,(-1.,-.4,.6),70,2.2)]; G.append((tl,(-.6,-.5,.8),50,2.4)); e=t-ti
        if e>0: inchiostro(e,(2.35,-.35,1.15),1.9); E.append((ti,(2.3,-.5,1.1),60,1.8))
        if 0<de<.55: an[1]=cerchi([((-.7,-.8,.7),(0,1,.1),.4+de*5.5,.12*(1-de*1.75))],1)
        return K,E,G,an,(0,0,0),fl,0.
    # attacco: lo sente dentro la nuvola, passa attraverso e morde
    to=quando(n,'opens')-.10; tb=quando(n,'bites')-.02; k=ls(t,to-.05,tb)**1.7; de=max(0,t-tb); tq=quando(n,'hear')-.25; xw=mix(-3.65,2.15,k)+(1.05*(1-math.exp(-de*2.)))+.55*de; q=scuoti(t*1.25,ls(de,.10,.35)*(1-ls(de,1.3,2.0))); su=ls(de,1.2,2.6); p_=.0
    K['w']=capo.posa(0,(xw,0,mix(-.25,.62,k)+.8*su*de*.5),(1,-.10,.10*k+.35*su),q['rollio']*.8,nuoto(t,mix(.4,1.0,k)),.85,piega=q['piega']*.8,piegav=q['piegav'],bocca=.06+.80*ls(t,to,to+.45)*(1-ls(t,tb-.02,tb+.09))+.10*(t>tb))
    eco=0; L=[]; h=K['w']['naso']; v=np.array([1,0,.12]); 
    for j in range(5):
        e=(t-tq-j*.20)*5.2; eco+=math.exp(-((t-tq-j*.20-1.0)/.16)**2)
        if 0<e<6.4: L.append((h+v*(e+.1),v+np.array([0,-1.,.2]),.35+.24*e,.10*(1-e/7)))
    if t<tb: an[0]=cerchi(L,0)
    f=ls(t,.1,tb); pf=np.array([mix(3.50,6.35,f),mix(.90,0,ls(t,.4,tb-.1)),mix(1.25,.35,f)+.10*math.sin(t*4)]); m=capo.mappa([[X0-.55,0,ZT-.06]])[0]; g=ls(t,tb-.12,tb+.03); lo=pf*(1-g)+m*g; av=pdir((-1,-.15,.05),capo.M@np.array([-1,0,-.05]),g); K['c']=cal.posa(0,lo,av,0,t=t*1.6,apri=mix(.22,1.25,g),curva_=mix(.2,.9,g),tent=mix(.7,.45,g),apt=mix(.10,1.0,g),onda=mix(.16,.40,g),luce=.34*min(1,eco)*(t<tb),puls=2.,pinne=2.*(1-ls(de,1.5,2.4))+.3)
    inchiostro(t+INK0,(2.35,.1,1.15),1.9*(1+.25*k)); sc=.24*math.exp(-de*5)*(t>tb)+.04*(0<de<1.4); fl=.75*math.exp(-de*9)*(t>tb); k2=ls(t,to-.1,tb+.1); foc=np.array([mix(.25,h[0]-.35 if t>tb else mix(.25,5.2,k),k2),0,mix(.55,.45,k2)+.35*su*de*.5]); cam_giro(foc,mix(11.6,9.4,k2)+1.6*su,mix(-90,-72,k2),mix(.2,-.1,k2),t=T,f=3.2,luce=1.85,scossa=sc)
    E=[(tb-.03,tuple(m),110,2.8),(tb+.5,tuple(m),50,1.3),(tb+1.0,tuple(m),50,1.3)]; G=[(tb,(6.2,-.4,.3),80,2.6),(tb+.45,(6.6,-.4,.4),40,1.8)]
    if 0<de<.6: an[1]=cerchi([((6.1,-.8,.3),(.3,1,.1),.4+de*6,.15*(1-de*1.6)),((6.1,-.8,.3),(.3,1,.1),.2+de*3.6,.10*(1-de*1.6))],1)
    return K,E,G,an,(xw,0,0),fl,xw*.4
_L=next(q for q in J if q['n']=='lotta'); INK0=_L['b']-_L['a']-quando('lotta','vanishes')-.12
_ST={}
def stacco(tl):
    """posizione della presa all'istante tl (ricalcolata, sempre uguale per ogni pezzo)"""
    if tl not in _ST:
        ts=tl-.50; g=1-ls(tl,ts-.25,ts+.1); q=scuoti(tl,g); sp=2*math.pi*ls(tl,ts-.10,ts+.85); W.capo.posa(0,(-3.1+.10*math.sin(tl*2)*g,0,-.25),(1,-.10,.02),q['rollio']-sp,nuoto(tl,.75),.8,piega=q['piega'],piegav=q['piegav'],bocca=.10+.10*abs(math.sin(tl*3))); a,b=in_testa(); _ST[tl]=(a,b,presa(tl)); return _ST[tl]
    return _ST[tl]
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__': # scene nomi.. larghezza cartella frazioni
    nomi=sys.argv[1].split(','); w=int(sys.argv[2]); out=sys.argv[3]; fr=[float(x) for x in sys.argv[4].split(',')]; prepara(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 6,2)
    for q in J:
        if q['n'] in nomi:
            for f in fr: T=q['a']+f*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(f*1000):03d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],f,flush=True)
