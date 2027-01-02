"""T-Rex e Triceratopo a cubetti. Muso verso +x, terra a z=0. 1 unita' = 3 metri veri."""
from bestie import *
VC=.034
class Dino(Forma):
    def chiudi(s,OS,pesi,nz=.06):
        s.OS=OS; s.NO=list(OS); s.IX={n:i for i,n in enumerate(s.NO)}; P,c,parte,sz=[np.concatenate(k) for k in zip(*s.L)]; W=np.zeros((len(P),len(s.NO)))
        def pesa(m,ossa,q):
            if not m.any(): return
            d=np.stack([seg(P[m],OS[o][1],OS[o][2])[0] for o in ossa],1); w=np.exp(-(d-d.min(1,keepdims=True))/q); w[w<.02]=0; W[np.ix_(m,[s.IX[o] for o in ossa])]=w/w.sum(1,keepdims=True)
        pesa(parte==0,['bacino','addome','torace','collo'],nz); pesa(parte==1,['bacino','coda1','coda2','coda3','coda4'],.09)
        for l,k in(('s',2),('d',5)):
            for kk,tr,os_,(z0,z1) in((k,'torace',('omero','avam','mano'),pesi[0]),(k+6,'bacino',('femore','tibia','piede','dita'),pesi[1])):
                m=parte==kk; pesa(m,[o+l for o in os_ if o+l in OS],.026); h=np.clip((P[:,2]-z0)/(z1-z0),0,1); h=h*h*(3-2*h)*.85; W[m]*=(1-h[m])[:,None]; W[m,s.IX[tr]]+=h[m]
        W[parte==30,s.IX['testa']]=1; W[parte==31,s.IX['mandibola']]=1
        for p,o in((40,'manos'),(41,'manod'),(42,'ditas'),(43,'ditad')):
            if o in s.IX: W[parte==p,s.IX[o]]=1
        s.P,s.c,s.W,s.sz,s.parte=P,c,W,sz,parte
    def scheletro(s,p):
        OS=s.OS; g=p.get; R={};J={}; R['bacino']=rz(-g('piega',0)*.5)@ry(g('pitch',0))@rx(g('roll',0)); J['bacino']=OS['bacino'][1]+A(g('dx',0),g('dy',0),g('dz',0)); pi=g('piega',0)
        def fig(n,loc): f=OS[n][0]; R[n]=R[f]@loc; J[n]=J[f]+R[f]@(OS[n][1]-OS[f][1])
        fig('addome',ry(g('sch1',0))@rz(pi*.5)); fig('torace',ry(g('sch2',0))@rz(pi*.5)); fig('collo',ry(g('collo',0))@rz(g('colloz',0))); fig('testa',ry(g('testa',0))@rz(g('testaz',0))@rx(g('testax',0))); fig('mandibola',ry(-g('bocca',0)))
        t=g('t',0); am=g('codam',.10); w=g('codaw',2.0); f0=g('codaf',0.)
        for i in range(1,5): fig(f'coda{i}',ry(-g('coda',0)*(1 if i<3 else .7))@rz(g('codaz',0)+am*math.sin(t*w+f0-i*.75)))
        for l,sg in(('s',1),('d',-1)):
            for tipo,ossa,tr,pg,sx in(('a',('omero','avam','mano'),'torace',-1,s.sole[0]),('p',('femore','tibia','piede'),'bacino',1,s.sole[1])):
                n1,n2,n3=[o+l for o in ossa]; z=g(tipo+l) or dict(x=0,z=0,a=0); a0=J[tr]+R[tr]@(OS[n1][1]-OS[tr][1])
                if tipo=='a' and s.bipede: q=z.get('fk',(0,0,0)); R[n1]=R[tr]@rx((q[3] if len(q)>3 else 0)*sg)@ry(q[0]); J[n1]=a0; J[n2]=a0+R[n1]@(OS[n2][1]-OS[n1][1]); R[n2]=R[n1]@ry(q[1]); J[n3]=J[n2]+R[n2]@(OS[n3][1]-OS[n2][1]); R[n3]=R[n2]@ry(q[2]); continue
                yw=g('piedi_yaw',0); Q=rz(yw); v1=(OS[n2][1]-OS[n1][1])[[0,2]]; v2=(OS[n3][1]-OS[n2][1])[[0,2]]
                suolo=np.array([sx+z.get('x',0),z.get('z',0)]); pol=OS[n3][1][[0,2]]-np.array([sx,0]); aa=z.get('a',0); ca,sa=math.cos(aa),math.sin(aa); pu=suolo+np.array([pol[0]*ca-pol[1]*sa,pol[0]*sa+pol[1]*ca]); k,e=ik(a0[[0,2]],pu,np.hypot(*v1),np.hypot(*v2),pg); dy=OS[n3][1][1]+z.get('y',0)-a0[1]
                R[n1],R[n2],R[n3]=ry(ang(k-a0[[0,2]])-ang(v1)),ry(ang(e-k)-ang(v2)),ry(aa); J[n1],J[n2],J[n3]=a0,A(k[0],a0[1]+dy*.6,k[1]),A(e[0],a0[1]+dy,e[1])
                if 'dita'+l in OS and tipo=='p': n4='dita'+l; J[n4]=J[n3]+R[n3]@(OS[n4][1]-OS[n3][1]); R[n4]=ry(z.get('d',0))
        return np.stack([R[n] for n in s.NO]),np.stack([J[n]-R[n]@OS[n][1] for n in s.NO])
