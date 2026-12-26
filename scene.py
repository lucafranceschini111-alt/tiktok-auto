from mondo import *
import mondo as W
P_=lambda t,k=1.,**x:{**fermo(t),'t':t,**x}
def su(k,t,ps,pd,**x):
    b=fermo(t); o=dict(t=t,pitch=1.05*k,dz=.03*k+b['dz']*(1-k),dx=.06*k,sch1=.12*k,sch2=.08*k,collo=-.50*k,testa=-.45*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=a,mix=ls(k,0,.35))
    o['ps']=dict(x=.04*k,z=0,a=0,y=.05*k); o['pd']=dict(x=.16*k,z=0,a=0,y=-.05*k); o.update(x); return o
def zampata(e):
    c=ls(e,-.30,-.06); g=ls(e,-.03,.13); r=ls(e,.22,.60); v0=np.array([.25,.75,-.4,.12]); v1=np.array([1.75,.95,.35,.45]); v2=np.array([.90,.05,-.55,-.35]); v=v0+(v1-v0)*c; v=v+(v2-v)*g; return v+(v0-v)*r
def gsu(k,t,ps=None,pd=None,**x):
    """gorilla in piedi"""
    b=fermo(t); g0=np.array([-.55,.55,-.1,.22,0]); o=dict(t=t,pitch=.80*k,dz=.02*k+b['dz']*(1-k),dx=.0,sch1=.10*k,sch2=.06*k,collo=-.38*k,testa=-.42*k)
    for n,a in(('as',ps),('ad',pd)): o[n]=dict(fk=g0 if a is None else a,mix=ls(k,0,.4))
    o['ps']=dict(x=-.02*k,z=0,a=0,y=.07*k); o['pd']=dict(x=.10*k,z=0,a=0,y=-.07*k); o.update(x); return o
def batti(t,f=5.2):
    """pugni sul petto alternati: (sinistra, destra)"""
    o=[]
    for g in(0,.5):
        q=(t*f/2+g)%1; c=1.4*(1-abs(math.cos(math.pi*q))**.7); o.append(np.array([-.60,1.74,.02,.51,.79])*(1-c)+np.array([-.10,.89,.74,.48,.55])*c)
    return o
