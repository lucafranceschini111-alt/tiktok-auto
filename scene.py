from mondo import *
import mondo as W
from scene_tempi import quando
SX=1.10 # il mosasauro un filo piu' grande
def nuoto(t,hz): return 2*np.pi*hz*t
def pdir(a,b,k): v=np.array(a,float)*(1-k)+np.array(b,float)*k; return v/np.linalg.norm(v)
def cerchi(L,i=0):
    c=[];d=[]
    for q in L[-5:]: a,b=anello(i,*q,30); c.append(a); d.append(b)
    if c: a,b=np.concatenate(c),np.concatenate(d); return np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))])
def cam_giro(c,r,a,z,ang=36,**k): a=math.radians(a); camera((c[0]+r*math.cos(a),c[1]+r*math.sin(a),c[2]+z),c,ang,**k)
def onda_colpo(p,e,g=1.): return [(tuple(p),(.15,1,.1),.4+e*5.8*g,.14*(1-e*1.7)),(tuple(p),(.15,1,.1),.2+e*3.4*g,.09*(1-e*1.7))] if 0<e<.56 else []
def scena(n,t,d,T):
    mega,mosa=W.mega,W.mosa; nascondi(); W.SUP.hide_render=False; W.FONDO.hide_render=False; W.tempo(T); K={}; E=[]; G=[]; an=[None,None]; u=t/d; c=(0,0,0); fl=0
    if n=='chi':
        k=ls(t,-1,3.4); K['w']=mega.posa(0,(-.15,.6,2.25-.05*t),(1,-.95,-.12),.10+.05*math.sin(t*1.6),nuoto(t,.55),.8,bocca=.42+.14*math.sin(t*2.1)); K['c']=mosa.posa(0,(.15,-.4,-2.05+.05*t),(-1,-.95,.12),-.10,nuoto(t,.8)+1,.9,bocca=.55+.15*math.sin(t*2.4+1),sc=SX); camera((.2,-mix(11.9,11.0,k),-.3),(.05,0,.05),36,t=t,f=2.6,luce=2.2)
    elif n=='squadra':
        ta=quando(n,'shark')-.10; tb=quando(n,'lizard')-.10; sa=ls(t,ta-.25,ta)*(1-ls(t,ta+.10,ta+.24)); sb=ls(t,tb-.25,tb)*(1-ls(t,tb+.10,tb+.24)); K['w']=mega.posa(0,(-3.05+.35*ls(t,ta-.2,ta+.2)+.12*t,.9,1.75),(1,-.42,-.12),.10*math.sin(t*1.5),nuoto(t,.6),.6,bocca=.16+.62*sa+.05*math.sin(t*3)); K['c']=mosa.posa(0,(2.95-.35*ls(t,tb-.2,tb+.2)-.12*t,.4,-1.75),(-1,-.46,.14),-.08*math.sin(t*1.5),nuoto(t,.8),.7,bocca=.18+.70*sb+.05*math.sin(t*3+1),sc=SX*1.12); camera((.05,-10.4+.12*t,-.1),(.05,0,.0),36,t=t,f=2.8,luce=2.3)
    elif n=='mega':
        x=1.25*t; K['w']=mega.posa(0,(x,0,0),(1,0,.02),.06*math.sin(t*1.5),nuoto(t,.55),1.,bocca=.16+.12*math.sin(t*1.7)); k=ls(t,.9,2.6); a=mix(-22,-88,k); r=mix(5.2,14.6,k); cx=mix(2.4,-.62,k); camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(-1.0,.4,k)),(x+cx,0,mix(.05,.2,k)),36,t=t,f=2.2,luce=2.1); c=(x,0,0)
        pesci(t,(x*.4+4.5,3.2,1.6),(-1,.1,0),(4,2,1.8),vel=.6,paura=K['w']['naso'])
    elif n=='denti':
        ts=quando(n,'still')-.45
        if t<ts:
            k=ls(t,0,.5); K['w']=mega.posa(0,(-.9,4.6-.35*t,2.35),(.36,-1,-.10),.05*math.sin(t*2),nuoto(t,.5),.5,bocca=.55+.12*math.sin(t*3)); q=1.25*k+.02; h=.10*math.sin(t*2.2); DE=W.DEN.posa((-.88,-1.5,-.62+h),.42*math.sin(t*1.6)-.15,sc=q); MA=W.MAN.posa((.98,-1.5,-.50-h),-.30*math.sin(t*1.6+.5),sc=q*.92); K['d']=dict(su=DE((0,0,1)),giu=DE((0,0,-1)),m=MA((0,0,1))); camera((.05,-9.2,-.5),(.05,0,.15),36,t=t*.6,f=4.6,luce=2.2,fuoco=8.0)
        else:
            s=t-ts; z0=-8.55; O=W.OSS.posa((0,0,z0),.18); K['o']=dict(m=O((-.1,-1.6,1.3)),a=O((-1.1,-1.55,1.3)),b=O((1.1,-1.55,1.3))); k=ls(s,.1,d-ts); a=math.radians(mix(-118,-82,k)); r=mix(8.6,5.9,k); ce=np.array([mix(.1,-.05,k),-.6,z0+mix(1.0,1.15,k)]); camera(ce+[r*math.cos(a),r*math.sin(a),mix(2.0,.75,k)],ce,36,t=t*.7,f=3.6,luce=2.4,fuoco=r-.9); K['w']=mega.posa(0,(-9.5+4.4*s,9.0,z0+5.4),(1,-.15,-.05),.1,nuoto(t,.6),.9,bocca=.1); c=(0,-1,z0+1.5); pesci(t,(1.2,.6,z0+1.1),(1,.2,.1),(1.6,1.0,.8),vel=.25)
    elif n=='mosa':
        tb=quando(n,'long')-.30; x=1.1*t; K['c']=mosa.posa(0,(x,0,mix(0,-1.15,ls(t,tb-.4,tb+.5))),(1,0,.02),.08*math.sin(t*1.6),nuoto(t,.75),1.05,bocca=.16+.16*math.sin(t*2.2),sc=SX); k=ls(t,.75,2.2); a=mix(-24,-88,k); r=mix(4.2,12.6,k); cx=mix(2.4,-.42,k); camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(-.7,.3,k)),(x+cx,0,mix(.05,.15,k)),36,t=t,f=2.4,luce=2.2); c=(x,0,0); q=ls(t,tb,tb+.55)
        if q>0: B=W.BUS.posa((x-.42+.1*math.sin(t*1.3),.2,mix(7.8,1.55,1-(1-q)**2)+.06*math.sin(t*2.4)),.0,.05*math.sin(t*2)*q,.05*math.sin(t*1.7),1.06); K['b']=dict(a=B((-3.1,0,1.0)),b=B((3.4,0,1.0))); E=[(tb+.05+j*.12,(x-2.5+j*.9,.0,2.2),22,.8) for j in range(6)]
        pesci(t,(x*.5+4.6,6.5,3.6),(-1,.1,0),(4,2,1.2),vel=.6)
    elif n=='palato':
        ts=quando(n,'second')-.20; k=ls(t,ts-.35,ts+.55); b=mix(.10+.05*math.sin(t*3),1.02+.03*math.sin(t*5),ls(t,ts-.45,ts+.2)); K['c']=mosa.posa(0,(0,0,0),(1,-.10,.06),.05*math.sin(t*1.6)*(1-k),nuoto(t,.6),.45*(1-.7*k),bocca=b,sc=SX); L=lambda x,y,z:mosa.mappa([[mosa.x0+x,y,z]])[0]; da=L(1.5,-3.9,.45)*(1-k)+L(1.55,-.42,-1.02)*k; a_=L(-.75,0,.05)*(1-k)+L(-.80,-.02,-.10)*k; da=da+(a_-da)*.10*ls(t,ts+.5,d); K['p']=dict(a=L(-.70,-.06,.0),b=L(-1.15,-.06,.0),m=L(-.9,0,.05)); camera(da,a_,36,t=t*.35,f=mix(4,9,k),luce=mix(2.2,3.2,k)); c=da
    elif n in('scontro','lotta','carica','vince'): K,E,G,an,c,fl=lotta_(n,t,d,T)
    elif n=='vero':
        ts=quando(n,'mosasaurus')-.25
        if t<ts:
            q=ls(t,quando(n,'never')-.1,ts); K['w']=mega.posa(0,(-2.6-5.5*q,.9,1.6),(1,-.35,-.1),.05*math.sin(t*2),nuoto(t,.6),.7,bocca=.25); K['c']=mosa.posa(0,(2.6+5.5*q,.2,-1.6),(-1,-.35,.1),0,nuoto(t,.8),.8,bocca=.25,sc=SX); camera((0,-13.0,0),(0,0,0),36,t=t,f=2.4,luce=2.2)
        else:
            W.FONDO.hide_render=True; s=t-ts; ta=quando(n,'before')-ts-.1; te=quando(n,'megalodon')-ts-.80; cx=mix(0,26,ls(s,ta-1.35,te+.35)); q=ls(s,.5,3.); 
            if cx<13: K['c']=mosa.posa(0,(-.2,0,.45-1.5*q),(-.75,-1,-.10*q),2.7*q,nuoto(s,.7*(1-.35*q)),.8*(1-q),bocca=.12+.3*q,sc=SX)
            else: K['w']=mega.posa(0,(26.2-3.4*(1-ls(s,te-.3,te+1.0)),mix(9,-1.2,ls(s,te-.3,te+1.6)),.1),(.55,-1,-.03),.08*math.sin(t*2),nuoto(t,.6),.8,bocca=.10+.45*ls(s,te+.2,te+.8))
            camera((cx+.2,-11.2,.2),(cx,0,.05),36,t=t,f=2.4,luce=2.2); c=(cx,0,0); pesci(s,(13,1.0,.4),(1,.05,0),(7,2.4,3.6),vel=.8)
    bolle(E,t); schegge(G,t); neve(c,T)
    for i in(0,1):
        if an[i] is not None: W.ANELLI[i].hide_render=False; cubi(W.ANELLI[i],*an[i])
        else: W.ANELLI[i].hide_render=True
    bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
