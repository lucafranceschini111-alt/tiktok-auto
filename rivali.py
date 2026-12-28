"""Cobra reale e mangusta indiana a cubetti. Muso verso +x, terra a z=0. 1 unita' = 30 cm veri (cobra accorciato)."""
from bestioni import *
class Serpe:
    """corpo che scorre lungo una curva: C = punti dalla coda alla testa"""
    L=9.0; V=.034
    def raggio(s,q): return np.interp(q,[0,.12,.5,1.4,2.4,4.2,6.0,7.6,8.6,9.0],[.105,.108,.115,.135,.168,.182,.165,.110,.055,.018])
    def capp(s,q): u=np.clip((q-.06)/1.34,0,1); return .285*np.sin(np.pi*u**.78)**.85
    def __init__(f):
        V=f.V; r=np.random.default_rng(3); P=[];C=[];SL=[]; W0=[]; n=int(f.L/V); oc,cr,sc_=lin('#6a5f2e'),lin('#f2dc9a'),lin('#2a2412')
        for j in range(n):
            q=j*V; R=float(f.raggio(q)); w=R+float(f.capp(q)); k=int(w/V+1.5); h=int(R/V+1.5); Y,Z=np.meshgrid(np.arange(-k,k+1)*V,np.arange(-h,h+1)*V,indexing='ij'); pl=float(f.capp(q))>.02
            on=(np.hypot(Y/R,Z/(R*.94))<=1.02)
            if pl: on|=(abs(Y)<=w)&(abs(Z+.10*(Y/w)**2*.6)<=np.maximum(V*.8,.062*(1-(abs(Y)/w)**2)))
            p=np.pad(on,1); vis=on&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2]); 
            if j==n-1 or j==0: vis=on
            y,z=Y[vis],Z[vis]; m=len(y); nr=rumore(np.full(m,q*7),y*14+9,z*14+9); nf=rumore(np.full(m,q*30),y*30+9,z*30+9); an=np.arctan2(z,abs(y)+1e-6); passo=.47; fa=((q+.75*abs(y)*(1 if pl else 1.1)-.06*np.sin(an))/passo)%1; ch=(fa<.17)&(z>-R*.35)&(q>.95)
            col=np.tile(oc,(m,1))*(.62+.75*nf[:,None]); sq=((j+np.round(y/V).astype(int))%2==0); col[sq]*=.84; bo=((fa<.24)|(fa>.96))&~ch&(z>-R*.35)&(q>.95); col[bo]*=.55; col[ch]=(cr*(.78+.35*nf[:,None]))[ch]
            pa=(z<-R*.38)|(pl&(z<-.012-.10*(y/w)**2*.6)); cp=lin('#f0c264')*(1-np.clip((q-.7)/1.6,0,1))+lin('#cfc08e')*np.clip((q-.7)/1.6,0,1); col[pa]=(cp*(.80+.30*nf[:,None]))[pa]; li=pa&(j%3==0); col[li]*=.80
            fas=pa&(((q>.60)&(q<.72))|((q>.92)&(q<1.06))|((q>1.30)&(q<1.46))); col[fas]=(lin('#3b2c16')*(.8+.5*nf[:,None]))[fas]
            P.append(np.c_[y,z]); C.append(col); SL.append(np.full(m,j)); W0.append(np.full(m,R/w))
        f.yz=np.concatenate(P); f.sl=np.concatenate(SL); f.kw=np.concatenate(W0); cb=np.concatenate(C); f.nb=len(cb); f.n=n; H=[]
        # testa: larga, piatta, sopracciglia cattive
        V=.0165; P=griglia((-.08,-.20,-.14),(.52,.20,.18),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,46)
        cr_=ell(P,(.10,0,.028),(.185,.158,.092)); mu=ell(P,(.30,0,.012),(.190,.112,.072)); pu=ell(P,(.415,0,.006),(.075,.088,.060)); gu=ell(Pa,(.09,.090,-.005),(.14,.078,.070)); so=ell(Pa,(.255,.088,.070),(.085,.030,.022)); oc_=ell(Pa,(.265,.098,.040),(.040,.024,.030)); nk=ell(P,(-.05,0,.0),(.10,.112,.098)); F=np.minimum.reduce([cr_,mu,pu,gu,so,oc_,nk]); on=(F<=1)&((z>-.022)|(x<.02))
        h=np.clip((z+.01)/.07,0,1)[...,None]; col=(lin('#8a7438')*(1-h)+lin('#5f5429')*h)*(.72+.5*nf[...,None]); gr=(abs(np.sin(x*34+1))<.16)|(ay<.007)&(x<.30)|(abs(np.sin(ay*40))<.10)&(x<.24); col[gr&(z>.02)]*=.58; lb=(z<.004)&(x>.08); col[lb]=(lin('#e8cf86')*(.8+.3*nf[...,None]))[lb]; col[lb&(abs((x%.058)-.029)<.007)]*=.55; b=(so<1.1); col[b]=(lin('#3c3418')*(.8+.4*nf[...,None]))[b]; col[(x<.0)&(z<-.03)]=lin('#f0c264')
        e=np.hypot(x-.268,(z-.036)*1.05); la=ay>.090; col[la&(e<.040)]=lin('#120d06'); col[la&(e<.030)]=lin('#ffb400'); col[la&(e<.0165)]=lin('#050302'); col[la&(np.hypot(x-.277,z-.046)<.0085)]=lin('#fffdf0'); col[(np.hypot(x-.445,z-.022)<.013)&(ay>.045)]=lin('#0c0804'); de=(z<-.022+V*1.1)&(x>.06)&(ell(P,(.27,0,0),(.19,.090,.2))<1); col[de]=lin('#e8929a'); k=pelle(on); H.append((P[k],col[k],30,V))
        P=griglia((-.02,-.18,-.12),(.50,.18,-.01),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,46); on=(np.minimum(ell(P,(.12,0,-.024),(.17,.130,.058)),ell(P,(.29,0,-.024),(.165,.092,.044)))<=1)&(z<-.024); col=lin('#f0d48c')*(.80+.28*nf[...,None]); t=z>-.024-V*1.2; col[t&(ell(P,(.24,0,0),(.19,.080,.3))<1)]=lin('#d97a86'); k=pelle(on); H.append((P[k],col[k],31,V))
        Q=[(.375-h*.006-h*h*.0009,sg*(.052),-.026-h*.0105) for sg in(1,-1) for h in range(9)]+[(.375+.010,sg*.052,-.026-h*.0105) for sg in(1,-1) for h in range(5)]; H.append((np.array(Q),np.tile(lin('#fffdf2'),(len(Q),1)),33,.0125))
        Q=[(i*.013,0,0) for i in range(17)]+[(.221+i*.012,sg*(.006+i*.0075),.0025*i) for sg in(1,-1) for i in range(8)]; H.append((np.array(Q),np.tile(lin('#1d1016'),(len(Q),1)),32,.0145))
        f.hP=np.concatenate([q[0] for q in H]); hc=np.concatenate([q[1] for q in H]); f.hk=np.concatenate([np.full(len(q[0]),q[2]) for q in H]); f.hv=np.concatenate([np.full(len(q[0]),q[3]) for q in H]); f.c=np.concatenate([cb,hc]); f.P=np.zeros((len(f.c),3))
        f.CH={'naso':(.47,0,.01),'occhio':(.268,-.11,.036),'cima':(.10,0,.12),'bocca':(.40,0,-.03),'nuca':(-.02,0,.09),'dente':(.36,-.052,-.10)}
    def telaio(f,p):
        K=np.asarray(p['C'],float); E=np.r_[[2*K[0]-K[1]],K,[2*K[-1]-K[-2]]]; u=np.linspace(0,1,16,endpoint=False)[:,None]; S=[]
        for i in range(1,len(E)-2): a,b,c,d=E[i-1:i+3]; S.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3))
        S=np.concatenate(S+[K[-1:]])[::-1]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; q=np.arange(f.n)*f.V; X=np.stack([np.interp(q,s,S[:,i]) for i in range(3)],1); fu=q>s[-1]; d=S[-1]-S[-6]; d/=np.linalg.norm(d); X[fu]=S[-1]+(q[fu]-s[-1])[:,None]*d
        T=-np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.zeros_like(T); n=A(0,0,1.)
        for j in range(f.n-1,-1,-1): n=n-T[j]*(n@T[j]); n/=np.linalg.norm(n); N[j]=n
        if p.get('su',0):   # il dorso guarda dietro quando sta in piedi: gira piano lungo il collo, sempre nello stesso verso
            Fh=np.array(p.get('dir',T[0]),float); Fh[2]=0; Fh/=np.linalg.norm(Fh)+1e-9; rif=A(0,0,.28)-Fh; g=rif-T*(T@rif)[:,None]; g/=np.linalg.norm(g,axis=1)[:,None]+1e-9; M=np.cross(T,N); th=np.arctan2((g*M).sum(1),(g*N).sum(1)); th=np.unwrap(th); j0=int(1.3/f.V); th-=2*math.pi*round(th[j0]/(2*math.pi)); w=np.clip((2.5-q)/1.0,0,1); w=(w*w*(3-2*w)*th)[:,None]; N=N*np.cos(w)+M*np.sin(w)
        return X,T,np.cross(N,T),N
    def vertici(f,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        X,T,B,N=f.telaio(p); k=p.get('cappa',0.); j=f.sl; y=f.yz[:,0]*(k+(1-k)*f.kw); z=f.yz[:,1]*(1+p.get('gonfia',0)*.05*math.sin(p.get('t',0)*3)); v0=X[j]+B[j]*y[:,None]+N[j]*z[:,None]; Mb=np.stack([T,B,N],-1)[j]; off=np.einsum('ikl,vl->ivk',Mb,CV)*f.V*1.12
        F=T[0]; 
        if 'dir' in p: F=np.asarray(p['dir'],float); F/=np.linalg.norm(F)
        n=N[1]-F*(N[1]@F)
        if 'dir' in p: su=A(0,0,1.)-F*F[2]; kk=p.get('piano',.85); n=n*(1-kk)+su*kk
        n/=np.linalg.norm(n); H0=np.stack([F,np.cross(n,F),n],-1)@rz(p.get('testaz',0))@ry(p.get('testa',0))@rx(p.get('testax',0)); q=f.hP.copy(); sz=f.hv.copy(); m=f.hk==31; pn=A(.05,0,-.02); G_=ry(-p.get('bocca',0)*.62); q[m]=(q[m]-pn)@G_.T+pn; m30=(f.hk==30)|(f.hk==33); sz[f.hk==33]*=min(1.,max(0.,p.get('bocca',0)*5-.6)); G2=ry(p.get('bocca',0)*.30); q[m30&(f.hP[:,0]>.02)]=(q[m30&(f.hP[:,0]>.02)]-pn)@G2.T+pn
        l=p.get('lingua',0); m=f.hk==32; w=p.get('t',0); q[m]=np.stack([.22+f.hP[m,0]*l+.02*l,f.hP[m,1],-.028+f.hP[m,2]+l*f.hP[m,0]*.9*math.sin(w*26)*.35],1); sz[m]=sz[m]*(l>.05); hv=X[0]+q@H0.T; ho=np.einsum('kl,vl->vk',H0,CV)[None]*sz[:,None,None]*1.05
        G=(giro if giro is not None else np.eye(3))@rz(yaw)*sc; loc=np.array(loc,float); vv=np.concatenate([(v0[:,None]+off).reshape(-1,3),(hv[:,None]+ho).reshape(-1,3)])@G.T+loc
        K={n:(X[0]+H0@A(*c))@G.T+loc for n,c in f.CH.items()}
        for n,q in(('collo',.35),('cappuccio',.75),('petto',1.5),('mezzo',3.),('coda',8.6)): K[n]=X[min(f.n-1,int(q/f.V))]@G.T+loc
        return vv,K
Rg=.17
def spira(a1=0.,n=13,c=(-.36,.36),r0=.36,dr=.056,da=.56,verso=1):
    """spirale a terra, dalla coda verso il centro"""
    return [(c[0]+(r0+dr*(n-1-k))*math.cos(verso*(a1-(n-1-k)*da)),c[1]+(r0+dr*(n-1-k))*math.sin(verso*(a1-(n-1-k)*da)),Rg*(.98 if k>2 else .8)) for k in range(n)]
def rizzata(t=0,h=2.45,on=0.,av=0.,lato=0.):
    """in piedi: colonna a esse, testa avanti ; on: dondolio ; av: inclinata avanti"""
    s=lambda f:on*math.sin(t*1.7-f); q=[(-.14,.0,.26),(-.08,.02+.3*s(.2),h*.22),(-.19,.4*s(.5)+lato*.2,h*.42),(-.26,.7*s(.8)+lato*.45,h*.62),(-.18+av*.4,.9*s(1.1)+lato*.75,h*.82),(.02+av*.75,s(1.4)+lato*.95,h*.95),(.24+av,s(1.5)+lato,h)]
    return np.array(spira(-math.pi/2+.08)+q)
def lancio(m,alza=.35):
    """colpo teso verso il punto m (coordinate del cobra)"""
    m=A(*m); b=A(-.05,.02,.30); q=[b+(m-b)*u+A(0,0,alza*math.sin(math.pi*min(1,u*1.05))) for u in(0,.16,.33,.50,.67,.84)]; e=m-q[-1]; return np.array(spira(-math.pi/2+.08)+q+[m])
def striscia(x,A_=.42,k=1.55,z=Rg,dx=.42,n=26,su=0.):
    """striscia lungo un sentiero a onda: la testa e' in x"""
    X=x-np.arange(n)[::-1]*dx; Y=A_*np.sin(k*X)*np.clip(1.15-.0*X,0,1); C=np.stack([X,Y,np.full(n,z)],1); C[-1,2]+=.10+su; C[-2,2]+=.03+su*.55; C[-3,2]+=su*.15; return C
class Mang(Dino):
    def chiudi(s,*a,**k):
        s.bipede=False; super().chiudi(*a,**k); s.pelo=s.sz<0; s.sz=abs(s.sz); s.nor=np.zeros_like(s.P); m=s.pelo; s.nor[m]=s.dirp; s.P0=s.P.copy()
    def vertici(s,p,*a,**k):
        g=p.get('pelo',0.); s.P=s.P0+s.nor*(.012+.046*g); r=super().vertici(p,*a,**k); s.P=s.P0; return r
def mangusta():
    f=Mang(); f.sole=(.355,-.385); V=.0225
    OS={'bacino':(None,A(-.44,0,.41),A(-.18,0,.42)),'addome':('bacino',A(-.18,0,.42),A(.10,0,.41)),'torace':('addome',A(.10,0,.41),A(.38,0,.43)),'collo':('torace',A(.38,0,.46),A(.58,0,.55)),'testa':('collo',A(.58,0,.56),A(.96,0,.50)),'mandibola':('testa',A(.66,0,.505),A(.90,0,.46)),
     'coda1':('bacino',A(-.56,0,.42),A(-.82,0,.37)),'coda2':('coda1',A(-.82,0,.37),A(-1.10,0,.30)),'coda3':('coda2',A(-1.10,0,.30),A(-1.38,0,.25)),'coda4':('coda3',A(-1.38,0,.25),A(-1.72,0,.23))}
    lati(OS,(.34,.105,.41),(.27,.130,.25),(.33,.130,.105),(.38,.130,.025),(-.42,.095,.41),(-.29,.130,.26),(-.46,.125,.125),(-.36,.125,.025))
    f.CH={'naso':('testa',(1.00,0,.505)),'occhio':('testa',(.80,-.10,.585)),'bocca':('mandibola',(.92,0,.47)),'fronte':('testa',(.72,0,.68)),'schiena':('addome',(-.05,0,.60)),'centro':('addome',(-.05,0,.41)),'petto':('torace',(.36,0,.36)),'coda':('coda4',(-1.72,0,.23)),'manod':('manod',(.38,-.13,.03)),'manos':('manos',(.38,.13,.03)),'collo':('collo',(.48,0,.52))}
    P=griglia((-1.80,-.26,0),(.72,.26,.76),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.44,0,.41),A(-.10,0,.40),.170,.158,.86),0); metti(cono(P,A(-.10,0,.40),A(.34,0,.41),.158,.162,.86),0); metti(cono(P,A(.34,0,.42),A(.60,0,.56),.155,.112,.90),0)
    for a,b,ra,rb in((A(-.52,0,.42),OS['coda1'][2],.115,.085),(*OS['coda2'][1:],.085,.066),(*OS['coda3'][1:],.066,.048),(*OS['coda4'][1:],.048,.018)): metti(cono(P,a,b,ra,rb),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.33,sg*.095,.41),o('omero')[2],.100,.066,.8),k); metti(cono(P,o('avam')[1],o('avam')[2],.064,.043),k); metti(cono(P,o('mano')[1],A(.35,sg*.13,.04),.041,.040),k); metti(ell(P,(.375,sg*.13,.030),(.070,.050,.034)),k)
        metti(cono(P,A(-.42,sg*.085,.40),o('femore')[2],.128,.076,.78),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.074,.042),k+6); metti(cono(P,o('piede')[1],A(-.41,sg*.125,.04),.040,.038),k+6); metti(ell(P,(-.375,sg*.125,.030),(.082,.048,.033)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,48); ng=n_(P,7,3); r=np.random.default_rng(4); sp=r.random(x.shape)
    base=lin('#c6a670'); scu=lin('#8c6e4a'); h=np.clip((z-.36)/.2,0,1)[...,None]; col=base*(1-h*.6)+scu*h*.6; pa=(z<.31)&(parte==0)&(x<.5); col[pa]=lin('#c9b083'); g=(parte>1)&(z<.17); col[g]=lin('#5a4128'); b=(parte==1)&(x<-1.45); col[b]=lin('#4a331d'); col=col*(.70+.55*nf[...,None]); col[(sp>.72)&~pa&~g]*=1.42; col[(sp<.24)&~pa]*=.64
    k=pelle(on); f.add(P[k],col[k],parte[k],V*1.12)
    # pelo che si puo' gonfiare
    C=np.argwhere(k&((parte<=1)|((parte>1)&(z>.30)))&(z>.24)); C=C[r.random(len(C))<.50]; ix=tuple(C.T); p=P[ix]; pr=parte[ix]; ce=np.stack([p[:,0]*0,p[:,1],p[:,2]-np.where(pr==1,np.interp(p[:,0],[-1.72,-1.38,-1.1,-.82,-.5],[.23,.25,.30,.37,.42]),np.interp(p[:,0],[-.5,.34,.6],[.41,.42,.56]))],1); ce/=np.linalg.norm(ce,axis=1)[:,None]+1e-6; ce[:,0]-=.55; ce/=np.linalg.norm(ce,axis=1)[:,None]; q=np.concatenate([p+ce*.004,p+ce*.017]); f.add(q,np.concatenate([col[ix]*1.02,np.clip(col[ix]*1.32+.02,0,1)]),np.r_[pr,pr],-V*.70); f.dirp=np.concatenate([ce*.55,ce])
    # testa a punta
    V=.0135; P=griglia((.50,-.18,.40),(1.04,.18,.76),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,60); sp=r.random(x.shape)
    sk=ell(P,(.685,0,.585),(.145,.118,.105)); mu=cono(P,A(.74,0,.565),A(.955,0,.515),.088,.042,.95); gu=ell(Pa,(.70,.070,.535),(.10,.055,.060)); so=ell(Pa,(.795,.060,.632),(.050,.026,.018)); ore=ell(Pa,(.610,.108,.640),(.038,.034,.050)); an=ell(Pa,(.632,.122,.638),(.022,.022,.032)); na=ell(P,(.985,0,.522),(.024,.024,.019)); nk=ell(P,(.57,0,.54),(.09,.105,.105)); F=np.minimum.reduce([sk,mu,gu,so,ore,na,nk]); on=(F<=1)&((z>.497)|(x<.62)); h=np.clip((z-.53)/.1,0,1)[...,None]; col=(lin('#b0905c')*(1-h)+lin('#76603f')*h)*(.72+.5*nf[...,None]); col[sp>.75]*=1.5; col[sp<.20]*=.58; m=(mu<1.05)&(x>.80); col[m]=(lin('#9a6238')*(.75+.45*nf[...,None]))[m]; col[(ore<1.05)]=(lin('#a07a50')*(.8+.4*nf[...,None]))[ore<1.05]; col[an<1.1]=lin('#5a3428'); col[na<1.1]=lin('#2a1512'); col[(z<.512)&(x>.76)]=lin('#e6cfa2')
    e=np.hypot(x-.808,(z-.592)*1.05); la=ay>.048; col[la&(e<.036)]=lin('#160c06'); col[la&(e<.027)]=lin('#d8571c'); col[la&(e<.0135)&(abs(z-.592)<.009)]=lin('#050202'); col[la&(e<.0135)]=lin('#050202'); col[la&(np.hypot(x-.816,z-.601)<.0075)]=lin('#fffdf5'); de=(z<.497+V*1.1)&(x>.70)&(ay<.045); col[de]=lin('#a83844'); k=pelle(on); f.add(P[k],col[k],30,V*1.04)
    P=griglia((.60,-.10,.42),(.96,.10,.50),V); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,60); on=(cono(P,A(.68,0,.490),A(.905,0,.478),.066,.030,.95)<=1)&(z<.493); col=lin('#d9be8c')*(.78+.4*nf[...,None]); t=z>.493-V*1.2; col[t&(abs(y)<.030)&(x<.90)]=lin('#e07a86'); k=pelle(on); f.add(P[k],col[k],31,V*1.04)
    VV=.0085; Q=[(.945-a*VV,sg*(.026+b*VV*.5),.497-h*VV) for sg in(1,-1) for h in range(4) for a in range(2 if h<2 else 1) for b in(0,1)]+[(.965,(j-1.5)*.011,.499-h*VV) for j in range(4) for h in(0,1)]; f.add(np.array(Q),np.tile(lin('#fffaf0'),(len(Q),1)),30,VV); Q=[(.905-a*VV,sg*.022,.492+h*VV) for sg in(1,-1) for h in range(5) for a in range(2 if h<3 else 1)]+[(.885-j*.028,sg*.032,.494+h*VV) for j in range(5) for sg in(1,-1) for h in(0,1)]; f.add(np.array(Q),np.tile(lin('#fffaf0'),(len(Q),1)),31,VV)
    # unghie
    Q=[(.43+i*.009,sg*.13+j*.024,.026-i*.004) for sg in(1,-1) for j in(-1,0,1) for i in range(4)]; Q=np.array(Q); f.add(Q,np.tile(lin('#1c1410'),(len(Q),1)),np.where(Q[:,1]>0,40,41),.012)
    f.chiudi(OS,((.36,.45),(.36,.46)),.05); return f
