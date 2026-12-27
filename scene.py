from mondo import *
import mondo as W
P_=lambda t,k=1.,**x:{**fermo(t),'t':t,**x}
T_=lambda t0,**x:{**fermo_t(t0),**x}
SO,ST=1.0,1.12   # scala dell'orso e del tricheco
def miscela(a,b,k):
    """pose intermedie, anche dentro le zampe"""
    if k<=0: return a
    if k>=1: return b
    o={}
    for q in {**a,**b}:
        x,y=a.get(q),b.get(q)
        if isinstance(x,dict) or isinstance(y,dict): x=x or dict(x=0,z=0,a=0); y=y or dict(x=0,z=0,a=0); o[q]={w:x.get(w,0)*(1-k)+y.get(w,0)*k for w in {**x,**y}} if 'fk' not in x and 'fk' not in y else (x if k<.5 else y)
        else: o[q]=(x or 0)*(1-k)+(y or 0)*k
    return o
def punto(D,p,nome,yaw=0,sc=1.):
    """dove sta un punto del corpo se l'animale e' nell'origine"""
    R,Tr=D.scheletro(p); os_,q=D.CH[nome]; i=D.IX[os_]; return (rz(yaw)*sc)@(R[i]@A(*q)+Tr[i])
def su(k,t,ps,pd,**x):
    b=fermo(t); o=dict(t=t,pitch=1.05*k,dz=.03*k+b['dz']*(1-k),dx=.06*k,sch1=.12*k,sch2=.08*k,collo=-.50*k,testa=-.45*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=a,mix=ls(k,0,.35))
    o['ps']=dict(x=.04*k,z=0,a=0,y=.05*k); o['pd']=dict(x=.16*k,z=0,a=0,y=-.05*k); o.update(x); return o