_a={q['n']:q['a'] for q in J}; _d={q['n']:q['b']-q['a'] for q in J}
TB=quando('scontro','bites')+.05; TL=quando('lotta','breaks')+.12  # morso alla pinna, liberazione
def presa(T,scrivi=True):
    """il mosasauro attaccato alla pinna: stato in funzione del tempo del video, uguale nelle due scene"""
    s=T-_a['scontro']-TB; g=ls(s,.0,.5); dx=.30*max(-1.2,min(s,0))+.55*s*(s>0)*.35; ML=np.array([-1.0+dx,.6,1.05-.25*ls(s,0,1.2)+.10*math.sin(T*1.6)]); tira=g*(.10+.10*math.sin(T*7.6)); av=(1,-.20,-.04+.10*g*math.sin(T*3.1))
    kw=dict(rollio=.06*math.sin(T*1.5)*(1-g)+g*(.30+.26*math.sin(T*5.1)),fase=nuoto(T,.8),amp=.75+.25*g,piega=g*.38*math.sin(T*4.3),bocca=.12+.30*g*abs(math.sin(T*2.7)),ali=(-.15*math.sin(T*3)*g,tira))
    w=W.mega.posa(0,ML,av,**kw)
    km=dict(rollio=.12-g*.70*math.sin(T*7.6),fase=nuoto(T,1.5),amp=1.0,piega=g*.35*math.sin(T*7.6+.8),testa=g*.45*math.sin(T*7.6),bocca=.30,sc=SX); avm=(-1,.22,.58)
    return w,km,avm,ML,av,kw