def dente(D,x,y,z,L_,r0,V,giu=1,ind=.25,fx=0.,fy=0.):
    """un dente a cono: scende (giu=1) o sale, un po' piegato all'indietro"""
    n=max(2,int(L_/V))
    for h in range(n):
        u=h/(n-1); r=r0*(1-u)**.7; k=int(r/V+.5)
        for a in range(-k,k+1):
            for b in range(-k,k+1):
                if a*a+b*b<=k*k+.3: D.append((x+a*V-ind*L_*u*u+fx*u,y+b*V+fy*u,z-giu*h*V,u))
def rex():
    f=Dino(); f.bipede=True; f.sole=(0,.05)
    OS={'bacino':(None,A(-.10,0,1.22),A(.15,0,1.25)),'addome':('bacino',A(.15,0,1.25),A(.45,0,1.27)),'torace':('addome',A(.45,0,1.27),A(.80,0,1.34)),'collo':('torace',A(.80,0,1.40),A(1.06,0,1.68)),'testa':('collo',A(1.06,0,1.72),A(1.74,0,1.74)),'mandibola':('testa',A(1.16,0,1.60),A(1.70,0,1.53)),
     'coda1':('bacino',A(-.26,0,1.24),A(-.76,0,1.25)),'coda2':('coda1',A(-.76,0,1.25),A(-1.24,0,1.26)),'coda3':('coda2',A(-1.24,0,1.26),A(-1.70,0,1.27)),'coda4':('coda3',A(-1.70,0,1.27),A(-2.24,0,1.29))}
    for l,sg in(('s',1),('d',-1)):
        m=lambda a,b,c:A(a,sg*b,c); OS['omero'+l]=('torace',m(.76,.20,1.13),m(.70,.235,.985)); OS['avam'+l]=('omero'+l,m(.70,.235,.985),m(.83,.235,.93)); OS['mano'+l]=('avam'+l,m(.83,.235,.93),m(.92,.225,.89))
        OS['femore'+l]=('bacino',m(-.02,.19,1.14),m(.24,.25,.76)); OS['tibia'+l]=('femore'+l,m(.24,.25,.76),m(-.13,.24,.37)); OS['piede'+l]=('tibia'+l,m(-.13,.24,.37),m(.05,.24,.055)); OS['dita'+l]=('piede'+l,m(.05,.24,.055),m(.34,.24,.03))
    f.CH={'naso':('testa',(1.80,0,1.80)),'fronte':('testa',(1.28,0,1.95)),'morso':('testa',(1.52,0,1.585)),'bocca':('mandibola',(1.72,0,1.58)),'dente':('testa',(1.60,-.10,1.62)),'petto':('torace',(.82,0,1.12)),'centro':('addome',(.25,0,1.2)),'groppa':('bacino',(-.10,0,1.52)),'coda':('coda4',(-2.24,0,1.29)),'pieded':('ditad',(.2,-.24,.03)),'piedes':('ditas',(.2,.24,.03))}
    P=griglia((-2.32,-.46,0),(1.22,.46,1.98),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.20,0,1.22),A(.18,0,1.20),.285,.315,.80),0); metti(cono(P,A(.18,0,1.20),A(.62,0,1.24),.315,.315,.84),0); metti(cono(P,A(.62,0,1.26),A(.86,0,1.42),.300,.215,.82),0); metti(cono(P,A(.82,0,1.40),A(1.04,0,1.64),.225,.190,.82),0); metti(cono(P,A(1.02,0,1.62),A(1.18,0,1.74),.190,.165,.86),0); metti(ell(P,(-.02,0,1.40),(.30,.13,.16)),0)
    for a,b,ra,rb in((A(-.24,0,1.24),OS['coda1'][2],.275,.180),(*OS['coda2'][1:],.180,.118),(*OS['coda3'][1:],.118,.072),(*OS['coda4'][1:],.072,.026)): metti(cono(P,a,b,ra,rb,.80),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(-.04,sg*.175,1.14),A(.14,sg*.225,.90),.265,.200,.66),k+6); metti(cono(P,A(.14,sg*.225,.90),o('femore')[2],.200,.135,.72),k+6); metti(cono(P,o('tibia')[1],A(.06,sg*.245,.57),.140,.115,.85),k+6); metti(cono(P,A(.06,sg*.245,.57),o('tibia')[2],.115,.068,.9),k+6); metti(cono(P,o('piede')[1],A(.03,sg*.24,.09),.070,.068),k+6)
        metti(ell(P,(.06,sg*.24,.055),(.105,.095,.060)),k+6)
        for j in(-1,0,1): metti(cono(P,A(.08,sg*.24+j*.055,.052),A(.33-abs(j)*.05,sg*.24+j*.125,.040),.052,.040),k+6)
        metti(cono(P,A(-.02,sg*.20,.10),A(-.10,sg*.17,.05),.035,.028),k+6)
        metti(cono(P,o('omero')[1],o('omero')[2],.080,.055),k); metti(cono(P,o('avam')[1],o('avam')[2],.050,.038),k); metti(cono(P,o('mano')[1],o('mano')[2],.036,.030),k)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,5,3); nm=n_(P,11,6)
    sc_=lin('#4a2418'); fi=lin('#a5522a'); pa=lin('#e0b98a'); h=np.clip((z-1.02+.05*(ng-.5)*3+.10*np.clip(-x-.4,0,1.6))/.42,0,1)[...,None]; col=fi*(1-h)+sc_*h; p_=(z<1.07+.16*np.clip(x-.5,0,.5)+.06*np.clip(-x-.6,0,2))&(ay<.17)&(parte<=1)|(parte==0)&(x>.72)&(z<1.24+(x-.72)*.95)&(ay<.16); col[p_]=pa
    st=np.sin(x*17+3.4*nm+np.sin(z*7)*.8)>.42; S=st&(parte<=1)&(z>1.12)&~p_; S|=(parte>1)&(z>.55)&(np.sin(z*30+x*9+3*nm)>.62)&(ay>.2); col[S]=lin('#1d0f0c'); g=(parte>1)&(z<.42); col[g]=(lin('#6b3520'))[None]; col=col*(.68+.62*nf[...,None])
    q=(z<.10)&(parte>7)&(x>.27); col[q]*=.6
    k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.4)[k],VC*1.10,VC*1.03))
    # placche sul dorso e bitorzoli
    r=np.random.default_rng(5); C=np.argwhere(k&(parte<=1)&(z>1.05)); C=C[r.random(len(C))<.13]; p=P[tuple(C.T)]; pr=parte[tuple(C.T)]; d=np.c_[0*p[:,0],p[:,1],p[:,2]-1.2]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.020,col[tuple(C.T)]*1.30,pr,VC*.85)
    Q=[(a,0,b) for a,b in((-.9+i*.062,0) for i in range(27))]; q=[]
    for a,_,_ in Q:
        m=k&(abs(x-a)<VC*.6)&(ay<VC); zz=z[m]
        if len(zz): q+=[(a,0,zz.max()+VC*.8),(a,0,zz.max()+VC*1.5)]
    q=np.array(q); f.add(q,np.tile(lin('#2a1510'),(len(q),1)),np.where(q[:,0]<-.26,1,0),VC*.85)
    # artigli
    for sg,kk,pm in((1,42,40),(-1,43,41)):
        D=[]; 
        for j in(-1,0,1): D+=[(.345-abs(j)*.05+h*.011,sg*.24+j*(.130+h*.004)+b*.006,.050-h*.0042) for h in range(9) for b in((-1,1) if h<6 else(0,))]
        f.add(np.array(D),np.tile(lin('#1a1412'),(len(D),1)),kk,.0165)
        D=[(.92+h*.010,sg*(.215+j*.030),.885-h*.007) for j in(0,1) for h in range(7)]; f.add(np.array(D),np.tile(lin('#1a1412'),(len(D),1)),pm,.013)
    # testa
    V=.0185; P=griglia((1.00,-.24,1.54),(1.86,.24,2.06),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,42); ng=n_(P,10,2)
    def scat(c,rr,e=3.2): return ((np.abs((P-np.array(c))/np.array(rr))**e).sum(-1))**(1/e)
    u=np.clip((x-1.22)/.58,0,1); hw=.150-.062*u; top=1.900-.075*u-.10*np.clip(u-.80,0,1)*2; sn=np.where((x>1.18)&(x<1.80),np.maximum(ay/hw,abs(z-(top+1.60)/2)/((top-1.60)/2)),9.); ro=np.clip((ay/hw)**3+(np.clip(z-1.74,0,1)/(top-1.74))**3,0,9)**(1/3); sn=np.where(sn<9,np.maximum(sn,ro),9.); punta=scat((1.760,0,1.695),(.068,.088,.112),2.6)
    sk=scat((1.20,0,1.755),(.170,.180,.170),2.7); br=ell(Pa,(1.345,.115,1.915),(.075,.040,.030)); lac=ell(Pa,(1.43,.085,1.895),(.09,.030,.028)); gu=ell(Pa,(1.20,.115,1.66),(.12,.075,.10)); nas=ell(P,(1.62,0,1.840),(.17,.045,.028)); F=np.minimum.reduce([sk,sn,punta,br,lac,gu,nas]); on=(F<=1)&(z>1.590)
    # finestra davanti all'occhio, incavata
    efin=lambda a,b,c:np.sqrt(((x-1.505)/a)**2+((ay-hw)/b)**2+((z-1.775)/c)**2); fin=(efin(.075,.035,.052)<1); on&=~fin
    h=np.clip((z-1.70)/.20,0,1)[...,None]; col=lin('#a5522a')*(1-h)+lin('#4a2418')*h; col=np.where(((np.sin(x*24+4*ng+z*6)>.55)&(z>1.73))[...,None],lin('#1d0f0c'),col); ll=(z<1.655)&(x>1.24); col[ll]=lin('#c98a58'); col=col*(.70+.60*nf[...,None]); m=(br<1.08)|(lac<1.06); col[m]=(lin('#d8401f')*(.75+.5*nf[...,None]))[m]; col[efin(.095,.06,.070)<1]*=.62
    e=np.hypot(x-1.335,(z-1.848)*1.08); la=ay>.110; col[la&(e<.048)]=lin('#120806'); col[la&(e<.034)]=lin('#ffb21e'); col[la&(abs(x-1.338)<.0085)&(e<.034)]=lin('#050302'); col[la&(np.hypot(x-1.350,z-1.862)<.0115)]=lin('#ffffff'); col[(np.hypot(x-1.765,z-1.755)<.019)&(ay>.045)]=lin('#0a0504')
    dentro=(z<1.590+V*1.2)&(ay<hw-.030)&(x>1.24)&(x<1.79); col[dentro]=lin('#8e2230'); k=pelle(on); f.add(P[k],col[k],30,V)
    P=griglia((1.08,-.20,1.38),(1.80,.20,1.60),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,42); u=np.clip((x-1.16)/.58,0,1); hw=.128-.052*u; zt=1.585; zb=1.455+.030*np.sin(u*3)+.02*u; on=(ay<hw)&(z<zt)&(z>zb+.25*np.clip(ay-hw*.45,0,1))&(x>1.12)&(x<1.725-.9*np.clip(ay-.03,0,1)); col=lin('#c98a58')*(.70+.58*nf[...,None]); a=(z>1.52); col[a]=(lin('#93482a')*(.72+.55*nf[...,None]))[a]; t=z>zt-V*1.1; col[t&(ay<hw-.030)&(x>1.2)]=lin('#8e2230'); col[t&(ay<.042)&(x>1.24)&(x<1.64)]=lin('#e27a86'); k=pelle(on); f.add(P[k],col[k],31,V)
    # denti a banana
    Vd=.0125; S=[];I=[]
    for sg in(1,-1):
        for j in range(11): xx=1.735-j*.043; uu=(xx-1.22)/.58; yy=.142-.062*uu; dente(S,xx,sg*(yy-.004),1.600,(.078+.046*math.sin((j+1.5)*.62))*(1 if j%2 else .70)*(1 if j<9 else .6),.0195,Vd,1)
        for j in range(10): xx=1.690-j*.045; uu=(xx-1.16)/.58; yy=.116-.052*uu; dente(I,xx,sg*(yy-.006),1.580,(.048 if j%2 else .036)*(1 if j<8 else .7),.014,Vd,-1)
    for j in range(5): q=(j-2)*.030; dente(S,1.798-abs(j-2)*.008,q,1.600,.046 if j%2 else .036,.013,Vd,1,.1); 
    for j in range(4): q=(j-1.5)*.028; dente(I,1.700,q,1.580,.032,.012,Vd,-1,.1)
    for Q,p in((S,30),(I,31)): Q=np.array(Q); f.add(Q[:,:3],lin('#c9a468')*(1-np.clip(Q[:,3:]*2.2+.15,0,1))+lin('#fff3d2')*np.clip(Q[:,3:]*2.2+.15,0,1),p,Vd*1.04)
    f.chiudi(OS,((1.02,1.16),(.96,1.26))); return f