def zampata(e):
    c=ls(e,-.30,-.06); g=ls(e,-.03,.13); r=ls(e,.22,.60); v0=np.array([.25,.75,-.4,.12]); v1=np.array([1.75,.95,.35,.45]); v2=np.array([.90,.05,-.55,-.35]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return v+(v0-v)*r
def scena(n,t,d,T):
    ors,tri=W.ors,W.tri; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#f4faff'
    for o in ors.o+tri.o: o.hide_render=True
    W.NIN.location=(0,0,0); aurora(T)
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('aurora'); aurora(tt+4); W.ROC.hide_render=False; W.ROC.location=(.55,1.75,.34)
        b=.30+.16*math.sin(tt*2.2); K['o']=ors.posa(0,P_(tt,bocca=b,testaz=-.40,colloz=-.22,collo=-.14,testa=-.12+.03*math.sin(tt*2.2),piega=-.14),(.84,1.80,1.51),yaw=-1.98,sc=1.08)
        K['t']=tri.posa(0,T_(tt,bocca=.40+.14*math.sin(tt*2.6+1),collo=.12+.03*math.sin(tt*1.6),testa=.10,testaz=-.28,colloz=-.12),(-.92,-.70,0),yaw=-.60,sc=1.0); z=mix(7.3,6.6,ls(tt,-3,3)); camera((.05,-z,1.30),(.05,0,1.50),25.5,t=tt,luce=1.9)
    elif n=='orso':
        v=VEL['passo']; x=v*t; ambiente('polo'); K['o']=ors.posa(0,{**andatura('passo',t),'t':t,'testaz':-.14*math.sin(t*1.2),'collo':-.05,'bocca':.05},(x-1.0,0,0),sc=SO); k=ls(t,.6,2.0); a=mix(-14,-66,k); r=mix(3.7,6.6,k); cx=mix(1.0,.12,k)-1.0; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.85,1.0,k)),(x+cx,0,mix(1.02,.88,k)),mix(23,26.5,k),t=t,luce=1.7); c=(x-1,0,0); q=VEL['passo']; E=[(j*.2875,(v*j*.2875-1.0+(.55 if j%2 else -.55),.2*(-1)**(j//2),.03),9,.7) for j in range(14)]
    elif n=='naso':
        ambiente('polo'); W.TERRA.location=(0,8.75,0); W.PIANO.location=(0,301.2,0); W.SEZ.hide_render=False; W.BER.location=(0,2,0); tw=min(t,1.15); x=-1.62+VEL['passo']*.62*tw; k=ls(t,.75,1.45); sn=math.sin(t*13)*.5+math.sin(t*21)*.3; p=miscela({**andatura('passo',tw*.62),'t':t},P_(t),ls(t,1.0,1.25)); p={**p,'collo':-.10-.42*k+.025*sn*k,'testa':-.02-.40*k+.05*sn*k,'dz':p.get('dz',0)-.05*k,'pitch':-.05*k,'bocca':.02,'testaz':.10*math.sin(t*2.1)*k}
        K['o']=ors.posa(0,p,(x,.62,0),yaw=-.05,sc=SO); foca((-.16,.26,-1.725),t,su=.12*ls(t,2.4,2.9),sc=1.45,yaw=-.55); n0=K['o']['naso']; f0=A(.32,.15,-1.30)
        for j in range(5):
            e=((t-1.5)*.62+j/5)%1; 
            if t-1.5>(1-j/5)*0 and (t-1.5)*.62+j/5>=1 or (t-1.5)*.62>e>0 and t>1.5: q=f0*(1-e)+(n0+A(.02,-.12,-.02))*e+A(.10*math.sin(e*7+t),-.25*math.sin(math.pi*e),0); an[0].append(anello(q,(0,-.35,1),.07+.10*math.sin(math.pi*e),.026*min(1,e*6,(1-e)*6)+.003,30))
        K['s']={'su':A(-1.02,0,-.02),'giu':A(-1.02,0,-.98)}; camera((-.10,mix(-7.2,-6.5,u),mix(.35,.20,u)),(-.30,0,-.42),mix(27,26,u),t=t,luce=.55,f=50,mano=.6)
    elif n=='nuota':
        ambiente('polo'); v=1.05; X=v*t-2.0; w=t*3.6; K['o']=ors.posa(0,{**andatura('passo',t*1.35),'t':t,'pitch':.10+.02*math.sin(w),'dz':.030*math.sin(w),'collo':.02,'testa':.02-.02*math.sin(w),'bocca':.10+.05*math.sin(t*4),'testaz':-.12*math.sin(t*1.4)},(X-.4,0,-.80),sc=SO)
        fiume(T,x0=X,ndx=0.,urti=[(v*q-2.0+.75,-.05,T-t+q,.75) for q in np.arange(max(-2,math.floor((t-2.2)/.30)*.30),t,.30)]); q_=int(t/.12); E=[(j*.12,(v*j*.12-2.0+.55,-.22 if j%2 else .22,.18),14,.85) for j in range(max(0,q_-10),q_+1)]; a=math.radians(mix(-34,-62,ls(t,0,3.2))); r=mix(4.7,5.6,u); camera((X+.45+r*math.cos(a),r*math.sin(a),mix(.95,1.05,u)),(X+.25,0,.42),23,t=t,luce=1.0,f=24); c=(X,0,0)
    elif n=='tric':
        ambiente('polo'); v=VELT*ST; x=v*t; K['t']=tri.posa(0,{**striscia(t),'bocca':.10+.08*math.sin(t*1.5)},(x-.8,0,0),sc=ST); k=ls(t,.45,1.8); a=mix(-14,-58,k); r=mix(3.3,7.4,k); cx=mix(1.0,-.05,k)-.8; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.75,1.15,k)),(x+cx,0,mix(1.02,.80,k)),mix(25,29,k),t=t,luce=1.1,scossa=.006); E=[(j*W.marini.PT['T']/2+.1,(v*j*W.marini.PT['T']/2-.8+(.6 if j%2 else -1.2),.5*(-1)**j,.03),16,1.) for j in range(12)]; c=(x-.8,0,0)
    elif n=='zanne':
        t1=1.86
        if t<t1:
            ambiente('polo'); K['t']=tri.posa(0,T_(t,bocca=.06,collo=.05+.05*ls(t,.1,1.),testa=.04,testaz=-.16+.10*math.sin(t*1.3),colloz=-.06),(0,0,0),sc=ST); a=math.radians(mix(-46,-30,u*2.6)); r=mix(3.3,2.75,ls(t,0,1.5)); camera((1.15+r*math.cos(a),r*math.sin(a),.92),(1.12,0,.98),25,t=t,luce=1.2,f=30)
        else:
            s=t-t1; ambiente('polo'); W.BAN.hide_render=False; h1,h2=.62,2.02; e=ls(s,0,.45); g1=ls(s,.42,h1); q1=ls(s,h1+.12,1.62); al=ls(s,1.66,1.86)*(1-ls(s,1.88,h2)); q2=ls(s,h2+.12,3.2); im=max(math.exp(-(s-h)*7)*(s>=h) for h in(h1,h2)); hk=ls(s,1.70,h2); st_=math.sin(s*30)*.008*(q1*(1-q1)+q2*(1-q2))*4
            p=dict(t=t,pitch=mix(mix(.62,.40,q1),.20,q2),collo=.30*(1-g1)-.22*g1+.34*al+.10*q1,testa=.18*(1-g1)-.20*g1+.22*al+st_,bocca=.12+.25*(1-g1)+.10*q1,sch1=-.06,sch2=-.04*(1-q2),**{'as':dict(fk=(.35-.5*q2,.1,.1,.15)),'ad':dict(fk=(.35-.5*q2,.1,.1,.15)),'ps':dict(fk=(-.2,-.2,0,0)),'pd':dict(fk=(-.2,-.2,0,0))}); tip=punto(tri.D,p,'zanna',0,ST); tip[1]=0; bers=A(.38+.62*hk+(-.10*q1*(1-hk))-.12*q2,0,.47+.34*al*1.0); lo=bers-tip+A(-.35,0,-.55)*(1-e)*1.0+A(-.12,0,.42)*(1-g1)*e
            K['t']=tri.posa(0,p,lo,sc=ST); fiume(T,y0=0,z0=-.10,da=-99.,nin=False,urti=[(-.5,-.1,T-s+.08,1.4),(-1.0,-.4,T-s+.9,.8),(-1.2,.2,T-s+1.9,.8),(-1.,-.3,T-s+2.5,.8)]); E=[(t1+.10,(-.35,q*.5,.1),60,2.3) for q in(-1,1)]+[(t1+h,(.40+.6*(j>0),q*.15,.55),34,1.5) for j,h in enumerate((h1,h2)) for q in(-1,1)]; a=math.radians(mix(-68,-54,ls(s,0,3.4))); r=mix(6.2,5.7,ls(s,0,3)); cx=mix(-.22,-.05,ls(s,1.6,3)); camera((cx+r*math.cos(a),r*math.sin(a),1.45),(cx,0,.72),27,t=t,luce=1.1,scossa=.05*im)
    elif n=='pelle':
        ambiente('polo'); K['t']=tri.posa(0,T_(t,testaz=-.30+.05*math.sin(t*1.1),colloz=-.12,bocca=.06),(-.30,.55,0),yaw=-.12,sc=ST); e=ls(t,.10,.75); q=A(-.22,-.25,.72)*(1-e)+A(-.26,-1.75,.80)*e; pa=1 if t<2.12 else 2; lu=ls(t,.75,1.0) if pa==1 else ls(t,2.12,2.35); lu*=.62+.38*math.sin(t*7); campione(q,ry(-.10)@rx(.42)@rz(mix(.25,1.05,ls(t,0,4.2))),max(.02,.80*e),pa if t>.7 else 0,lu); P0=lambda z:q+A(.36,-.2,z); K['c']={'pelle':P0(.20),'grasso':P0(-.05)}; camera((.10,mix(-5.6,-5.1,u),1.12),(.0,0,.90),24,t=t,luce=1.2,fuoco=3.6,f=30)
    elif n=='scontro':
        ambiente('aurora'); tc=1.30; s=max(0,t-tc); ts=1.78; b_=.55; v=VEL['galoppo']*.80; uu=max(0,ts-s); rem=v*uu*uu/(2*b_) if uu<b_ else v*(uu-b_/2); xl=-2.62-rem if t>=tc else -4.9; al=ls(s,1.75,2.15); ro=al*(1-ls(s,3.05,3.4)*.4)
        if t<tc: k=ls(t,.6,1.2); po=P_(t,bocca=.15+.40*ls(t,.5,.9),collo=-.12-.10*k,dz=-.03-.08*k,testa=.06)
        else: po=miscela({**andatura('galoppo',s*.80+.1),'t':t,'bocca':.35},P_(t,bocca=.62,collo=-.12+.05*math.sin(t*9),testa=.06,dz=-.12+.06*ls(s,1.8,2.2),pitch=-.05+.10*al,**{'as':dict(x=.22,z=0,a=0),'ad':dict(x=.10,z=0,a=0),'ps':dict(x=.12,z=0,a=0),'pd':dict(x=.02,z=0,a=0)}),ls(s,ts-.45,ts-.05))
        K['o']=ors.posa(0,po,(xl-.10*al,0,0),sc=SO); K['t']=tri.posa(0,T_(t,pitch=.10*al,sch2=.08*al,collo=.05+.30*al,testa=.05+.14*al,bocca=.05+.62*ro+.03*math.sin(t*33)*ro),(.85,0,0),yaw=math.pi,sc=ST)
        if t<tc: k=ls(t,0,1.3); W.AUR.rotation_euler=W.BER.rotation_euler=(0,0,math.radians(62)); camera((mix(4.3,3.9,k),mix(-2.75,-2.60,k),1.95),(-1.9,-.28,.98),29,t=t,fuoco=7.8,luce=1.1,f=30)
        else: k=ls(s,.75,1.75); cx=mix(xl+.35,-1.10,k); a=math.radians(mix(-62,-86,k)); r=mix(6.2,8.0,k); camera((cx+r*math.cos(a),r*math.sin(a),mix(.75,1.05,k)),(cx,0,mix(.92,.98,k)),mix(27,33.5,k),t=t,scossa=.016*(1-k)+.010*ro,luce=1.1); c=(cx,0,0)
        E=[(tc+j*.156,(-2.62-(v*(ts-j*.156-b_/2)) -.3,.15*(-1)**j,.03),24,1.5) for j in range(9)]+[(tc+ts-.45+j*.12,(-2.1-.9*max(0,1-j*.3),.2*(-1)**j,.03),40,1.9) for j in range(4)]
        for j in range(3):
            e=s-2.05-j*.28
            if 0<e<1.: q=K['t']['bocca']; an[0].append(anello(q+A(-1,0,.12)*(.2+e*1.0),(-1,0,.12),.16+e*.75,.045*(1-e)+.005,30))
    elif n=='attacco':
        ambiente('aurora'); g=[.42,.95,1.48]; bat=[zampata(t-q) if abs(t-q)<.62 else None for q in g]; b0=zampata(-1); a1=bat[0] if bat[0] is not None and t<.95 else bat[2] if bat[2] is not None else b0; a2=bat[1] if bat[1] is not None else b0; th=3.02; r1=max(0,t-th); im=math.exp(-r1*6)*(r1>0); gi=ls(t,1.86,2.50); al=ls(t,2.40,2.80)*(1-ls(t,th-.13,th+.02)); gu=ls(t,th-.13,th+.02)*(1-ls(t,th+.45,th+1.)); col_=sum(math.exp(-max(0,t-q)*9)*(t>q) for q in g)
        yt=math.pi+math.pi*gi; xt=mix(.62,.10,gi)+.58*ls(t,th-.20,th+.02); ro=ls(t,3.55,3.8); K['t']=tri.posa(0,T_(t,roll=.04*col_,pitch=.16*al-.03*gu+.06*ro,sch2=.10*al,collo=.05+.36*al-.34*gu+.22*ro,testa=.05+.24*al-.36*gu+.14*ro,bocca=.10+.40*al+.50*ro,piega=.55*math.sin(math.pi*gi)*(gi<1),testaz=.25*math.sin(math.pi*gi)),(xt,-.22*(1-gi)-.10*math.sin(math.pi*gi),.03*al),yaw=yt,sc=ST)
        k=ls(t,-.35,.15); ind=1-math.exp(-r1*3.2); ca=ls(t,th+.05,th+.55); po=su(.62*k*(1-ca),t,a1,a2,bocca=.55,testaz=.12*math.sin(t*6)-.6*im,testax=.35*im,roll=-.16*im+.0,testa=-.20); po['collo']=-.50*.62*(1-ca)-.10; xo=mix(2.25,1.98,k)+.42*ls(t,1.68,2.15)+.95*ind; yo=mix(.78,.05,ls(t,1.8,2.7)); po['dz']=po.get('dz',0)-.12*math.sin(math.pi*min(1,r1/.6)); K['o']=ors.posa(0,po,(xo,yo,0),yaw=math.pi+mix(.22,.03,ls(t,1.8,2.7)),sc=SO)
        E=[(q,(.95,.10,1.22),46,2.0) for q in g]+[(th,(1.80,-.15,.95),90,2.8),(th+.35,(3.0,0,.05),50,1.8),(2.0,(-.6,-.5,.05),40,1.3)]; fl=max(0,1-r1/.10)*(r1>0); cx=mix(.98,1.42,ls(t,1.8,2.6))+.28*ls(t,3.1,3.8); a=math.radians(mix(-80,-97,u)); r=mix(8.0,7.5,u); camera((cx+r*math.cos(a),r*math.sin(a),1.15),(cx,0,1.0),mix(30,32,ls(t,1.7,2.6)),t=t,scossa=.018*col_+.06*im,luce=1.15)
    elif n=='vince':
        ambiente('aurora'); aurora(T*1.6); tr=1.02; g=ls(t,tr-.05,tr+.30); K['t']=tri.posa(0,T_(t,bocca=.06+.66*g+.03*math.sin(t*40)*g,pitch=.13*g,sch2=.10*g,collo=.02+.20*g,testa=.03-.14*g,testaz=-.12,colloz=-.05),(-.25,1.0,0),yaw=-math.pi/2+.52,sc=ST*1.03); q=K['t']['bocca']; av=U(.45,-.85,.20)
        for j in range(5):
            e=t-tr-.22-j*.30
            if 0<e<1.4: an[0].append(anello(q+av*(.25+e*2.0),av,.16+e*.95,.052*(1-e/1.4)+.006,30))
        camera((.62,-5.6,mix(.75,.62,u)),(.12,0,mix(1.10,1.42,g)),mix(27,24.5,u),t=t,luce=1.2,scossa=.012*g)
    elif n=='vero':
        ta=4.06; h0=2.62; h1=3.14; r1=max(0,t-h1); im=math.exp(-r1*6)*(r1>0)
        if t<ta:
            ambiente('polo'); W.ROC.hide_render=False; W.ROC.location=(-1.75,.35,0); w=ls(t,.95,1.75); la=ls(t,h0-.16,h0+.10); ca=ls(t,h0-.55,h0-.20)*(1-la); hold=np.array([1.55,.75,.35,-.02]); dietro=np.array([2.25,.75,.45,-.02]); giu=np.array([.55,.35,-.25,.10]); ar=hold*(1-ca)+dietro*ca; ar=ar*(1-la)+giu*la; po=su(1.,t,ar,ar*np.array([1,1.03,1,1]),bocca=.10+.35*ls(t,h0-.2,h0),testaz=-.10,testa=-.45-.10*la); po['pitch']=1.05+.12*ca-.28*la; po['collo']=-.62; pg={k_:v_ for k_,v_ in po.items()}; pg['collo']=-.62
            K['o']=ors.posa(0,pg,(-1.72,.30,1.17),yaw=-.10,sc=.94); hd=T_(t*.6,collo=.02+.05*math.sin(t*1.3)-.30*im,testa=-.08-.35*im+.02*math.sin(t*2),testax=.35*im+.16*math.sin(r1*7)*(r1>.15)*math.exp(-r1*1.2),testaz=.10+.22*math.sin(r1*6)*(r1>.1)*math.exp(-r1),bocca=.04+.35*ls(r1,.05,.25)); K['t']=tri.posa(0,hd,(2.05,.05,0),yaw=math.pi+.18,sc=1.0); cr=K['t']['fronte']; m=(K['o']['manos']+K['o']['manod'])/2+A(.06,0,.16)
            if t<h0: blocco(m,rz(t*.3)@ry(.2),0,1.0); W.rec_['lancio']=None
            else:
                R0,T0=ors.D.scheletro({**pg}); m0=A(-.95,.28,3.12); e=min(1,(t-h0)/(h1-h0)); q=m0*(1-e)+(cr+A(-.05,-.05,.22))*e+A(0,0,1.15*e*(1-e)); mm=ls(t,h0,h0+.06); q=m*(1-mm)+q*mm if r1<=0 else cr+A(-.05,-.05,.20); blocco(q,ry(-e*5)@rz(.4+e),r1,1.0)
            for j in range(5):
                a_=t*4.2+j*2*math.pi/5; z_=ls(r1,.15,.35)
                if z_>0: an[0].append((cr+A(math.cos(a_)*.42,math.sin(a_)*.42,.24+.03*math.sin(a_*2))+np.array([(0,0,0),(1,0,0),(-1,0,0),(0,0,1),(0,0,-1)])*.045,np.full(5,.046*z_)))
            k=ls(t,.75,1.7); k2=ls(t,h0-.05,h1); camera((mix(mix(-.7,.05,k),.14,k2),mix(-6.4,-9.0,k)+1.2*k2,mix(2.3,1.9,k)),(mix(mix(-1.45,.0,k),.14,k2),0,mix(mix(2.25,1.75,k),1.35,k2)),mix(mix(25,31,k),35,k2),t=t,luce=1.1,scossa=.05*im,f=30); E=[(h1,(float(cr[0]),float(cr[1])-.1,float(cr[2])+.1),26,2.0)]; fl=.7*max(0,1-r1/.08)*(r1>0)
        else:
            s=t-ta; ambiente('spazio'); k=ls(s,.0,1.35); G_=A(0,0,1.25); R=globo(mix(-190,-62,k),G_,0.); Q=rx(.50)
            R=Q@R; cubi(W.GLO,W.rec_['glo']@R.T+G_,.0525); up=R@U(math.cos(math.radians(71))*math.cos(math.radians(-62)),math.cos(math.radians(71))*math.sin(math.radians(-62)),math.sin(math.radians(71))); p1=G_+up*1.15; fx=np.cross([0,-1.,0],up); fx/=np.linalg.norm(fx); M1=np.stack([fx,np.cross(up,fx),up],1); s1=ls(s,.85,1.35); al=.5+.5*math.sin(s*3.6); ar=np.array([1.55,.75,.35,-.02])*(1-al)+np.array([1.95,.75,.45,-.02])*al; po=su(.95,t,ar,ar,bocca=.12+.12*al); po['collo']=-.55
            gz=M1@rz(-.75); K['o']=ors.posa(0,po,p1,0,.40*max(.02,s1),gz); m=(K['o']['manos']+K['o']['manod'])/2+up*.075
            if s1>.05: blocco(m,gz,0,.42*s1)
            q=G_*(1-k)+(p1+up*.36)*k; camera(q+A(0,mix(-9.0,-6.4,k),0)+(up*.35*k+A(0,0,.4)*(1-k)),q,mix(27,18.5,k),t=t,luce=1.8,f=60,mano=.4,roll=math.atan2(-up[0],up[2])*k)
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