def lotta_(n,t,d,T):
    mega,mosa=W.mega,W.mosa; K={}; E=[]; G=[]; an=[None,None]; fl=0; c=(0,0,0)
    if n=='scontro' or n=='lotta' and t<TL:
        s=T-_a['scontro']-TB; w,km,avm,ML,av,kw=presa(T); K['w']=w; p=w['pinnad']*.80+(ML+[.2,0,-.4])*.20*1.; p=mega.mappa([[mega.x0-3.6,-1.32,-.90]],3)[0]
        if n=='scontro' and s<0:
            ts=quando(n,'strikes')-.10; k=ls(t,ts-.35,TB); k=k**1.7; km['bocca']=.10+.72*ls(t,ts,TB-.12)-.42*ls(t,TB-.05,TB); km['rollio']*=k; q=mosa.posa(0,(0,0,0),avm,scrivi=False,**km)['gola']; fin=p-q; st=np.array([4.6-.55*t,-1.6,-4.4+.30*t]); lo=st*(1-k)+fin*k+np.array([0,-.9,0])*math.sin(math.pi*k); K['c']=mosa.posa(0,lo,pdir((-1,.25,.35),avm,k),**km)
        else: K['c']=mosa.aggancia(0,'gola',p,avm,**km)
        de=max(0,s); k2=ls(s,-1.2,.25); k3=ls(s,.2,2.6); foc=np.array([mix(.2,.55,k2)+.12*de,0,mix(-.65,-.55,k2)]); scs=.24*math.exp(-de*5)*(s>0)+.05*(s>.3); cam_giro(foc,mix(mix(12.6,9.0,k2),10.0,k3),mix(-90,-68,k2)-12*k3,mix(.4,-.6,k2),t=T,f=2.6,luce=2.2,scossa=scs); fl=.6*math.exp(-de*9)*(s>0); t0=t-s
        E=[(t0-.03,tuple(p),90,2.4)]+[(t0+.45+j*.5,tuple(p),30,1.2) for j in range(5)]; G=[(t0,tuple(p),50,2.0),(t0+.8,tuple(p),30,1.4),(t0+1.7,tuple(p),30,1.4),(t0+2.6,tuple(p),30,1.4)]; an[1]=cerchi(onda_colpo(p-np.array([0,.4,0]),de)) if 0<de<.56 else None; return K,E,G,an,(0,0,0),fl
    if n=='lotta':
        st=stacco(); de=t-TL; tr=quando(n,'rams')-.05; ti=quando(n,'ribs')-.02; tc=quando(n,'swings')-.10; th=quando(n,'face')+.02; fr=frustata()
        # megalodonte: giro su se stesso, scende, risale come un missile nelle costole, poi prende la codata sul muso
        ML0,av0,kw0,LO0,avm=st; k=ls(t,tr-.20,ti)**1.7; g=max(0,t-ti); sp=2.1*(1-math.exp(-g*1.9)); a1=ls(t,ti+.75,tc+.35); h=max(0,t-th); m=1-math.exp(-h*4.); rec=ls(t,th+1.0,d+.3)
        su=np.array([.42,-.30,.88]); su/=np.linalg.norm(su); f=1-math.exp(-de*2.6); A=np.array([-2.1,.3,-3.4]); kv=ls(de,.15,.75)
        hit=np.array([.25,0,.55]); P0=ML0*(1-f)+A*f; av=pdir(av0,su,kv); kwm=dict(fase=nuoto(T,.8),amp=.9,piega=.10*math.sin(t*3),testa=-.45*math.exp(-h*2.2)*min(1,h*12),bocca=.10+.22*(1-k)*abs(math.sin(t*2))+.45*m*math.exp(-h*1.0),ali=.12*math.sin(t*5))
        P1=hit-mega.posa(0,(0,0,0),su,scrivi=False,rollio=.5,**kwm)['naso']; P=P0*(1-k)+P1*k+np.array([.15,0,1.])*sp; P=P*(1-a1)+fr['ML']*a1; av=pdir(av,fr['av'],a1); rol=kw0['rollio']*(1-f)-2*math.pi*ls(de,-.05,.85)+.5*kv*(1-a1)
        P=P+np.array([.45,-.6,-2.2])*m*(1-rec)+np.array([-1.0,.4,1.0])*rec; av=pdir(av,(.55,-.45,-.95),m*(1-rec)*.9); K['w']=mega.posa(0,P,av,rollio=rol+.55*m*(1-rec),**kwm)
        # mosasauro: vola via girando, prende la botta e si piega in due, si mette di schiena e cala la coda
        f2=1-math.exp(-de*2.6); km=dict(amp=1-.6*ls(t,tc-.3,tc),sc=SX,fase=nuoto(T,1.5)); vh=np.array([-1,-.22,.05]); vv=pdir(avm,vh,ls(de,.0,.6)); cu=1.35*math.exp(-g*1.25)*min(1,g*14)
        B2=hit+np.array([.0,0,.12])-mosa.posa(0,(0,0,0),vh,scrivi=False,**km)['ventre']; Q=LO0*(1-f2)+(B2+[.35,0,.25])*f2; Q=Q*(1-k)+B2*k+np.array([.15,0,1.])*sp*1.04; Q=Q*(1-a1)+fr['LO']*a1; gi=math.pi*a1; vv=(np.array([-math.cos(gi),-.22-math.sin(gi)*.9,.05+.0*gi]) if a1>0 else vv); vv=pdir(vv,fr['avm'],a1**3); cf=.95*ls(t,tc-.15,tc+.85)*(1-ls(t,th-.40,th+.32))-.95*ls(t,th-.40,th+.32)*(1-ls(t,th+.6,th+1.6)); ro=.12*(1-f2)+.9*math.sin(math.pi*ls(de,0,.9))+math.pi/2*a1*(1-rec)
        K['c']=mosa.posa(0,Q+np.array([.9,.6,-.9])*rec,vv,rollio=ro,piegav=-cu,piega=.22*math.sin(t*3.3)*(1-k)*(1-a1),codaf=cf,bocca=.16+.62*math.exp(-g*1.5)*(g>0)+.10*abs(math.sin(t*3)),**km)
        k2=ls(t,TL-.1,tr); k3=ls(t,ti+.7,tc+.4); foc=np.array([mix(mix(.75,.15,k2),fr['foc'][0],k3),0,mix(mix(-.5,-.75,k2)+sp*.75,fr['foc'][2],k3)-.9*m*(1-rec)]); r=mix(mix(10.0,12.6,k2)-1.3*ls(t,tr,ti),mix(11.6,10.2,ls(t,tc,th)),k3)+1.2*rec; scs=.20*math.exp(-de*6)+.30*math.exp(-g*5)*(g>0)+.32*math.exp(-h*5)*(h>0); cam_giro(foc,r,mix(-80,-90,k2),mix(-.6,.1,k2),t=T,f=2.6,luce=2.2,scossa=scs)
        fl=.35*math.exp(-de*9)+.6*math.exp(-g*9)*(g>0)+.6*math.exp(-h*9)*(h>0); pf=fr['P']; E=[(TL-.05,(.0,-1.,-.4),70,2.2),(ti-.03,tuple(hit),110,2.8),(ti+.45,tuple(hit+[0,0,.8]),50,1.5),(th-.03,tuple(pf),110,2.8),(th+.5,tuple(pf+[-.4,-.4,-1.]),50,1.5)]; G=[(TL,(.0,-1.,-.4),40,2.2),(ti,tuple(hit),60,2.4),(th,tuple(pf),60,2.4)]
        L=onda_colpo(hit+np.array([0,-.8,sp*.5]),g)+onda_colpo(pf+np.array([0,-.8,0]),h); an[1]=cerchi(L) if L else None; return K,E,G,an,(0,0,0),fl
    if n=='carica':
        tj=quando(n,'open')-.05; tc=quando(n,'charge')-.10; k=ls(t,-.2,tj+.2); q=min(1,max(0,(t-tc)/(d-tc))); q=1-(1-q)**1.0 if q<.0 else q; q=q**1.6*(1-.0) ; lento=d-.55
        e=np.interp(t,[tc,lento,d],[0,.90,1.0]); e=ls(t,tc,lento)**1.5*.90+.10*max(0,(t-lento)/(d-lento)); return _faccia(t,T,k,ls(t,tj,tj+.6),e,ls(t,tc-.3,d),0)
    if n=='vince':
        tb=quando(n,'megalodon')-.04
        if t<tb:
            o=_faccia(t,T,1.,1.,1.0+.10*t/tb,1.+.35*ls(t,0,tb),1); a=max(0,(t-tb+.24)/.24)**1.4
            if a>0: # affondo: gli ultimi 7 fotogrammi, i due si lanciano e il collo finisce tra i denti
                K=o[0]; av=pdir((1,-.16,-.42),(1,-.10,-.35),a); kw=dict(fase=nuoto(T,1.0),amp=.9-.1*a,bocca=.85); n1=mega.posa(0,(-3.0,0,1.45),(1,-.10,-.35),scrivi=False,**kw)['naso']; K['w']=mega.aggancia(0,'naso',K['w']['naso']*(1-a)+n1*a,av,rollio=.10*math.sin(T*2)*(1-a),**kw); p=mega.mappa([[mega.x0-.95,0,-.16]])[0]; K['c']=mosa.aggancia(0,'collo',K['c']['collo']*(1-a)+p*a,pdir((-1,-.18,.44),(-1,-.10,.35),a),rollio=-.10*math.sin(T*2)*(1-a),fase=nuoto(T,1.3*(1-a)+1.2*a),amp=.9,bocca=.97-.22*a,sc=SX); e=.05*(1-a)+.35*a; cam_giro((e,0,.1*a),mix(7.6-.9*.35*ls(t,0,tb),8.4,a),mix(-90+5*math.sin(T*.6),-86,a),mix(-.1,-.3,a),t=T,f=2.6,luce=2.3)
            return o
        de=t-tb; g=ls(de,0,.10); x=.0+2.0*(1-math.exp(-de*2.4))+.30*de; cal=1-ls(de,1.0,2.2); w=dict(rollio=.42*math.sin(de*8.6)*cal+.05*math.sin(t*2),piega=.55*math.sin(de*8.6+.4)*cal,testa=.30*math.sin(de*8.6)*cal); av=pdir((1,-.10,-.35),(1,-.42,.04),ls(de,.1,1.2)); P=np.array([-3.0+x,0,1.45-.75*ls(de,0,.8)]); K['w']=mega.posa(0,P,av,fase=nuoto(T,.9),amp=.8,bocca=mix(.85,.40,g),ali=.10*math.sin(t*5),**w); p=mega.mappa([[mega.x0-.95,0,-.16]])[0]; vv=pdir((-1,-.10,.35),mega.M@np.array([-.10,-1.,-.25]),ls(de,0,.28)); K['c']=mosa.aggancia(0,'collo',p,vv,rollio=-.9*ls(de,0,.3),fase=nuoto(T,1.2*math.exp(-de*.0)),amp=.8*cal+.06,piega=.55*math.sin(de*8.6-.7)*cal-.75*ls(de,.6,2.),bocca=.75*(1-.45*ls(de,.5,1.5)),sc=SX); k=ls(de,.2,2.6); foc=np.array([mix(.35,-.0+x-.35,ls(de,0,1.)),0,mix(.1,.35,k)]); cam_giro(foc,mix(8.4,10.9,k),mix(-86,-64,k),mix(-.3,-1.2,k),t=T,f=2.6,luce=2.3,scossa=.32*math.exp(-de*4.5)+.04*cal); fl=.8*math.exp(-de*8); E=[(tb-.03,tuple(p),120,3.0),(tb+.4,(p[0],p[1]-.3,p[2]),50,1.5),(tb+.9,(p[0],p[1]-.3,p[2]),50,1.5)]; pp=(.6,-.3,.1); E[0]=(tb-.03,pp,120,3.0); G=[(tb,pp,90,2.8)]; L=onda_colpo((.6,-.8,.1),de,1.2); an[1]=cerchi(L) if L else None; return K,E,G,an,tuple(foc),fl