def scena(n,t,d,T):
    gor,ors=W.gor,W.ors; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'
    for o in gor.o+ors.o: o.hide_render=True
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('arena',sole=(8.5,46,17)); W.ROC.hide_render=False; W.ROC.location=(.30,1.75,0); erba(T if n=='chi' else tt,togli=[(-.2,-.6,1.1),(-.5,-1.9,.8)])
        b=.32+.16*math.sin(tt*2.2); K['g']=gor.posa(0,{**gsu(.62,tt,bocca=b),'testaz':-.25,'colloz':-.15,'as':dict(fk=(-.25,.35,-.1,.30)),'ad':dict(fk=(-.25,.35,-.1,.30))},(.62,1.65,1.17),yaw=-1.95,sc=1.05)
        K['o']=ors.posa(0,P_(tt,bocca=.30+.16*math.sin(tt*2+1.3),testaz=.40,colloz=.25,collo=.02,testa=-.02,piega=.12),(-.42,-.75,0),yaw=-1.08,sc=1.08); z=mix(7.1,6.4,ls(tt,-3,3)); camera((.05,-z,1.20),(.05,0,1.50),25,t=tt,luce=1.6)
    elif n=='gorilla':
        g_=.78; v=VEL['passo']*g_; x=v*t; ambiente('giungla'); K['g']=gor.posa(0,{**andatura('passo',t+.3,g_),'t':t,'testaz':-.12*math.sin(t*1.2),'collo':-.04},(x-.9,0,0)); k=ls(t,.6,2.0); a=mix(-14,-62,k); r=mix(3.3,5.9,k); cx=mix(.55,.02,k)-.9; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.85,.95,k)),(x+cx,0,mix(1.08,.92,k)),mix(23,25,k),t=t,luce=2.8); erba(T,dx=x,togli=[(x-.8+j*.6,0,.5) for j in range(-2,5)]+[(CAM_()[0],CAM_()[1],2.6),(CAM_()[0]*.5+x*.5,CAM_()[1]*.5,1.4)]); c=(x-1,0,0)
    elif n=='petto':
        ambiente('giungla'); k=ls(t,.05,.60)*(1-ls(t,d-.35,d+.3)*.0); b=ls(t,.55,.75); s_,d_=batti(t-.6); g0=np.array([-.55,.55,-.1,.22,0]); ps=g0+(s_-g0)*b; pd=g0+(d_-g0)*b
        K['g']=gor.posa(0,gsu(k,t,ps,pd,bocca=.12+.42*b+.05*math.sin(t*17),testaz=.10*math.sin(t*5)),(-.15,0,0),yaw=-math.pi/2+.32); q=K['g']['petto']; av=U(.30,-1,.05)
        for j in range(8):
            e=t-.85-j*.38
            if 0<e<1.25: an[0].append(anello(q+av*(.15+e*1.7),av,.52+e*1.0,.042*(1-e/1.25)+.005,30))
        an[0]=an[0][:5]; camera((.55,-4.9,.72),(-.02,0,1.0),mix(24,21.5,u),t=t,luce=3.0,scossa=.008*b); erba(T,togli=[(0,0,1.3),(.55,-5.2,2.6),(.3,-2.6,1.2)])
    elif n=='denti':
        ambiente('giungla'); t1=1.08
        if t<t1:
            b=.06+.66*ls(t,.08,.45); K['g']=gor.posa(0,P_(t,bocca=b,testa=.10*ls(t,.05,.5),testaz=-.10),(0,0,0)); a=math.radians(mix(-34,-24,u)); r=mix(1.95,1.62,ls(t,0,1.1)); camera((.72+r*math.cos(a),r*math.sin(a),1.12),(.66,0,1.16),21,t=t,luce=2.4,f=30); erba(T,togli=[(0,0,3.6)])
        else:
            s=t-t1; m=.5+.5*math.sin(s*3.4-1.2); mo=ls(m,.45,.95); ma_=.06+.10*(.5+.5*math.sin(s*15))*(1-mo)+.30*mo*(1-ls(m,.9,1.)); sed=dict(t=t,pitch=.62,dz=-.30+.006*math.sin(t*2.4),sch1=.16,sch2=.10,collo=-.30,testa=-.36-.05*math.sin(s*3.4),testaz=.10*math.sin(s*.9),bocca=ma_,ps=dict(x=.30,z=.03,a=.35,y=.16),pd=dict(x=.36,z=.03,a=.35,y=-.16))
            sed['as']=dict(fk=np.array([-.30+.10*mo,1.45+.62*mo,.10,.18,.45*mo])); sed['ad']=dict(fk=(-.55,.55,-.1,.28,0)); K['g']=gor.posa(0,sed,(.1,0,0),yaw=-math.pi/2+.45); h=K['g']['manos']; ramo(h+A(0,-.05,.02),rz(.4)@ry(.55-.75*mo)@rx(.35),1.15,1-.55*ls(s,.3,3.4)); k=ls(s,0,3.4); camera((.75,mix(-4.5,-3.9,k),.95),(.06,0,.88),23,t=t,luce=2.9); erba(T,togli=[(0,0,1.1),(.75,-4.2,2.4),(.4,-2.2,1.1)])
    elif n=='orso':
        v=VEL['passo']; x=v*t; ambiente('bosco'); K['o']=ors.posa(0,{**andatura('passo',t),'t':t,'testaz':-.14*math.sin(t*1.2),'collo':-.05},(x-1.0,0,0),sc=1.08); k=ls(t,.6,2.0); a=mix(-14,-66,k); r=mix(3.9,7.0,k); cx=mix(1.0,.12,k)-1.0; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.85,1.0,k)),(x+cx,0,mix(1.05,.92,k)),mix(23,26.5,k),t=t,luce=1.6); erba(T,dx=x,togli=[(x-.8+j*.7,0,.55) for j in range(-2,5)]+[(CAM_()[0],CAM_()[1],2.4)]); c=(x-1,0,0)
    elif n=='artigli':
        t1=2.02
        if t<t1:
            ambiente('bosco'); q=ls(t,.0,.28)*(1-ls(t,.42,.56)); g=.5*(1-math.cos(max(0,t-.75)*5.5))*(t>.75); K['o']=ors.posa(0,{**P_(t,bocca=.15+.35*ls(t,.7,1.3),collo=-.28,testa=.05,testaz=-.22),'ad':dict(x=.10-.10*g*ls(t,.7,.9),z=.30*q,a=.35*q)},(0,0,0)); k=ls(t,.1,2.0); camera((mix(2.65,2.45,k),mix(-1.75,-1.45,k),.36),(.66,-.10,mix(.40,.36,k)),mix(26,23,k),t=t,luce=2.1,fuoco=2.35,f=26,scossa=.03*math.exp(-max(0,t-.54)*8)*(t>.54)); erba(T,togli=[(.8,-.4,1.9),(1.9,-1.3,2.0)])
        else:
            s=t-t1; ambiente('giungla'); K['g']=gor.posa(0,P_(t,bocca=.05,testaz=.10,colloz=.05,collo=.02),(.05,.80,0),yaw=-math.pi/2+.50); q=1-(1-ls(s,0,.5)); mano(t,(-.13,-.62,.66+.36*q),1.42,rz(.12)@ry(.10+.05*math.sin(s*2.2))); camera((.10,-2.55,1.05),(.02,0,1.12),mix(24,22,ls(s,0,2.6)),t=t,luce=2.2,fuoco=1.95,f=22); erba(T,togli=[(0,0,3.4)])
    elif n=='corsa':
        ambiente('bosco'); v=VEL['galoppo']; X=v*t-14.5; xo=X-3.0+1.7*ls(t,.2,1.7)+1.75*ls(t,1.6,3.8); K['o']=ors.posa(0,{**andatura('galoppo',t+.1),'t':t,'bocca':.22},(xo,.0,0),sc=1.08); xu=X-.15*ls(t,1.5,3.6); K['u']={'testa':corridore(t,xu,-1.02,0.)}; k=ls(t,0,3.4); a=math.radians(mix(-30,-52,k)); r=mix(6.6,6.4,k); camera((X+.0+r*math.cos(a),r*math.sin(a)-.4,.85),(X-.35,-.4,1.02),28.5,t=t,scossa=.018,luce=1.7,f=28); erba(T,dx=X,togli=[(CAM_()[0],CAM_()[1],2.4)]+[(X+j*.6,0,.45) for j in range(-10,10)]+[(X+j*.6,-1.02,.35) for j in range(-10,12)]); c=(X,0,0); E=[(j*.25-.6,(xo-X+v*(j*.25-.6)-14.5-.7,.15*(-1)**j,.03),22,1.4) for j in range(18)]
    elif n=='lotta':
        ambiente('bosco'); W.ERBA.hide_render=True; fiume(T); k=ls(t,-.4,.35); ps=zampata((t-.85)%1.5-.30 if t>.5 else -1); pd=zampata((t-1.60)%1.5-.30 if t>1.2 else -1); p2=zampata((t-1.25)%1.5-.30 if t>.9 else -1); p3=zampata((t-2.0)%1.5-.30 if t>1.6 else -1); o1=.05*math.sin(t*4.5)
        K['o']=ors.posa(0,su(k,t,ps,pd,bocca=.5,testaz=.12*math.sin(t*6)),(mix(-1.5,-.44,k)+o1,0,0),yaw=-.08); K['o2']=ors.posa(1,su(k*.97,t+.6,p2,p3,bocca=.42,testaz=.12*math.sin(t*5+2)),(mix(1.5,.44,k)+o1,.05,0),yaw=math.pi+.08)
        for i,(t0,x0,y0,vx,du) in enumerate(((.35,-1.25,-1.15,1.15,1.05),(1.65,1.30,-1.35,-1.10,1.05),(2.85,-.95,-1.7,1.0,1.1))):
            e=(t-t0)/du
            if -.05<e<1.05: salmone(i,(x0+vx*e*du*.9,y0,.02+3.6*e*(1-e)*.95),math.atan2(3.6*.95*(1-2*e),abs(vx)*.9*du)*.85,0 if vx>0 else math.pi,t)
            E+= [(t0-.02,(x0,y0,.18),26,1.7),(t0+du-.08,(x0+vx*du*.9,y0,.18),26,1.7)]
        for j in range(8): E.append((.15+j*.5,(-.9 if j%2 else .9,-.2,.2),24,1.5))
        tinta='#eaf7ff'; a=math.radians(mix(-101,-80,u)); camera((7.0*math.cos(a),7.0*math.sin(a),1.05),(0,0,1.10),26,t=t,luce=1.7)
    elif n=='scontro':
        ambiente('arena',sole=(4.5,46,14)); tc=1.35; s=max(0,t-tc); g_=.92; v=VEL['carica']*g_
        if t<tc: xl=-3.3; pl=P_(t,bocca=.15+.35*ls(t,.8,1.3),collo=-.05-.10*ls(t,.8,1.3),dz=-.03-.06*ls(t,.9,1.3),testa=.05)
        else: a_=ls(s,0,.35); xl=-3.3+v*(s-.16*(1-math.exp(-s/.16))); pl={**andatura('carica',s+.12,(.35+.65*a_)*g_),'t':t,'bocca':.62+.06*math.sin(t*31),'collo':-.06,'testa':.10}
        K['g']=gor.posa(0,pl,(xl,0,0),sc=1.04); xt=1.9 if t<tc else 60.; K['o']=ors.posa(0,P_(t,bocca=.30,collo=-.08,dz=-.08,testa=.08),(xt,0,0),yaw=math.pi,sc=1.08)
        if t<tc: k=ls(t,0,1.3); camera((mix(-7.0,-6.4,k),-1.85,1.50),(-1.75,-.05,.98),24,t=t,fuoco=4.4,luce=1.6,f=26); cx=-3.3
        else: k=ls(s,0,1.6); a=math.radians(mix(-28,-50,k)); camera((xl+.35+5.0*math.cos(a),5.0*math.sin(a),.60),(xl+.20,0,.90),24.5,t=t,scossa=.03,luce=2.0); cx=xl
        erba(T,dx=cx,togli=[(CAM_()[0],CAM_()[1],2.0)]+[(cx+j*.6,0,.38) for j in range(-3,9)]); P=.46; E=[(tc+j*P/2,(-3.3+v*max(0,j*P/2-.14)-.4,.1*(-1)**j,.03),34,1.5) for j in range(9)]; c=(cx,0,0)
    elif n=='zampe':
        ambiente('arena',sole=(4.5,46,14)); h1,h2=1.55,2.22; k=ls(t,.10,.75); a1=zampata(t-h1) if abs(t-h1)<.7 else zampata(-1); a2=zampata(t-h2) if t>h2-.45 else zampata(-1); r1=max(0,t-h1); r2=max(0,t-h2); q=(1-math.exp(-r1*6))*.5+(1-math.exp(-r2*6))*.5; im=math.exp(-r1*7)*(r1>0)+math.exp(-r2*6)*(r2>0)
        K['o']=ors.posa(0,su(k,t,a1,a2,bocca=.60,testa=-.52*k),(mix(2.0,.92,k)-.12*q,0,0),yaw=math.pi+.10,sc=1.08); f_=ls(t,0,.70); kl=ls(t,.55,1.15)*(1-.35*ls(r2,0,.4)); alza=ls(t,.75,1.25)*(1-ls(r1,0,.25)); g0=np.array([-.55,.55,-.1,.22,0]); g1=np.array([1.35,.55,.2,.35,0]); gb=g0+(g1-g0)*alza; pl=gsu(kl,t,gb,gb*np.array([1,1.1,1,1,1.]),bocca=.60,testaz=.75*(math.exp(-r1*3)*(r1>0)*min(1,r1/.06))-.95*(math.exp(-r2*1.3)*(r2>0)*min(1,r2/.06)),testax=.40*im,roll=-.10*im)
        K['g']=gor.posa(0,pl,(mix(-3.0,.02,f_)-.42*q,-.05,0),yaw=-.06,sc=1.04); a=math.radians(mix(-84,-100,u)); camera((6.9*math.cos(a),6.9*math.sin(a),.95),(.08,0,1.10),mix(27.5,25.0,u),t=t,scossa=.05*im,luce=1.7); erba(T,togli=[(0,0,1.4)]); E=[(h1,(-.15,-.1,1.45),70,2.2),(h2,(-.25,-.1,1.35),80,2.6),(.2,(1.2,0,.05),40,1.4),(.6,(-1.0,0,.05),40,1.4)]; fl=max(0,1-r1/.10)*(r1>0)+max(0,1-r2/.10)*(r2>0)
    elif n=='vince':
        tr=2.0; ambiente('arena',sole=(3.4,46,17)); v=VEL['passo']; tw=min(t,1.7); x=v*tw*.9; k=ls(t,tr-.15,tr+.35); g=ls(t,tr+.05,tr+.35); p=andatura('passo',tw*.9) if t<tr-.15 else su(k,t,(.35+.25*math.sin(t*5),.70,.2,.45),(.35+.25*math.sin(t*5+1),.70,.2,.45)); K['o']=ors.posa(0,{**p,'t':t,'bocca':.68*g+.03*math.sin(t*37)*g,**({'collo':-.02} if t<tr-.15 else {})},(0,1.45-x+.35*k,0),yaw=-math.pi/2+.16,sc=1.08); camera((.42,-5.0,mix(.62,.55,k)),(.0,0,mix(1.02,1.28,k)),25,t=t,luce=2.0,scossa=.010*g,fuoco=float(np.linalg.norm(A(.42,-5.,.6)-K['o']['naso']))); erba(T,togli=[(0,2-j*.6,.6) for j in range(8)]+[(.4,-5.0,2.3)])
        for j in range(4):
            e=t-tr-.25-j*.3
            if 0<e<1.1: av=U(.10,-1,.10); an[0].append(anello(K['o']['bocca']+av*(.1+e*1.2),av,.42+e*1.1,.040*(1-e/1.1)+.005,30))
    elif n=='vero':
        ambiente('spazio'); k=ls(t,.0,2.3); a=mix(-150,-38,k)+3*math.sin(t*.5); C_=A(0,0,1.25); R=globo(a,C_,.36); p1,M1=sul_globo(R,3,20,C_); p2,M2=sul_globo(R,50,-108,C_); s1=ls(t,1.2,1.9); s2=ls(t,1.2,1.9); b1=ls(t,2.4,2.7)*(1-ls(t,3.7,4.0)); s_,d_=batti(t); g0=np.array([-.55,.55,-.1,.22,0])
        sal=lambda t0:max(0,math.sin((t-t0)*9))*.05*(ls(t,t0,t0+.1)*(1-ls(t,t0+1.0,t0+1.1)))
        K['g']=gor.posa(0,gsu(.95,t,g0+(s_-g0)*b1,g0+(d_-g0)*b1,bocca=.05+.35*b1),p1,0,.60*max(.02,s1),M1@rz(1.05)); K['o']=ors.posa(0,su(.55*ls(t,3.9,4.2)*(1-ls(t,5.2,5.6)),t,(.2,.7,.1,.3),(.2,.7,.1,.3),bocca=.05+.5*ls(t,4.0,4.3)*(1-ls(t,5.1,5.5)),collo=.02),p2,0,.50*max(.02,s2),M2@rz(2.05)); ta,tb=2.42,3.90
        if t<ta: camera((0,-9.2,1.9),(0,0,1.40),mix(28,26,ls(t,0,ta)),t=t,luce=1.9,f=60,mano=.6)
        else:
            p,M=(p1,M1) if t<tb else (p2,M2); up=M[:,2]; e=(t-ta) if t<tb else (t-tb); q=p+up*(.42 if t<tb else .36); camera(q+A(0,-5.2,0)+up*.55,q,mix(13.8,12.2,min(1,e/1.6)),t=t,luce=2.6,f=60,mano=.4,roll=math.atan2(-up[0],up[2]))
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