FR0,FU,FN=A(.93,0,.90),A(-.517,0,.856),A(.856,0,.517)   # scudo: attacco, verso l'alto-dietro, normale
def tricera():
    f=Dino(); f.bipede=False; f.sole=(.46,-.50)
    OS={'bacino':(None,A(-.52,0,.88),A(-.22,0,.92)),'addome':('bacino',A(-.22,0,.92),A(.12,0,.88)),'torace':('addome',A(.12,0,.88),A(.52,0,.80)),'collo':('torace',A(.52,0,.80),A(.76,0,.80)),'testa':('collo',A(.76,0,.80),A(1.44,0,.62)),'mandibola':('testa',A(.98,0,.60),A(1.38,0,.49)),
     'coda1':('bacino',A(-.66,0,.86),A(-.92,0,.72)),'coda2':('coda1',A(-.92,0,.72),A(-1.14,0,.57)),'coda3':('coda2',A(-1.14,0,.57),A(-1.34,0,.46)),'coda4':('coda3',A(-1.34,0,.46),A(-1.54,0,.42))}
    lati(OS,(.40,.25,.66),(.28,.34,.42),(.42,.32,.17),(.47,.32,.045),(-.52,.20,.80),(-.38,.29,.47),(-.56,.28,.19),(-.48,.28,.045))
    f.CH={'naso':('testa',(1.46,0,.66)),'fronte':('testa',(1.02,0,1.00)),'cornos':('testa',(1.62,.20,1.18)),'cornod':('testa',(1.62,-.20,1.18)),'based':('testa',(1.10,-.125,.92)),'cornon':('testa',(1.42,0,.92)),'cimascudo':('testa',(.62,0,1.44)),'latod':('testa',(.72,-.50,1.12)),'latos':('testa',(.72,.50,1.12)),'bocca':('mandibola',(1.40,0,.55)),'petto':('torace',(.60,0,.60)),'schiena':('addome',(-.05,0,1.34)),'centro':('addome',(-.05,0,.80)),'groppa':('bacino',(-.62,0,1.18)),'manos':('manos',(.5,.32,.04)),'manod':('manod',(.5,-.32,.04))}
    P=griglia((-1.64,-.56,0),(.98,.56,1.44),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.52,0,.84),A(-.10,0,.86),.335,.425,.94),0); metti(cono(P,A(-.10,0,.86),A(.36,0,.80),.425,.355,.94),0); metti(cono(P,A(.36,0,.80),A(.84,0,.80),.350,.215,.92),0)
    for a,b,ra,rb in((A(-.58,0,.84),OS['coda1'][2],.27,.165),(*OS['coda2'][1:],.165,.100),(*OS['coda3'][1:],.100,.058),(*OS['coda4'][1:],.058,.026)): metti(cono(P,a,b,ra,rb,.92),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.40,sg*.23,.68),o('omero')[2],.205,.140,.80),k); metti(cono(P,o('avam')[1],o('avam')[2],.140,.098),k); metti(cono(P,o('mano')[1],A(.44,sg*.32,.07),.098,.108),k); metti(ell(P,(.46,sg*.32,.050),(.135,.125,.060)),k)
        metti(cono(P,A(-.52,sg*.20,.80),o('femore')[2],.275,.165,.72),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.160,.112),k+6); metti(cono(P,o('piede')[1],A(-.52,sg*.28,.07),.112,.120),k+6); metti(ell(P,(-.49,sg*.28,.052),(.145,.130,.062)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,26); ng=n_(P,5,3); nm=n_(P,11,6)
    h=np.clip((z-.62+.05*(ng-.5)*3)/.48,0,1)[...,None]; col=lin('#6f8f74')*(1-h)+lin('#2f5a5c')*h; p_=(z<.60-.25*np.clip(-x-.55,0,1))&(ay<.26)&(parte<=1); col[p_]=lin('#cdbf94'); S=(parte<=1)&(z>.80)&~p_&(np.sin(x*13+2.6*nm+z*2)>.55); col[S]=lin('#17363c'); m=(parte==0)&(nm>.62)&(z>.6)&~p_&~S; col[m]=lin('#8fae7e'); g=(parte>1)&(z<.45); col[g]=lin('#5d7a66'); col=col*(.72+.55*nf[...,None])
    q=(z<.10)&(parte>1)&((x>.53)|(x<-.40)&(x>-.6)&(x>-.42))&(abs((ay-.30)%.072)<.022); col[q]*=.45; q=(z<.055)&(parte>1)&((x>.55)|((x>-.40)&(x<-.2))); col[q]=lin('#d8c9a0')
    k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.3)[k],VC*1.10,VC*1.03))
    r=np.random.default_rng(8); C=np.argwhere(k&(parte<=1)&(z>.70)); C=C[r.random(len(C))<.12]; p=P[tuple(C.T)]; pr=parte[tuple(C.T)]; d=np.c_[0*p[:,0],p[:,1],p[:,2]-.75]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.022,col[tuple(C.T)]*1.28,pr,VC*.95)
    # testa
    V=.0185; P=griglia((.60,-.32,.52),(1.56,.32,1.10),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,42); ng=n_(P,10,2)
    sk=ell(P,(1.00,0,.80),(.28,.205,.185)); mu=cono(P,A(1.02,0,.755),A(1.36,0,.675),.180,.115,.74); po=ell(P,(1.20,0,.80),(.22,.085,.105)); gu=ell(Pa,(1.00,.175,.70),(.15,.080,.075)); be=ell(P,(1.425,0,.640),(.085,.052,.105)); be2=ell(P,(1.480,0,.580),(.036,.030,.062)); so=ell(Pa,(1.105,.140,.905),(.075,.055,.050)); nk=ell(P,(.80,0,.82),(.20,.22,.20)); F=np.minimum.reduce([sk,mu,po,gu,be,be2,so,nk]); on=(F<=1)&(z>.585-.10*np.clip((x-1.35)/.1,0,1))
    h=np.clip((z-.66)/.26,0,1)[...,None]; col=(lin('#7d9c7c')*(1-h)+lin('#33605f')*h); col[(ng>.60)]=lin('#93b184'); m=(z<.66)&(x<1.34); col[m]=lin('#cdbf94'); col=col*(.74+.50*nf[...,None]); m=(np.minimum(be,be2)<1.04)&(x>1.345); col[m]=(lin('#4a3b2c')*(.75+.55*nf[...,None]))[m]; m=so<1.06; col[m]=(lin('#c9632a')*(.75+.5*nf[...,None]))[m]; ri=(np.sin((x*.7-z)*62+3*ng)>.88)&(x<1.3); col[ri]*=.62
    e=np.hypot(x-1.125,(z-.846)*1.1); la=(ay>.118); col[la&(e<.043)]=lin('#0f0b08'); col[la&(e<.031)]=lin('#e8a02a'); col[la&(e<.0165)]=lin('#050302'); col[la&(np.hypot(x-1.137,z-.858)<.011)]=lin('#ffffff'); col[(np.hypot(x-1.365,z-.735)<.024)&(ay>.05)]=lin('#0c0a08'); k=pelle(on); f.add(P[k],col[k],30,V)
    P=griglia((.86,-.18,.42),(1.46,.18,.60),V); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,42); q=np.minimum(cono(P,A(.98,0,.575),A(1.33,0,.535),.110,.070,.95),ell(P,(1.385,0,.530),(.065,.042,.050))); on=(q<=1)&(z<.580-.06*np.clip((x-1.3)/.1,0,1)); col=lin('#cdbf94')*(.72+.50*nf[...,None]); m=x>1.335; col[m]=(lin('#4a3b2c')*(.8+.4*nf[...,None]))[m]; t=z>.562; col[t&(abs(y)<.05)&(x<1.32)]=lin('#a83a48'); k=pelle(on); f.add(P[k],col[k],31,V)
    # scudo d'osso: lastra curva con occhi colorati e punte sul bordo
    V=.0215; a=np.arange(-27,28)*V; b=np.arange(-3,30)*V; Q=[];C=[]
    for u in a:
        for w in b:
            e=math.hypot(u/.520,(w-.16)/(.46 if w>.16 else .30)); 
            if e>1: continue
            cu=-.42*u*u-.10*w*w; an=abs(math.atan2(w-.16,abs(u))); o1=math.hypot((abs(u)-.235)/.125,(w-.235)/.135); bordo=e>.86
            c=lin('#e0862f') if o1<.42 else lin('#f4e3b8') if o1<.66 else lin('#7a1f1a') if o1<1. else lin('#17363c') if bordo else lin('#2f6a66') if e>.60 else lin('#c9632a') if abs(u)<.045 else lin('#4d8579')
            for s_ in(-1,0,1):
                if s_!=0 or e>.93: Q.append(FR0+FU*w+FN*(cu+s_*V)+A(0,u,0)); C.append(c*(.78+.42*((math.sin(u*97+w*53)*43.7)%1)) if s_>=0 else lin('#5d7a66')*(.8+.3*((u*61+w*37)%1)))
    for j in range(21):
        th=math.radians(-18+j*216/20); u=.520*math.cos(th); w=.16+(.46 if math.sin(th)>0 else .30)*math.sin(th); d=np.array([math.cos(th),math.sin(th)])
        for h in range(4):
            for g_ in range(-(2-h//2),3-h//2):
                uu=u+d[0]*h*V-d[1]*g_*V; ww=w+d[1]*h*V+d[0]*g_*V; cu=-.42*uu*uu-.10*ww*ww
                for s_ in(0,1): Q.append(FR0+FU*ww+FN*(cu+(s_-.5)*V)+A(0,uu,0)); C.append(lin('#efe0b4')*(.86+.05*h))
    f.add(np.array(Q),np.array(C),30,V*1.08)
    # corna: due lunghe in avanti, una corta sul naso
    V=.0165; Q=[];C=[]
    def corno(p0,p1,p2,r0,n,tag):
        for i in range(n):
            u=i/(n-1); c=(1-u)**2*p0+2*u*(1-u)*p1+u*u*p2; d=2*(1-u)*(p1-p0)+2*u*(p2-p1); d/=np.linalg.norm(d); a_=np.cross(d,A(0,1,0)); a_/=np.linalg.norm(a_); b_=np.cross(d,a_); r_=r0*(1-u)**.72+.004; k=int(r_/V+.5)
            for q in range(-k,k+1):
                for w in range(-k,k+1):
                    e=math.hypot(q,w)
                    if e<=k+.25 and(e>k-1.1 or i>n-4): Q.append(c+a_*q*V+b_*w*V); C.append((lin('#8a6a48')*(1-min(1,u*1.7+.1))+lin('#fff0cc')*min(1,u*1.7+.1))*(.88+.12*((i//3)%2))*(1 if u<.93 else .8))
    for sg in(1,-1): corno(A(1.065,sg*.125,.915),A(1.30,sg*.155,1.17),A(1.64,sg*.205,1.185),.070,50,sg)
    n1=len(Q); corno(A(1.335,0,.755),A(1.36,0,.84),A(1.425,0,.925),.048,17,0); f.add(np.array(Q),np.array(C),30,V*1.05)
    f.chiudi(OS,((.56,.80),(.56,.84)),.07); return f
def due(t,T,S,d,alz=.16,forza=1.):
    """T-Rex: cammina o corre su due zampe, tallone che si alza prima dello stacco"""
    o={}; f0=t/T; v=S/(d*T)
    for k,f in(('ps',0.),('pd',.5)):
        p=(f0+f)%1
        if p<d: q=p/d; x=S*(.5-q); z=0; a=-.62*ls_(q,.55,1.); di=0
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=S*(-.5+e); z=alz*math.sin(math.pi*q)**.8*1.6; a=-.62*(1-q)-.45*math.sin(math.pi*q)+.18*q*(1-q)*4*q; di=-.9*math.sin(math.pi*min(1,q*1.15))*(1-q*.4)
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza,d=di*forza)
    w=4*math.pi*f0; w2=2*math.pi*f0; b=.030 if d>.5 else .055
    o.update(t=t,dz=(-.05-b*math.cos(w-1.0))*forza,roll=.035*math.sin(w2+.6)*forza,pitch=.020*math.sin(w)*forza-(.05 if d<.5 else 0),piega=.12*math.sin(w2+1.2)*forza,collo=.05*math.sin(w+.8)*forza,testa=-.06*math.sin(w+.8)*forza,colloz=-.06*math.sin(w2+1.2)*forza,testaz=-.05*math.sin(w2+1.2)*forza,codam=.13,codaw=2*math.pi/T,codaf=2.2,coda=.02*math.sin(w))
    for l,s in(('as',1),('ad',-1)): o[l]=dict(fk=(.10*math.sin(w2*2+s),.10+.08*math.sin(w2*2),0))
    return o
ls_=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a))))
RP=dict(T=1.25,S=.92,d=.62,alz=.11); RC=dict(T=.66,S=1.10,d=.44,alz=.20); VRP=RP['S']/(RP['d']*RP['T']); VRC=RC['S']/(RC['d']*RC['T'])
def quattro(t,T,S,d,fasi,alz=.10,forza=1.):
    o={}; f0=t/T
    for k,f in fasi.items():
        p=(f0+f)%1
        if p<d: q=p/d; x=S*(.5-q); z=0; a=-.30*ls_(q,.7,1.)
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=S*(-.5+e); z=alz*math.sin(math.pi*q); a=-.30*(1-q)-.30*math.sin(math.pi*q)
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza)
    w=4*math.pi*f0; w2=2*math.pi*f0; o.update(t=t,dz=(-.012-.016*math.cos(w))*forza,roll=.030*math.sin(w2)*forza,pitch=.014*math.sin(w+.5)*forza,piega=.06*math.sin(w2)*forza,collo=.03*math.sin(w)*forza,testa=-.03*math.sin(w+.4)*forza,testaz=-.05*math.sin(w2)*forza,codam=.12,codaw=2*math.pi/T); return o
