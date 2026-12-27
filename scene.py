from mondo import *
import mondo as W
PAR=json.load(open(QUI+'/parole.json'))
def quando(n,parola,j=0): return [w['a'] for w in PAR if w['n']==n and parola in w['p'].lower()][j]-next(q for q in J if q['n']==n)['a']
R_=lambda t0,**x:{**fermo_r(t0),**x}
C_=lambda t0,**x:{**fermo_c(t0),**x}
def miscela(a,b,k):
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if q in('codaw','codaf','t'): o[q]=x if x is not None else y; continue
        if isinstance(x,dict) or isinstance(y,dict):
            if 'fk' in (x or {}) or 'fk' in (y or {}): o[q]=x or y
            else: x=x or dict(x=0,z=0,a=0); y=y or dict(x=0,z=0,a=0); o[q]={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in {**x,**y}}
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def ruggisce(p,k,t): return {**p,'bocca':p.get('bocca',0)*(1-k)+(.62+.03*math.sin(t*37))*k,'collo':p.get('collo',0)+.16*k,'testa':p.get('testa',0)+.05*k+.012*math.sin(t*41)*k,'sch2':p.get('sch2',0)+.05*k}
def punto(D,p,nome,yaw=0,sc=1.):
    """dove sta un punto del corpo se l'animale e' nell'origine"""
    R,Tr=D.scheletro(p); os_,q=D.CH[nome]; i=D.IX[os_]; return (rz(yaw)*sc)@(R[i]@A(*q)+Tr[i])