def _faccia(t,T,k,b,e,z,fine):
    """muso contro muso in diagonale: k girati, b bocche aperte, e avvicinamento (1 = quasi a contatto), z camera"""
    mega,mosa=W.mega,W.mosa; K={}; tr=.035*math.sin(T*23)*(e>.05); nw=np.array([mix(-1.15,-.22,e),0,mix(1.75,.50,e)]); nc=np.array([mix(1.25,.38,e),0,mix(-1.75,-.55,e)]); K['w']=mega.aggancia(0,'naso',nw,pdir((-.25,-1,.05),(1,-.16,-.42),k),rollio=.35*(1-k)+.10*math.sin(T*2)+tr,fase=nuoto(T,1.0),amp=.9,bocca=.10+.75*b); K['c']=mosa.aggancia(0,'naso',nc,pdir((.3,-1,-.05),(-1,-.18,.44),k),rollio=-.35*(1-k)-.10*math.sin(T*2),fase=nuoto(T,1.3),amp=.9,bocca=.12+.85*b,sc=SX); r=mix(12.4,7.6,min(1,z))-.9*max(0,z-1); cam_giro((.05,0,0),r,-90+5*math.sin(T*.6),-.1,t=T,f=2.6,luce=2.3,scossa=.05*(e>.05)*(e<1))
    E=[(.0+j*.35,(K['w']['coda'][0]+1.5,-.3,1.5),20,.9) for j in range(4)] if e>0.02 and not fine else []; return K,E,[],[None,None],(0,0,0),0
