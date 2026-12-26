from mondo import *
import mondo as W
P_=lambda t,k=1.,**x:{**fermo(t),'t':t,**x}
def su(k,t,ps,pd,**x):
    """in piedi sulle zampe dietro: k 0..1 ; ps/pd = angolo della zampa davanti sinistra/destra"""
    b=fermo(t); o=dict(t=t,pitch=1.02*k,dz=.02*k+b['dz']*(1-k),dx=.10*k,sch1=.10*k,sch2=.06*k,collo=-.50*k,testa=-.42*k,coda=.25*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=a,mix=ls(k,0,.35),apri=a[3] if len(a)>3 else .1)
    o['ps']=dict(x=.02*k,z=0,a=0,y=.05*k); o['pd']=dict(x=.16*k,z=0,a=0,y=-.05*k); o.update(x); return o
def zampata(e):
    """e tempo dall'inizio del colpo -> angoli (omero,avambraccio,mano,apertura): alza, colpisce, torna"""
    c=ls(e,-.30,-.06); g=ls(e,-.03,.13); r=ls(e,.22,.60); v0=np.array([.35,.75,-.5,.12]); v1=np.array([1.75,.95,.35,.45]); v2=np.array([.95,.05,-.55,-.35]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return v+(v0-v)*r
def scena(n,t,d,T):
    leo,tig=W.leo,W.tig; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0
    for o in leo.o+tig.o: o.hide_render=True
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('sera',sole=(7.5,46,16.5)); W.ROC.hide_render=False; W.ROC.location=(.35,1.75,0); erba(T if n=='chi' else tt,togli=[(-.2,-.6,1.0),(-.5,-1.9,.8)])
        b=.30+.14*math.sin(tt*2.2); K['l']=leo.posa(0,P_(tt,bocca=b*.9,vento=1,testaz=-.42,colloz=-.22,collo=-.10,testa=-.08+.03*math.sin(tt*2.2),piega=-.18),(.62,1.75,1.17),yaw=-1.98,sc=1.04)
        K['t']=tig.posa(0,P_(tt,bocca=.24+.14*math.sin(tt*2+1.3),testaz=.45,colloz=.25,collo=-.02,testa=-.02,piega=.15),(-.42,-.75,0),yaw=-1.08,sc=1.04); z=mix(7.1,6.4,ls(tt,-3,3)); camera((.05,-z,1.20),(.05,0,1.50),25,t=tt); c=(0,0,0)
    elif n=='leone':
        v=VEL['passo']; x=v*t; ambiente('savana',sole=(x+5.5,46,12)); K['l']=leo.posa(0,{**andatura('passo',t),'t':t,'vento':.7,'testaz':-.10*math.sin(t)},(x,0,0)); k=ls(t,.55,1.9); a=mix(-14,-72,k); r=mix(3.3,6.7,k); cx=mix(1.0,.02,k); camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.95,.95,k)),(x+cx-.05*k,0,mix(1.06,.86,k)),mix(24,28.5,k),t=t,luce=1.3); erba(T,dx=x,togli=[(x+.4+j*.7,0,.55) for j in range(-2,5)]+[(CAM_()[0],CAM_()[1],2.2)]); c=(x,0,0)
    elif n=='criniera':
        ambiente('savana',sole=(9,46,12)); s_=ls(t,1.9,2.2)*(1-ls(t,2.9,3.3)); K['l']=leo.posa(0,P_(t,vento=1.6,bocca=.06,testaz=.42*math.sin((t-1.9)*13)*s_,testax=.30*math.sin((t-1.9)*13+.8)*s_,colloz=.16*math.sin((t-1.9)*13-.5)*s_,collo=.03),(0,0,0)); a=mix(-62,-24,ls(t,0,3.3)); r=mix(3.1,2.75,u); camera((.92+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),1.05),(.90,0,1.10),27,t=t,luce=1.4); erba(T,togli=[(0,0,.8),(CAM_()[0],CAM_()[1],1.7)])
    elif n=='ruggito':
        ambiente('sera',sole=(2.8,46,12.5)); W.ROC.hide_render=False; W.ROC.location=(0,.1,0); g=ls(t,.25,.62)*(1-ls(t,2.35,2.8)); K['l']=leo.posa(0,P_(t,bocca=.10+.62*g+.03*math.sin(t*40)*g,vento=.6+1.6*g,collo=.10*g-.10*(1-g)*ls(t,0,.2),testa=.16*g,sch2=.05*g,testaz=-.35,colloz=-.15),(-.42,.1,1.17),yaw=-.62); q=K['l']['bocca']; av=U(.70,-.62,.24)
        for j in range(5):
            e=(t-.55-j*.36)
            if 0<e<1.5 and g>.05: an[0].append(anello(q+av*(.25+e*2.4),av,.10+e*.95,.055*(1-e/1.5)+.006,30))
        camera((1.7,-5.6,1.25),(.28,0,1.92),mix(28,25.5,u),t=t,luce=1.2,scossa=.012*g); erba(T,togli=[(0,0,1.7),(1.7,-5.6,2.2)]); 
    elif n=='rivali':
        ambiente('savana',sole=(4.5,46,14)); k=ls(t,.10,.62); q=t-1.0; o1=.05*math.sin(q*5); ps=zampata((t-1.25)%1.5-.30 if t>.9 else -1); pd=zampata((t-2.0)%1.5-.30 if t>1.6 else -1); p2=zampata((t-1.65)%1.5-.30 if t>1.3 else -1); p3=zampata((t-2.4)%1.5-.30 if t>2. else -1)
        K['l']=leo.posa(0,su(k,t,ps,pd,bocca=.42,vento=1.3,testaz=.12*math.sin(t*6)),(mix(-1.55,-.36,k)+o1,0,0),yaw=-.10); K['l2']=leo.posa(1,su(k*.98,t+.6,p2,p3,bocca=.5,vento=1.3,testaz=.12*math.sin(t*5+2)),(mix(1.55,.36,k)+o1,.05,0),yaw=math.pi+.10); a=math.radians(mix(-102,-78,u)); camera((6.6*math.cos(a),6.6*math.sin(a),.95),(0,0,1.02),25.5,t=t,luce=1.2); erba(T,togli=[(0,0,1.3)]); E=[(.35,(-.9,-.1,.05),45,1.3),(.45,(.9,0,.05),45,1.3),(1.3,(0,0,1.4),25,1.),(2.1,(0,0,1.4),25,1.),(2.9,(0,0,1.4),25,1.)]
    elif n=='tigre':
        v=VEL['passo']; x=v*t; ambiente('giungla'); K['t']=tig.posa(0,{**andatura('passo',t+.3),'t':t,'testaz':-.12*math.sin(t*1.2),'collo':-.12},(x-1.2,0,0)); k=ls(t,.6,2.0); a=mix(-10,-60,k); r=mix(3.6,6.3,k); cx=mix(1.0,.0,k)-1.2; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.75,.95,k)),(x+cx,0,mix(1.04,.88,k)),mix(23,26,k),t=t,luce=1.5); erba(T,dx=x,togli=[(x-.8+j*.7,0,.5) for j in range(-2,5)]+[(CAM_()[0],CAM_()[1],2.4)]); c=(x-1,0,0)
    elif n=='denti':
        ambiente('giungla'); b=.10+.60*ls(t,.25,.9)-.10*ls(t,2.7,3.5); K['t']=tig.posa(0,P_(t,bocca=b,testa=.12*ls(t,.2,.9),testaz=-.12,collo=-.02),(0,0,0),yaw=0); a=math.radians(mix(-40,-26,u)); r=mix(2.05,1.60,ls(t,0,3.3)); camera((1.16+r*math.cos(a),r*math.sin(a),mix(1.0,1.04,u)),(1.12,0,mix(1.17,1.12,ls(t,0,1.2))),22,t=t,luce=1.9,f=30); erba(T,togli=[(0,0,3.6)])
    elif n=='agguato':
        ambiente('giungla'); ts=2.22; k=ls(t,ts-.35,ts-.05); s=max(0,t-ts); acq=dict(dz=-.30,collo=-.30,testa=.24,coda=.18,codaamp=.30,codav=5); st=t*.16 if t<1.6 else .256
        if s<=0:
            w=.5*math.sin(t*3.2)*(t<1.7); p={**P_(t),**acq,'dz':-.30-.05*k,'pitch':-.05*k,'bocca':.05+.1*k,'testaz':-.05,'as':dict(x=.10+.05*w,z=.05*max(0,w),a=0),'ad':dict(x=.02-.05*w,z=.05*max(0,-w),a=0),'ps':dict(x=.16-.05*w,z=0,a=0),'pd':dict(x=.10+.05*w,z=0,a=0)}; K['t']=tig.posa(0,p,(st-1.9,0,0),yaw=-.10)
        else:
            e=ls(s,0,.28); g=min(1,s/.95); p=dict(t=t,dz=-.30*(1-e)+.42*math.sin(math.pi*min(1,g*.80)),pitch=.24*(1-g*1.55),sch1=.12,sch2=.10,collo=-.22,testa=.0,bocca=.75*ls(s,.02,.22),coda=.55,**{'as':dict(fk=(1.25+.2*math.sin(s*9),.35,.45,.18),mix=e),'ad':dict(fk=(1.05,.45,.45,.18),mix=e),'ps':dict(fk=(-1.05,-.35,-.75,.06),mix=e),'pd':dict(fk=(-.85,-.45,-.75,.06),mix=e)}); K['t']=tig.posa(0,p,(st-1.9+2.9*s,-.30*s,0),yaw=-.10)
        E=[(ts,(-2.2,0,.05),60,1.6)]; camera((3.0,-.95,.62),(-.55,0,mix(.62,.98,ls(s,0,.6))),25,t=t,luce=1.6,fuoco=float(np.linalg.norm(np.array([3.0,-.95,.62])-K['t']['naso']))); erba(T,alta=1.75,togli=[(3.0,-.95,1.5)]+([(st-1.35+j*.5,-.03*j,.24) for j in range(0,8)]))
    elif n=='scontro':
        ambiente('sera',sole=(4.,46,14)); tc=1.35; s=max(0,t-tc); v=VEL['carica']
        if t<tc: xl=-3.6; pl=P_(t,vento=1,bocca=.25,collo=-.12-.12*ls(t,.8,1.3),dz=-.05-.10*ls(t,.9,1.3),testa=.05)
        else: a_=ls(s,0,.35); xl=-3.6+v*(s-.16*(1-math.exp(-s/.16))); pl={**andatura('carica',s+.12,.35+.65*a_),'t':t,'vento':2.,'bocca':.45}
        K['l']=leo.posa(0,pl,(xl,0,0)); xt=1.7 if t<tc else 60.; K['t']=tig.posa(0,P_(t,bocca=.35,collo=-.18,dz=-.12,testa=.10,coda=.1),(xt,0,0),yaw=math.pi)
        if t<tc: k=ls(t,0,1.3); camera((mix(-6.5,-5.9,k),-1.75,1.42),(-1.6,-.12,.98),24,t=t,fuoco=4.6,luce=1.2,f=26); cx=-3.6
        else: k=ls(s,0,1.6); a=math.radians(mix(-30,-52,k)); camera((xl+.7+5.6*math.cos(a),5.6*math.sin(a),.55),(xl+.45,0,.88),25,t=t,scossa=.03,luce=1.3); cx=xl
        erba(T,dx=cx,togli=[(CAM_()[0],CAM_()[1],2.0)]+[(cx+j*.6,0,.34) for j in range(-3,9)]); P=.46; E=[(tc+j*P/2,(-3.6+v*max(0,j*P/2-.14)-.4,.1*(-1)**j,.03),34,1.5) for j in range(9)]; c=(cx,0,0)
    elif n=='zampe':
        ambiente('sera',sole=(4.,46,14)); h1,h2=1.55,2.22; k=ls(t,.10,.75); a1=zampata(t-h1) if abs(t-h1)<.7 else zampata(-1); a2=zampata(t-h2) if t>h2-.45 else zampata(-1); r1=max(0,t-h1); r2=max(0,t-h2); q=(1-math.exp(-r1*6))*.5+(1-math.exp(-r2*6))*.5; im=math.exp(-r1*7)*(r1>0)+math.exp(-r2*6)*(r2>0)
        K['t']=tig.posa(0,su(k,t,a1,a2,bocca=.55,testa=-.50*k),(mix(1.55,.52,k)-.10*q,0,0),yaw=math.pi+.10); f_=ls(t,0,.65); kl=.55*ls(t,.55,1.15)*(1-.45*ls(r2,0,.4)); pl=su(kl,t,zampata(t-1.35) if t<2.0 else zampata(-1),zampata(-1),bocca=.5,vento=1.5+2.5*im,testaz=.75*(math.exp(-r1*3)*(r1>0)*min(1,r1/.06))-.95*(math.exp(-r2*1.3)*(r2>0)*min(1,r2/.06)),testax=.45*im,roll=-.10*im)
        K['l']=leo.posa(0,pl,(mix(-3.4,-1.02,f_)-.40*q,-.05,0),yaw=-.06); sc=.05*im; a=math.radians(mix(-84,-100,u)); camera((6.6*math.cos(a),6.6*math.sin(a),.85),(-.14,0,1.02),mix(27.5,25.5,u),t=t,scossa=sc,luce=1.3); erba(T,togli=[(0,0,1.4)]); E=[(h1,(-.15,-.1,1.45),70,2.2),(h2,(-.25,-.1,1.35),80,2.6),(.2,(1.1,0,.05),40,1.4),(.6,(-1.3,0,.05),40,1.4)]; fl=max(0,1-r1/.10)*(r1>0)+max(0,1-r2/.10)*(r2>0)
    elif n=='vince':
        ambiente('sera',sole=(3.2,46,17)); v=VEL['passo']; x=v*min(t,2.05)*.9; f_=ls(t,1.75,2.2); p=andatura('passo',min(t,2.05)*.9); g=ls(t,2.25,2.6); W.ROC.hide_render=False; W.ROC.location=(4.5,3.6,0); K['t']=tig.posa(0,{**p,'t':t,'bocca':.62*g,'collo':-.05+.10*g,'testa':.05+.10*g},(0,1.55-x,0),yaw=-math.pi/2+.16); camera((.42,-4.5,mix(.55,.62,u)),(.0,0,mix(1.02,1.16,u)),24,t=t,luce=1.8,fuoco=float(np.linalg.norm(np.array([.42,-4.5,.6])-K['t']['naso'])),scossa=.010*g); erba(T,togli=[(0,2-j*.6,.55) for j in range(8)]+[(.4,-4.5,2.3)])
        for j in range(4):
            e=t-2.45-j*.3
            if 0<e<1.1: av=U(.10,-1,.10); an[0].append(anello(K['t']['bocca']+av*(.1+e*1.2),av,.42+e*1.1,.040*(1-e/1.1)+.005,30))
    elif n=='vero':
        ambiente('zoo'); h=5.22; s=t-h; r1=max(0,s); q=1-math.exp(-r1*5); im=math.exp(-r1*6)*(r1>0); v=VEL['passo']; tw=min(t,2.2)
        cam_=ls(t,2.0,3.6); pw=zampata(s); pw=np.array([1.35,.55,.1,.05])*0+pw; col=.55*ls(t,3.2,3.9)*(1-ls(t,h+.5,h+1.1)); 
        pt={**andatura('passo',tw,1-ls(t,1.9,2.2)),'t':t,'collo':-.06,'testaz':.0,'bocca':.42*ls(t,3.4,4.)} if t<3.2 else {**su(col*.42,t,pw,(.0,0,0,0)),'collo':-.12,'testa':-.02,'bocca':.45}
        if t>=3.2: pt['ad']=dict(x=.05,z=0,a=0)
        if t>=3.2: pt['as']=dict(fk=pw,mix=ls(t,h-.75,h-.45)*(1-ls(t,h+.55,h+.9)),apri=.02)
        K['t']=tig.posa(0,pt,(-3.05+v*tw*.96-.0,-.62,0)); lx=1.72; cad=ls(r1,.35,1.15); 
        K['l']=leo.posa(0,{**P_(t),'vento':.8+3*im,'bocca':.10+.35*ls(t,3.6,4.2)*(1-cad),'testaz':.9*math.exp(-r1*2.0)*(r1>0)*min(1,r1/.06),'testax':.4*im,'dz':-.035-.34*cad,'pitch':-.05*cad,'collo':-.55*cad+.02*math.sin(t),'ps':dict(x=.10*cad,z=0,a=0),'pd':dict(x=.14*cad,z=0,a=0),'as':dict(x=.24*cad,z=0,a=0),'ad':dict(x=.30*cad,z=0,a=0)},(lx+.35*q,-.55,0),yaw=math.pi)
        a=math.radians(mix(-118,-66,ls(t,0,4.6))); r=mix(8.0,7.0,cam_); camera((.05+r*math.cos(a),-.55+r*math.sin(a),mix(1.9,1.1,cam_)),(.0,-.55,mix(.92,.95,cam_)),mix(30,24.5,cam_),t=t,scossa=.05*im,luce=1.2,f=30); erba(T,togli=[(0,-.6,2.6)]); E=[(h,(.45,-.6,1.1),60,2.0)]; fl=max(0,1-r1/.10)*(r1>0)
    elif n=='branco':
        ambiente('savana',sole=(4.5,46,13)); tr=2.90; s=max(0,t-tr)
        if t<tr:
            v=VEL['passo']; y=v*t*.9
            for i,(x,y0,f_) in enumerate(((0,1.5,0),(-1.02,2.5,.4),(1.04,2.9,.75))): K['l' if i==0 else f'l{i+1}']=leo.posa(i,{**andatura('passo',t*.9+f_),'t':t+f_,'vento':1.,'collo':-.10,'testaz':-.05*x,'bocca':.08+.35*ls(t,1.5+f_*.6,1.9+f_*.6)},(x,y0-y,0),yaw=-math.pi/2+.02*x)
            camera((.25,-5.2,.62),(0,0,1.0),mix(27,25,t/tr),t=t,luce=1.8,fuoco=5.4,f=26); erba(T,togli=[(0,-5.2,2.4)]+[(a_,b_*.6,.40) for a_ in(-1,0,1) for b_ in range(-6,7)])
        else:
            v=VEL['galoppo']; X=v*s; K['t']=tig.posa(0,{**andatura('galoppo',s+.1),'t':t,'bocca':.25,'testaz':.0},(X,0,0))
            for i,(x,y,f_) in enumerate(((-3.0,.1,.13),(-4.3,1.15,.31),(-4.9,-.75,.42))): K['l' if i==0 else f'l{i+1}']=leo.posa(i,{**andatura('galoppo',s+f_),'t':t+f_,'vento':2.,'bocca':.45},(X+x+.35*s*(1-.2*i),y,0))
            camera((X+5.6,-2.0,.95),(X-.2,.0,.86),mix(27,25,ls(s,0,2)),t=t,scossa=.02,luce=1.6,fuoco=5.0,f=30); erba(T,dx=X,togli=[(CAM_()[0],CAM_()[1],2.2)]+[(X+j*.6,0,.4) for j in range(-10,10)]); c=(X,0,0); E=[(tr+j*.17-.3,(v*(j*.17-.3)-(3.2 if j%2 else .5),.2*(-1)**j,.03),24,1.4) for j in range(15)]
    polvere(E,t,T,c); anelli(0,an[0]); anelli(1,an[1]); bpy.context.view_layer.update(); o={'flash':round(float(fl),2)}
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