TP=dict(T=1.2,S=.52,d=.66,fasi=dict(**{'as':0},ad=.5,ps=.72,pd=.22),alz=.09); TC=dict(T=.50,S=.62,d=.46,fasi=dict(**{'as':0},ad=.5,ps=.5,pd=0.),alz=.12); VTP=TP['S']/(TP['d']*TP['T']); VTC=TC['S']/(TC['d']*TC['T'])
fermo_r=lambda t:dict(t=t,dz=-.035+.010*math.sin(t*1.9),sch2=.012*math.sin(t*1.9),collo=.03*math.sin(t*1.1),testa=.02*math.sin(t*1.5+1),testaz=.05*math.sin(t*.8),codam=.08,codaw=1.5,ps=dict(x=.10,z=0,a=0),pd=dict(x=-.12,z=0,a=0),**{'as':dict(fk=(.05*math.sin(t*2.1),.1,0)),'ad':dict(fk=(.05*math.sin(t*2.1+1),.1,0))})
fermo_c=lambda t:dict(t=t,dz=-.010+.008*math.sin(t*2.),sch2=.008*math.sin(t*2.),collo=.03*math.sin(t*1.2),testa=.02*math.sin(t*1.6+1),testaz=.05*math.sin(t*.9),codam=.10,codaw=1.7)
if __name__=='__main__':
    for q in(rex(),tricera()): print(len(q.P),q.P.min(0),q.P.max(0),np.abs(q.W.sum(1)-1).max())