_ST={}
def stacco():
    if 's' not in _ST:
        w,km,avm,ML,av,kw=presa(_a['lotta']+TL); p=W.mega.mappa([[W.mega.x0-3.6,-1.32,-.90]],3)[0]; q=W.mosa.posa(0,(0,0,0),avm,scrivi=False,**km)['gola']; _ST['s']=(ML,av,kw,p-q,avm)
    return _ST['s']
def frustata():
    """posizioni per la codata: la coda cala dall'alto esattamente sul muso all'istante giusto"""
    if 'f' not in _ST:
        ML=np.array([-3.1,.1,.0]); av=np.array([1,-.12,.02]); T0=_a['lotta']+quando('lotta','face')+.02; mt=W.mega.posa(0,ML,av,scrivi=False,fase=nuoto(T0,.8),amp=.9); P=mt['naso']+np.array([-.60,-.05,.42]); avm=np.array([1,-.14,.10]); q=W.mosa.posa(0,(0,0,0),avm,scrivi=False,rollio=math.pi/2,fase=nuoto(T0,1.5),amp=.4,codaf=.12,sc=SX)['codam']; _ST['f']=dict(ML=ML,av=av,P=P,avm=avm,LO=P-q,foc=np.array([P[0]+.35,0,P[2]-.1]))
    return _ST['f']
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__': # scene nomi.. larghezza cartella frazioni
    nomi=sys.argv[1].split(','); w=int(sys.argv[2]); out=sys.argv[3]; fr=[float(x) for x in sys.argv[4].split(',')]; prepara(w,w*16//9,int(sys.argv[5]) if len(sys.argv)>5 else 6,2)
    for q in J:
        if q['n'] in nomi:
            for f in fr: T=q['a']+f*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(f*1000):03d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],f,flush=True)