def scena(n,t,d,T):
    rex,tri=W.rex_,W.tri; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#a98a5e'
    for o in rex.o+tri.o: o.hide_render=True
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('lava'); ro=ls(tt,.1,.4)*(1-ls(tt,1.5,2.0)) if n=='chi' else ls(t,1.9,2.2)
        K['r']=rex.posa(0,ruggisce(R_(tt,testaz=-.20+.05*math.sin(tt*1.3),colloz=-.16,piega=-.22,bocca=.12),ro,tt),(1.55,2.1,0),yaw=-2.25,sc=1.40)
        K['t']=tri.posa(0,C_(tt,testaz=-.16+.05*math.sin(tt*1.1),colloz=-.10,testa=.04+.02*math.sin(tt*1.6),bocca=.08+.05*math.sin(tt*2)),(-1.02,-.55,0),yaw=-.62,sc=1.06); z=mix(7.5,6.8,ls(tt,-3,3)); camera((.05,-z,1.05),(.05,0,1.42),26,t=tt,luce=1.5,scossa=.010*ro); W.gira(.10)
    elif n=='rex':
        v=VRP; x=v*t-1.; ambiente('giorno'); ro=ls(t,.15,.45)*(1-ls(t,1.1,1.5)); K['r']=rex.posa(0,ruggisce({**due(t,**RP),'bocca':.10},ro,t),(x,0,0)); k=ls(t,.75,2.1); a=math.radians(mix(-20,-58,k)); r=mix(4.4,8.9,k); cx=x+mix(1.25,.02,k); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(-.1,4,RP['T']/2)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.70,1.15,k)),(cx,0,mix(1.42,1.05,k)),mix(24,27,k),t=t,luce=1.15,scossa=.020*im); c=(x,0,0); E=[(q,(v*q-1+.40,.22*(-1)**i,.03),26,1.3) for i,q in enumerate(np.arange(-.1,4,RP['T']/2))]
    elif n=='morso':
        ambiente('giorno'); tb=quando(n,'crush')+.05; r1=max(0,t-tb); im=math.exp(-r1*5)*(r1>0); pr=ls(t,1.5,tb); tr=math.sin(t*47)*.010*pr*(r1<=0); g=ls(t,tb-.03,tb+.06); al=ls(r1,.55,.9)
        p=R_(t,collo=-.10+.03*math.sin(t*1.3)+tr,testa=.02+tr-.05*g,testaz=.03*math.sin(t*1.7)+tr,bocca=mix(mix(.52,.335,ls(t,.2,.7)),.03,g)); p=ruggisce(p,al,t); K['r']=rex.posa(0,p,(0,0,0)); q=(K['r']['morso']+K['r']['bocca'])/2+A(-.10,0,.012)
        if r1<=0: W.rec_['pos']=q
        else: q=(punto(rex.D,{**p,'bocca':.335,'collo':-.10,'testa':.02},'morso')+punto(rex.D,{**p,'bocca':.335,'collo':-.10,'testa':.02},'bocca'))/2+A(-.10,0,.012)
        osso(q,rz(math.pi/2)@ry(.05),r1*1.05,1.0); a=math.radians(mix(-62,-34,ls(t,0,tb))); r=mix(3.7,3.0,ls(t,0,tb))+.7*ls(r1,.3,1.); camera((1.36+r*math.cos(a),r*math.sin(a),1.50),(1.36,0,1.57),25,t=t,luce=1.15,scossa=.045*im+.004*pr*(r1<=0)+.010*al,f=26); fl=.8*max(0,1-r1/.09)*(r1>0); E=[(tb,tuple(q),46,1.7)]; tinta='#f3e6c4'; c=(1.3,0,.4)
    elif n=='denti':
        ambiente('giorno'); k=ls(t,.1,.7); K['r']=rex.posa(0,R_(t,bocca=.10+.46*k+.02*math.sin(t*3),collo=.0,testa=.06*k,testaz=-.05+.04*math.sin(t*1.2)),(0,0,0)); a=math.radians(mix(-66,-54,u)); r=mix(3.0,3.4,ls(t,.6,1.3)); da=A(1.46+r*math.cos(a),r*math.sin(a),1.42); aa=A(1.42,0,1.60); camera(da,aa,25,t=t,luce=1.15,f=30,fuoco=mix(r,2.0,ls(t,.9,1.4))); f=U(*(aa-da)); de=np.cross(f,[0,0,1.]); de/=np.linalg.norm(de); up=np.cross(de,f); e=ls(t,.75,1.35); q0=K['r']['dente']; q1=da+f*2.05+de*.155-up*.045; q=q0*(1-e)+q1*e+up*.25*math.sin(math.pi*e); G=rz(a+math.pi/2+.35+2*math.pi*e+.5*math.sin(t*1.4)*ls(t,1.35,1.8))@ry(-.05); s_=.05+.53*e
        if e>0: dente_(q,G,s_,0)
        K['d']={'su':q1+up*.365,'giu':q1-up*.365,'radice':q1+up*.2+de*.02,'punta':q1-up*.2}
    elif n=='tri':
        v=VTP; x=v*t-.6; ambiente('giorno'); K['t']=tri.posa(0,{**quattro(t,**TP),'bocca':.06+.05*math.sin(t*2)},(x,0,0)); th=quando(n,'three'); k=ls(t,.6,1.9); k2=ls(t,th-.55,th+.05); a=math.radians(mix(mix(-22,-66,k),-34,k2)); r=mix(mix(3.7,7.4,k),4.6,k2); cx=x+mix(mix(.95,.02,k),.88,k2); im=max([math.exp(-(t-q)*8)*(t>=q) for q in np.arange(0,5,.3)]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.75,1.10,max(k,k2))),(cx,0,mix(mix(.92,.80,k),.98,k2)),mix(25,28,k),t=t,luce=1.15,scossa=.008*im); c=(x,0,0); E=[(q,(v*q-.6+(.5 if i%2 else -.5),.3*(-1)**(i//2),.03),12,.9) for i,q in enumerate(np.arange(0,5,.3))]
    elif n=='corna':
        ambiente('giorno'); ts=quando(n,'spears')+.06; g=ls(t,ts-.55,ts-.15); h=ls(t,ts-.08,ts+.08); f_=ls(t,ts+.35,ts+.8); K['t']=tri.posa(0,C_(t,collo=.03*math.sin(t*1.2)-.18*g+.30*h-.10*f_,testa=-.04+.02*math.sin(t*1.7)-.26*g+.24*h,testaz=.06*math.sin(t*1.1)*(1-g),dx=-.16*g+.42*h-.2*f_,pitch=-.03*g+.05*h,bocca=.05+.25*h),(0,0,0)); a=math.radians(mix(-64,-40,ls(t,0,ts))); r=mix(3.9,3.5,ls(t,0,ts-.6))+.9*ls(t,ts-.6,ts); im=math.exp(-max(0,t-ts)*6)*(t>ts); camera((1.12+r*math.cos(a),r*math.sin(a),mix(1.15,.80,ls(t,.5,ts))),(1.12,0,1.03),26,t=t,luce=1.15,f=26,scossa=.02*im); E=[(ts,(.5,q*.3,.05),30,1.7) for q in(-1,1)]
    elif n=='scudo':
        ambiente('giorno'); g=ls(t,.1,.7); K['t']=tri.posa(0,C_(t,collo=-.10*g,testa=-.30*g+.02*math.sin(t*1.5),testaz=.30*math.sin(t*1.35-.6)*g),(0,0,0)); a=math.radians(mix(-52,-6,ls(t,0,2.6))); r=mix(3.6,3.9,u); camera((.85+r*math.cos(a),r*math.sin(a),mix(1.35,1.65,u)),(.80,0,1.05),25,t=t,luce=1.15,f=26); q=K['t']['cimascudo']*.5+(K['t']['latod']+K['t']['latos'])*.25; av=U(*(W.CAM.location-Vector(q)))
        for t0 in(quando(n,'shield'),quando(n,'solid'),quando(n,'bone')):
            e=t-t0
            if 0<e<.8: an[0].append(anello(q+av*.25,av,.46+e*.85,.040*(1-e/.8)+.004,40))
    elif n=='scontro':
        ambiente('lava'); tc=quando(n,'t-rex')-.04; tg=quando(n,'but')-.02; s=t-tc
        if s<0:
            k=ls(t,0,tc); K['t']=tri.posa(0,C_(t,collo=-.22,testa=-.10+.04*math.sin(t*3),bocca=.08+.08*math.sin(t*5),testaz=.05),(1.35,-.35,0),yaw=-.55); p=due(t+.2,**RP); K['r']=rex.posa(0,{**p,'collo':-.16,'testa':.06,'bocca':.10+.15*k},(-3.1+VRP*t*.8,3.6-.35*t,0),yaw=-.42,sc=1.12); camera((mix(1.7,1.5,k),-5.2,.85),(mix(.10,-.05,k),0,1.14),28,t=t,luce=1.15,f=40); W.gira(.22); c=(1,0,0)
        else:
            xf=-2.75; ta=tg+.52; b_=.55; uu=max(0,ta-t); v=VRC*.92; rem=v*uu*uu/(2*b_) if uu<b_ else v*(uu-b_/2); xr=xf-rem; q=ls(t,ta-.45,ta+.02); ro=ls(t,ta+.25,ta+.55); po=miscela({**due(t*.92,**RC),'bocca':.40,'collo':-.12},R_(t,bocca=.35,collo=.05,pitch=.10*(1-ls(t,ta,ta+.5)),dz=-.07),q); K['r']=rex.posa(0,ruggisce(po,ro,t),(xr,.15,0)); y_=ls(t,tg,tg+.62); gi=4*y_*(1-y_); mo=miscela(C_(t,collo=-.14,testa=-.06,testaz=.0),{**quattro(t*1.3,**TC),'piega':.30},gi); xt=mix(.55,1.35,y_); mo=miscela(mo,C_(t,collo=-.10,testa=-.16+.05*math.sin(t*5)*ro,bocca=.10+.2*ro),ls(t,tg+.5,tg+.8)); K['t']=tri.posa(0,mo,(xt,-.10,.05*gi),yaw=math.pi*y_*1.0)
            k=ls(t,tc,tg+.4); cx=mix(xr+1.15,-.60,ls(t,tc+.55,tg+.10)); a=math.radians(mix(-46,-80,k)); r=mix(6.2,8.5,k); im=max([math.exp(-(t-w)*9)*(tc<=w<=t) for w in np.arange(tc,ta,.36)]+[0]); camera((cx+r*math.cos(a),r*math.sin(a),mix(.65,1.05,k)),(cx,0,mix(1.12,1.05,k)),mix(28,31,k),t=t,luce=1.15,scossa=.022*im+.014*ro); c=(cx,0,0); E=[(tc+j*.36,(xf-v*max(0,ta-tc-j*.36-b_/2)+.35,.2*(-1)**j,.03),32,1.7) for j in range(int((ta-tc)/.36))]+[(tg+.12*j,(1.0+.5*math.cos(j*1.9),.5*math.sin(j*1.9),.04),30,1.6) for j in range(5)]+[(ta-.25,(-2.4,.1,.05),60,2.)]
            for j in range(3):
                e=t-ta-.40-j*.28
                if 0<e<1.: an[0].append(anello(K['r']['bocca']+A(1,0,-.05)*(.2+e*.9),(1,-.45,-.05),.16+e*.75,.045*(1-e)+.005,30))
    elif n=='attacco':
        ambiente('lava'); th=quando(n,'straight')+.10; r1=max(0,t-th); im=math.exp(-r1*5)*(r1>0); pa=ls(t,.1,1.2); ca=ls(t,th-.62,th); la=ls(t,th-1.05,th-.35)*(1-ls(t,th-.05,th+.12)); ind=1-math.exp(-r1*2.4); xr=-2.75+.22*pa+.95*ls(t,th-1.0,th-.10)-1.80*ind; xt=1.35-.05*pa+.35*ls(t,th-1.25,th-.70)-(1.35+.35-.05-(-2.75+.22+.95+2.33))*ca**1.5-.20*ls(r1,0,.35)+.10*ls(r1,.6,1.2)
        wr=R_(t,bocca=.22+.10*math.sin(t*4),collo=-.05); la_=dict(collo=-.20,testa=-.04,bocca=.66,pitch=-.10); wr=miscela(wr,{**due(t,**RP),**la_},la) if la>0 else wr
        if r1>0: st_=due(.6-r1*.9,**{**RC,'T':.9}); wr=miscela(miscela({**R_(t),**la_},{**st_,'pitch':.34,'collo':.34,'testa':.16,'bocca':.60,'roll':.16},ls(r1,0,.14)),{**st_,'pitch':-.10,'collo':-.34,'testa':-.22,'bocca':.24,'roll':-.10,'dz':-.18},ls(r1,.45,1.1))
        K['r']=rex.posa(0,wr,(xr,.12,.10*math.sin(math.pi*min(1,r1/.35))),yaw=-.06); gr=ls(t,th-1.25,th-.70); zp=(t*2.2)%1 if gr>0 and ca<=0 else 0; w=miscela(C_(t,collo=-.08,testa=-.14),{**quattro(t,**TC),'collo':-.14,'testa':-.20,'bocca':.15},max(ca*(1-ls(r1,.1,.4)),.0)); w=dict(w); w['testa']=w.get('testa',0)-.12*gr*(1-ls(r1,0,.10))+.42*ls(r1,-.0,.12)*(1-ls(r1,.6,1.2)); w['collo']=w.get('collo',0)+.16*ls(r1,0,.12)*(1-ls(r1,.6,1.2)); w['bocca']=w.get('bocca',0)+.25*ls(r1,.7,1.0)
        K['t']=tri.posa(0,w,(xt,-.05,0),yaw=math.pi+.04); ur=(K['t']['cornos']+K['t']['cornod'])/2; k=ls(t,th-.9,th); cx=mix(mix(-.60,-.35,u),-.55,k)-.42*ls(r1,.1,.9); a=math.radians(mix(-88,-66,u)); r=mix(mix(8.2,7.6,u),6.3,k)+1.9*ls(r1,.12,.8); camera((cx+r*math.cos(a),r*math.sin(a),mix(1.05,.80,k)),(cx,0,mix(1.05,1.12,k)),30,t=t,luce=1.15,scossa=.075*im); fl=max(0,1-r1/.10)*(r1>0); c=(cx,0,0); E=[(th,(-.66,-.05,1.12),90,2.7),(th+.02,(-.66,-.35,1.0),50,2.),(th+.30,(-1.9,.1,.05),50,1.8)]+[(th-1.2+j*.22,(1.9,.2*(-1)**j,.05),20,1.3) for j in range(6)]
        for j in range(2):
            e=r1-j*.10
            if 0<e<.6: an[1 if j else 0].append(anello(A(-.66,-.25,1.12),(.15,-1,.1),.15+e*2.6,.075*(1-e/.6)+.005,44))
    elif n=='vince':
        ambiente('lava'); tk=quando(n,'winner')-.08; tr=quando(n,'triceratops')-.02
        if t<tk: k=t/tk; K['r']=rex.posa(0,R_(t,bocca=.20+.12*math.sin(t*3),collo=-.26,testa=.04),(-1.98,.1,0)); K['t']=tri.posa(0,C_(t,collo=-.02,testa=-.02+.03*math.sin(t*2.4)),(1.74,-.1,0),yaw=math.pi); camera((mix(-.35,.10,k),-5.9,1.05),(0,0,1.28),25.5,t=t,luce=1.15); W.gira(-.02)
        else: g=ls(t,tr-.05,tr+.30); K['t']=tri.posa(0,C_(t,bocca=.06+.42*g+.03*math.sin(t*40)*g,pitch=.11*g,sch2=.02*g,collo=.02+.04*g,testa=-.10-.02*g,testaz=.10+.04*math.sin(t*1.5)),(.05,.7,0),yaw=-math.pi/2+.34,sc=1.18); camera((mix(.62,.42,u),-5.6,mix(.80,.58,u)),(.06,0,mix(1.05,1.36,g)),mix(28,25.5,u),t=t,luce=1.2,scossa=.014*g); W.gira(.09); E=[(tr+.05,(q*.5,.2,.05),50,2.0) for q in(-1,1)]
        if t>=tk:
            q=K['t']['bocca']; av=U(.12,-1.,.10)
            for j in range(5):
                e=t-tr-.18-j*.28
                if 0<e<1.4: an[0].append(anello(q+av*(.25+e*2.0),av,.20+e*1.0,.052*(1-e/1.4)+.006,28))
    elif n=='vero':
        tv=quando(n,'survived')-.22
        if t<tv: ambiente('museo'); tm=quando(n,'bite')-.05; tg=quando(n,'had')-.02; z_=ls(t,tm-.7,tm+.35); a=mix(-1.25,-.62,ls(t,0,tm))-.10*math.sin((t-tm)*.7)*z_; p0=A(0,0,1.24+.03*math.sin(t*1.4)); fossile(p0,rz(a),1.30,ls(t,tm,tm+.25),ls(t,tg,tg+.22),t); q=p0+rz(a)@(A(1.31,-.155,1.08)-A(1.05,0,.90))*1.30; K['m']={'corno':q}; ce=p0*(1-z_)+(q*.62+p0*.38)*z_; camera(ce+A(mix(.1,.35,z_),mix(-5.6,-3.7,z_),mix(.30,.22,z_)),ce,mix(27,24,z_),t=t,luce=.9,f=40,mano=.6)
        else: s=t-tv; ambiente('giorno'); x=VTP*s; K['t']=tri.posa(0,{**quattro(s,**TP),'collo':.12,'testa':.10,'bocca':.10+.30*ls(s,.3,.6)},(x-.75,0,0)); a=math.radians(mix(-48,-34,s/2)); r=5.0; camera((x+.0+r*math.cos(a),r*math.sin(a),.75),(x+.0,0,.98),28,t=t,luce=1.15); c=(x,0,0)
    natura(T)
    polvere(E,t,T,c,tinta); anelli(0,an[0]); anelli(1,an[1]); bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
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