MP=dict(T=.52,S=.34,d=.62,fasi=dict(**{'as':0},ad=.5,ps=.74,pd=.24),alz=.07); MC=dict(T=.27,S=.62,d=.36,fasi=dict(**{'as':0},ad=.10,ps=.52,pd=.62),alz=.12); VMP,VMC=vel(MP),vel(MC)
def fermo_m(t): return dict(t=t,dz=-.012+.005*math.sin(t*4.2),sch2=.012*math.sin(t*4.2),collo=.10+.03*math.sin(t*1.9),testa=-.08+.03*math.sin(t*2.6+1),testaz=.10*math.sin(t*1.7),codam=.10,codaw=2.6,pelo=.12)
def passo_m(t,forza=1.): return {**quattro(t,**MP,forza=forza),'coda':.05,'pelo':.10,'codam':.10,'collo':.05,'testa':-.03}
def corsa_m(t,forza=1.):
    o=quattro(t,**MC,forza=forza); w=2*math.pi*t/MC['T']; o.update(dz=(.015+.035*math.sin(w))*forza,pitch=.10*math.sin(w+.9)*forza,sch1=.16*math.sin(w+2)*forza,sch2=.14*math.sin(w+2.4)*forza,collo=-.10*math.sin(w+1.4)*forza,testa=-.04,coda=.10,codam=.08,codaw=9.,pelo=.05); return o
def dritta(t):
    """in piedi sulle zampe dietro, a guardare"""
    z=lambda s:dict(x=-.34+.02*math.sin(t*3+s),z=.52+.02*math.sin(t*2.6+s),a=-1.0); return dict(t=t,pitch=1.12,dx=.06,dz=.045,sch1=.10,sch2=.08+.01*math.sin(t*4),collo=-.52,testa=-.76+.05*math.sin(t*1.9),testaz=.28*math.sin(t*1.5),coda=-.75,codam=.08,pelo=.15,**{'as':z(0),'ad':z(1.)})
if __name__=='__main__':
    m=mangusta(); print('mang',len(m.P),m.P.min(0).round(2),m.P.max(0).round(2)); m.vertici(fermo_m(.3)); c=Serpe(); print('cobra',len(c.c)); v,K=c.vertici(dict(C=rizzata(0),cappa=1)); print(v.min(0).round(2),v.max(0).round(2),{k:q.round(2).tolist() for k,q in K.items()})
