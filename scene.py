from mondo import *
import mondo as W
P_=lambda t,k=1.,**x:{**fermo(t),'t':t,**x}
C_=lambda t0,**x:{**fermo_c(t0),**x}
SG,SC=.86,.96   # scala del giaguaro e del caimano
def rec_m(g):
    """punto in cui il tronco era stretto tra i denti"""
    _,k=felini.vertici(g.D,P_(3.24,bocca=.40,testaz=-.10,testa=-.06,collo=-.03),(0,0,0),0,1.); return k['zanna']*.42+k['bocca']*.58
def nuca(k,p,loc,yaw,sc): # punto dietro la testa del caimano
    v,K=W.cai.D.vertici(p,loc,yaw,sc); return K['fronte']*.80+K['spalla']*.20
def scena(n,t,d,T):
    gia,cai=W.gia,W.cai; K={}; E=[]; u=t/d; an=[[],[]]; c=(0,0,0); fl=0; tinta='#d9b27a'; SP='#e9fff6'
    for o in gia.o+cai.o: o.hide_render=True
    W.NIN.location=(0,0,0)
    if getattr(cai,'sporco',0) and n not in('corazza','denti'): colora(cai.o[0],cai.c); cai.sporco=False
    LIB=lambda X:[(X+q*1.1,w,1.0) for q in range(-5,6) for w in(-2.2,-1.1,0.,1.1)]
    TR=dict(tinta='#3f6f86',schiuma='#ffe2c0')
    if n in('chi','fine'):
        tt=t if n=='chi' else t-d; ambiente('tramonto',sole=(8.5,46,18)); W.ROC.hide_render=False; W.ROC.location=(.42,1.65,.0); W.ERBA.location=(0,8.2,0); erba(tt); fiume(tt+3,**TR,urti=[(-.2,-1.0,tt+3-(tt*1.0)%1.6,.35)])
        b=.30+.16*math.sin(tt*2.2); K['g']=gia.posa(0,P_(tt,bocca=b,testaz=-.42,colloz=-.24,collo=-.10,testa=-.10+.03*math.sin(tt*2.2),piega=-.18),(.72,1.65,1.17),yaw=-1.98,sc=1.0)
        K['c']=cai.posa(0,{**nuota_c(tt,.5),'pitch':.20,'collo':.10,'testa':.20,'testaz':.16,'bocca':.62+.10*math.sin(tt*2.6+1)},(-.62,-1.0,-.06),yaw=-.92,sc=1.30); z=mix(7.1,6.4,ls(tt,-3,3)); camera((.05,-z,1.35),(.05,0,1.42),25,t=tt,luce=1.7)
    elif n=='giag':
        v=VEL['passo']*SG; x=v*t; ambiente('giungla'); K['g']=gia.posa(0,{**andatura('passo',t+.3),'t':t,'testaz':-.14*math.sin(t*1.2),'collo':-.12},(x-1.0,0,0),sc=SG); k=ls(t,.6,2.0); a=mix(-10,-60,k); r=mix(3.1,5.5,k); cx=mix(.86,.0,k)-1.0; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.65,.85,k)),(x+cx,0,mix(.92,.78,k)),mix(23,26,k),t=t,luce=1.9); erba(T,dx=x,togli=[(x-.8+j*.6,0,.5) for j in range(-2,5)]+[(CAM_()[0],CAM_()[1],2.4)]); c=(x-1,0,0)
    elif n=='nuota':
        ambiente('riva'); W.ERBA.location=(0,8.2,0); v=1.05; X=v*t-2.4; tp=2.75; g=ls(t,tp-.15,tp+.10)*(1-ls(t,tp+.35,tp+.75)); e=(t-tp+.45)/1.05
        K['g']=gia.posa(0,{**andatura('passo',t*1.5),'t':t,'pitch':.13+.10*g,'dz':.03*math.sin(t*5.2),'collo':-.10+.25*g,'testa':-.02+.02*math.sin(t*5.2),'bocca':.08+.62*g,'testaz':-.10*math.sin(t*1.4),'coda':.35},(X-.4+.35*g,0,-.68+.10*g),sc=.92)
        if 0<e<1: salmone(0,(X+1.05+.55*e,-.10,.05+3.3*e*(1-e)*.92),math.atan2(3.3*.92*(1-2*e),.55+1.05)*.8,0.,t)
        fiume(T,x0=X,ndx=0.,urti=[(v*q-2.4+.45,-.05,T-t+q,.75) for q in np.arange(max(-2,math.floor((t-2.2)/.30)*.30),t,.30)]); q_=int(t/.12); E=[(j*.12,(v*j*.12-2.4+.62,-.15 if j%2 else .15,.18),14,.85) for j in range(max(0,q_-10),q_+1)]+[(tp-.45,(v*tp-2.4+.7,-.1,.2),40,1.7),(tp+.55,(v*tp-2.4+1.7,-.1,.2),40,1.7)]; tinta=SP
        a=math.radians(mix(-44,-64,ls(t,0,3.))); r=mix(4.6,5.0,u); camera((X+.45+r*math.cos(a),r*math.sin(a),mix(.95,.80,u)),(X+.25,0,.40),21.5,t=t,luce=1.9,f=24); erba(T); c=(X,0,0)
    elif n=='morso':
        ambiente('giungla'); t1=1.62
        if t<t1:
            b=.08+.62*ls(t,.10,.75); sn=1.24; r1=max(0,t-sn); b*=1-ls(t,sn-.07,sn); im=math.exp(-r1*9)*(r1>0); K['g']=gia.posa(0,P_(t,bocca=b,testa=.12*ls(t,.1,.8)*(1-ls(t,sn-.07,sn)),testaz=-.12,collo=-.02),(0,0,0)); a=math.radians(mix(-40,-28,u*2.5)); r=mix(2.0,1.62,ls(t,0,1.3)); camera((1.16+r*math.cos(a),r*math.sin(a),1.05),(1.12,0,1.14),22,t=t,luce=2.0,f=30,scossa=.03*im); av=U(.86,-.5,.05)
            if 0<r1<.6: an[0].append(anello(K['g']['zanna']+av*.12,av,.10+r1*1.5,.05*(1-r1/.6)+.004,30))
        else:
            s=t-t1; tk=1.62; r1=max(0,s-tk); str_=ls(s,.25,tk)*(s<tk); im=math.exp(-r1*7)*(r1>0); tr=.02*str_*math.sin(s*55); K['g']=gia.posa(0,P_(t,bocca=.40*(1-ls(r1,0,.05))+.50*ls(r1,.45,.75)*(1-ls(r1,1.2,1.5)),testaz=-.10+tr*2+.10*math.sin(s*3)*(s<tk),testax=.10*math.sin(s*6)*str_,testa=-.06*str_+.10*ls(r1,.4,.7),collo=-.03),(0,0,0)); m=(K['g']['zanna']*.42+K['g']['bocca']*.58); m0=m if s<tk else rec_m(gia); tronco(m0+A(-.035,0,.0),r1,rx(.10*math.sin(s*6)*str_)); a=math.radians(mix(-30,-22,ls(s,0,3))); r=mix(2.75,2.45,ls(s,0,tk)); camera((1.12+r*math.cos(a),r*math.sin(a),1.12),(1.06,0,1.10),24,t=t,luce=2.0,f=30,scossa=.006*str_+.05*im); E=[(t1+tk,tuple(m0+A(0,q*.05,0)),45,1.5) for q in(-1,1)]; tinta='#e2bd86'; fl=max(0,1-r1/.08)*(r1>0)
        erba(T,togli=[(0,0,3.6)])
    elif n=='caim':
        ambiente('riva'); W.ERBA.location=(0,0,0); v=VELC*SC; x=v*t; K['c']=cai.posa(0,{**cammina(t),'bocca':.06+.05*math.sin(t*1.5)},(x-.5,0,0),sc=SC); k=ls(t,.35,1.5); a=mix(-16,-50,k); r=mix(2.3,5.2,k); cx=mix(1.05,.12,k)-.5; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(.55,1.75,k)),(x+cx,0,mix(.40,.38,k)),mix(23,27.5,k),t=t,luce=1.9); fiume(T,y0=6.6,z0=-.10,nin=True,da=2.3); W.NIN.location=(0,1.2,0); erba(T,togli=LIB(x)+[(CAM_()[0],CAM_()[1],2.4)]+[(q*1.0,3.6+w,1.0) for q in range(-6,7) for w in(0,1.2,2.4,3.4)]); c=(x,0,0)
    elif n=='denti':
        ambiente('riva'); tc,tg=3.05,3.45; o=ls(t,.10,.75); b=.10+.66*o+.02*math.sin(t*3); k=ls(t,2.2,2.75); cad=max(0,t-tc); cr=ls(t,tg,tg+.55); K['c']=cai.posa(0,C_(t,bocca=b,testa=.30*o,collo=.10*o,testaz=-.05),(0,0,0),sc=1.25,dente=(0,1.) if t<tc else (4.6*cad*cad+.02,0.) if t<tg else (0,max(.02,cr))); g_=ls(t,tg,tg+.3)*(1-ls(t,4.3,4.6)*.4); cc=cai.c.copy(); cc[cai.D.den]=cc[cai.D.den]*(1-g_)+lin('#ffc21f')*g_; colora(cai.o[0],cc); cai.sporco=True; z_=K['c']['zanna']; h=K['c']['naso']; f0=A(1.18,0,.60); f1=z_+A(-.06,-.02,-.005); a=math.radians(mix(mix(-52,-34,ls(t,0,2.2)),-58,k)); r=mix(mix(2.9,2.35,ls(t,0,1.4)),1.30,k); p=f0*(1-k)+f1*k; camera(p+A(r*math.cos(a),r*math.sin(a),mix(.10,-.02,k)),p,mix(26,20,k),t=t,luce=2.3,f=30,mano=mix(1,.4,k),fuoco=mix(r*.9,r,k)); erba(T,togli=[(0,0,3.8)]); fiume(T,y0=7.4,z0=-.10,nin=False,da=3.0)
    elif n=='corazza':
        ambiente('riva'); K['c']=cai.posa(0,C_(t,bocca=.05,testaz=.06*math.sin(t*1.2),codaamp=.16),(0,0,0),sc=SC); k=ls(t,0,3.0); xx=mix(-1.25,.45,k); camera((xx+.55,mix(-1.75,-1.45,k),mix(1.95,1.75,k)),(xx+.10,.05,.34),25,t=t,luce=1.9,f=26); x=cai.D.P[:,0]; pa=cai.D.parte; b=np.exp(-((x-mix(-1.7,1.3,ls(t,.25,1.35)))/.16)**2)*(pa>=50); pu=(pa>=50)*(ls(t,1.5,1.75)*(.45+.35*math.sin((t-1.5)*9))); g=np.clip(b*1.0+pu*.8,0,1)[:,None]; colora(cai.o[0],np.clip(cai.c*(1-g*.75)+lin('#ffd23f')*g*.95,0,1)); cai.sporco=True; erba(T,togli=LIB(0)+[(CAM_()[0],CAM_()[1],1.6),(xx,-1.0,.9)]); fiume(T,y0=6.6,z0=-.10,nin=False,da=2.0)
    elif n=='occhi':
        ambiente('riva'); W.ERBA.location=(0,8.2,0); tb=2.78; s=max(0,t-tb); l=ls(s,0,.26); y0=1.10-.42*min(t,tb); fa={**nuota_c(t,.35)}; fa.update(pitch=.10+.16*l,collo=.05+.06*l,testa=-.03+.14*l,bocca=.72*ls(s,.02,.20)+.05*math.sin(t*20)*l)
        K['c']=cai.posa(0,fa,(.03,y0-.80*l,-.375+.16*l),yaw=-math.pi/2+.10*(1-l)+.05,sc=1.15); fiume(T,urti=[(.03,y0-1.2,T-(t%1.1),.30*(1-l))]+[(0,-.9,T-s,1.3)]*(s>0)); camera((.10,-3.6,.46),(0,0,mix(.26,.44,l)),mix(20,23,l),t=t,luce=2.0,f=26,fuoco=float(np.linalg.norm(A(.1,-3.6,.46)-K['c']['occhio'])),scossa=.03*math.exp(-s*4)*(s>0)); erba(T); tinta=SP; E=[(tb,(.25*q,y0-1.35,.2),60,2.3) for q in(-1,1)]
    elif n=='scontro':
        ambiente('tramonto',sole=(5.2,46,14)); W.ERBA.location=(0,8.2,0); W.ROC.hide_render=False; W.ROC.location=(-2.35,.25,0); ta=1.30; tj=2.95; s=max(0,t-tj); xc=.62; pc={**nuota_c(t,.35),'pitch':.05,'bocca':.04}; K['c']=cai.posa(0,pc,(xc if t>=ta else 2.3+.25*t,0,-.045),yaw=.06,sc=SC)
        if s<=0: cr=ls(t,1.4,2.3); w=math.sin(t*3.2)*.5*(t<2.2); an_=ls(t,2.55,2.9); K['g']=gia.posa(0,{**P_(t),'dz':-.10-.20*cr-.05*an_,'pitch':-.06*cr-.05*an_,'collo':-.22-.05*cr,'testa':.02+.10*cr-.12,'bocca':.05+.10*cr,'coda':.15,'codaamp':.32,'codav':5.,'as':dict(x=.10*cr+.05*w,z=.05*max(0,w),a=0),'ad':dict(x=.02-.05*w,z=.05*max(0,-w),a=0),'ps':dict(x=.16*cr,z=0,a=0),'pd':dict(x=.10*cr,z=0,a=0)},(-2.35+.16*ls(t,1.3,2.4),.10,1.17),yaw=0,sc=SG)
        else:
            q=min(1,s/1.28); e=ls(s,0,.24); K['g']=gia.posa(0,dict(t=t,dz=-.30*(1-e),pitch=.30*(1-e*.0)-.85*q,sch1=.10,sch2=.08,collo=-.16,testa=.04,bocca=.72*ls(s,.05,.35),coda=.5,**{'as':dict(fk=(1.20+.2*math.sin(s*9),.35,.45,.18),mix=e),'ad':dict(fk=(1.0,.45,.45,.18),mix=e),'ps':dict(fk=(-1.05,-.35,-.75,.06),mix=e),'pd':dict(fk=(-.85,-.45,-.75,.06),mix=e)}),(-2.19+2.50*q,.10-.10*q,1.17-1.42*q*q+1.9*q*(1-q)),yaw=0,sc=SG)
        fiume(T,**TR,urti=[(xc+1.2,0,T-(t%1.2),.25)]); 
        if t<ta: k=ls(t,0,1.3); camera((mix(-5.0,-4.7,k),-1.0,mix(3.55,3.40,k)),(-.45,.05,.62),27,t=t,fuoco=3.6,luce=1.7,f=24)
        else: k=ls(t,tj-.10,tj+1.15); cx=mix(-1.05,.45,k); a=math.radians(-84); r=mix(6.2,6.0,ls(t,ta,d)); camera((cx+.55+r*math.cos(a),r*math.sin(a),mix(1.35,1.15,k)),(cx,0,mix(1.18,.86,k)),27,t=t,luce=1.8,scossa=.012*k)
        E=[(tj,(-1.9,0,1.2),35,1.2)]; erba(T)
    elif n=='attacco':
        ambiente('tramonto',sole=(4.0,46,13)); W.ERBA.location=(0,8.2,0); tm=.34; ar=1-ls(t,0,.26); r1=max(0,t-tm); im=math.exp(-r1*6)*(r1>0); lo=ls(t,tm,.6)*(1-ls(t,1.7,2.6)); w=t*13; roll=.42*lo*math.sin(w*.62); xc=.10*lo*math.sin(w*.4); pc={**nuota_c(t,.3),'roll':roll,'piega':.38*lo*math.sin(w*.55),'pitch':.05+.06*lo*math.sin(w*.5),'bocca':.05+.50*lo*(.6+.4*math.sin(w*.8)),'testaz':.12*lo*math.sin(w*.6),'codaamp':.10+.30*lo,'codav':9. if lo>.02 else 2.,'coda':.12*lo}; lc=A(xc,0,-.045-.03*ls(t,2.,2.8)); K['c']=cai.posa(0,pc,lc,yaw=.06,sc=SC); nu=nuca(0,pc,lc,.06,SC)
        pg=dict(t=t,pitch=-.05+.03*lo*math.sin(w*.5),collo=-.62,testa=-.30+.05*lo*math.sin(w*.7),testaz=.10*lo*math.sin(w*.6),testax=roll*.6,roll=roll*.35,bocca=.55*(1-ls(t,tm-.05,tm+.03))+.20,coda=.35,codaamp=.3,codav=6,dz=-.02,**{'as':dict(x=.10,z=.10,a=0,y=.12),'ad':dict(x=.10,z=.10,a=0,y=-.12)}); _,Kg=felini.vertici(gia.D,pg,(0,0,0),-.03,SG); m=(Kg['zanna']+Kg['bocca'])/2; lg=nu+A(-.02,0,-.03)-m; lg=lg+A(-.75,0,.75)*ar; K['g']=gia.posa(0,pg,lg,yaw=-.03,sc=SG)
        q_=int(t/.22); fiume(T,**TR,onde=1+.8*lo,urti=[(.1,0,T-t+.12,1.5)]+[(.5 if j%2 else -1.2,.15*(-1)**j,T-t+.35+j*.22,.8*max(0,1-j*.11)) for j in range(9)]); E=[(.10,(.35*q,-.2,.2),70,2.6) for q in(-1.5,1.5)]+[(.45+j*.24,((-1.35 if j%2 else .95),-.15,.2),26,2.0-.15*j) for j in range(8)]; tinta='#ffe9cf'; fl=max(0,1-r1/.09)*(r1>0); a=math.radians(mix(-66,-50,u)); r=mix(5.0,4.2,ls(t,0,2.8)); camera((.35+r*math.cos(a),r*math.sin(a),mix(1.25,1.0,u)),(.48,0,.55),24,t=t,luce=1.9,scossa=.05*im+.012*lo); erba(T)
    elif n=='vince':
        ambiente('tramonto',sole=(3.0,46,13.5)); W.ERBA.location=(0,8.2,0); W.ROC.hide_render=False; W.ROC.location=(0,.1,0); tr=1.02; g=ls(t,tr,tr+.30)*(1-ls(t,d-.35,d)*.0); K['g']=gia.posa(0,P_(t,bocca=.08+.64*g+.03*math.sin(t*40)*g,collo=.10*g-.10*(1-g),testa=.16*g,sch2=.05*g,testaz=-.35,colloz=-.15,coda=.1),(-.34,.1,1.17),yaw=-.66,sc=.95); q=K['g']['bocca']; av=U(.70,-.66,.24)
        for j in range(5):
            e=t-tr-.22-j*.30
            if 0<e<1.4: an[0].append(anello(q+av*(.25+e*2.2),av,.14+e*.95,.052*(1-e/1.4)+.006,30))
        fiume(T,**TR); camera((1.6,-5.4,1.35),(.16,0,1.72),mix(26,22.5,u),t=t,luce=1.9,scossa=.012*g); erba(T)
    elif n=='vero':
        ta=2.16
        if t<ta:
            ambiente('spazio'); k=ls(t,.0,1.25); G_=A(0,0,1.25); R=globo(mix(80,-14,k),G_,.10); p1,M1=sul_globo(R,-13,-56,G_); s1=ls(t,.75,1.25); K['g']=gia.posa(0,P_(t,bocca=.05+.5*ls(t,1.35,1.6),testaz=-.45,collo=-.05),p1,0,.50*max(.02,s1),M1@rz(.55)); up=M1[:,2]; q=G_*(1-k)+(p1+up*.22)*k; ro=math.atan2(-up[0],up[2])*k; camera(q+A(0,mix(-9.0,-6.0,k),0)+(up*.95*k+A(0,0,.4)*(1-k)),q,mix(27,17,k),t=t,luce=2.4,f=60,mano=.4,roll=ro)
        else:
            s=t-ta; ambiente('riva'); T0=VEL['passo']*SG*.62; X=T0*s; pg={**andatura('passo',9-s*.62,.9),'t':t,'collo':-.70,'testa':-.22+.03*math.sin(s*6),'testaz':.06*math.sin(s*5),'bocca':.24,'dz':-.09,'pitch':-.03,'coda':.12}; K['g']=gia.posa(0,pg,(X+.95,0,0),yaw=math.pi,sc=SG); m=(K['g']['zanna']+K['g']['bocca'])/2; pc=C_(0.,t=t,bocca=.10,piega=.05*math.sin(s*5),codaamp=.10,codav=3.,pitch=.10,**{'as':dict(fk=(-1.2,-.2,-.3,-.1)),'ad':dict(fk=(-1.2,-.2,-.3,-.1)),'ps':dict(fk=(-1.1,-.4,-.6,-.1)),'pd':dict(fk=(-1.1,-.4,-.6,-.1))}); nu=nuca(0,pc,(0,0,0),0.,SC); lc=m-nu+A(0,0,.035); K['c']=cai.posa(0,pc,lc,yaw=0.,sc=SC); fiume(T,x0=X,y0=6.6,z0=-.10,nin=False,da=1.6); a=math.radians(mix(-138,-116,ls(s,0,3.7))); r=mix(4.8,5.3,ls(s,0,3.7)); camera((X+.36+r*math.cos(a),r*math.sin(a),1.45),(X+.36,0,.55),29.5,t=t,luce=1.9); erba(T,dx=X,togli=LIB(X)+[(CAM_()[0],CAM_()[1],2.4)]+[(q*1.0,3.6+w,1.0) for q in range(-6,7) for w in(0,1.2,2.4,3.4)]); E=[(ta+j*.28,(T0*j*.28-1.3,-.1,.04),12,.7) for j in range(14)]; c=(X,0,0)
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
