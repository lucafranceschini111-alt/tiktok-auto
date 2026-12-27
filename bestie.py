"""Gorilla e grizzly a cubetti con scheletro. Muso verso +x, terra a z=0, metri."""
from felini import A,ry,rz,rx,seg,ell,griglia,pelle,ang,ik,ort,rumore,lin,CV,CF,VB,VT,VD,andatura,VEL,fermo,np,math
n_=lambda P,f,o=0:rumore(P[...,0]*f+o+20,P[...,1]*f+o+20,P[...,2]*f+o+20)
def cono(P,a,b,ra,rb,sy=1.): d,t=seg(P*[1,1/sy,1],a*[1,1/sy,1],b*[1,1/sy,1]); return d/(ra+(rb-ra)*t)
def lati(OS,om,av,ma,fi,fe,ti,pi,pf):
    for s,g in(('s',1),('d',-1)):
        m=lambda q:A(q[0],g*q[1],q[2]); OS['omero'+s]=('torace',m(om),m(av)); OS['avam'+s]=('omero'+s,m(av),m(ma)); OS['mano'+s]=('avam'+s,m(ma),m(fi)); OS['femore'+s]=('bacino',m(fe),m(ti)); OS['tibia'+s]=('femore'+s,m(ti),m(pi)); OS['piede'+s]=('tibia'+s,m(pi),m(pf))
class Forma:
    def __init__(s): s.L=[]
    def add(s,P,c,parte,V): s.L.append((np.asarray(P,float),np.clip(c,0,1),np.full(len(P),parte) if np.ndim(parte)==0 else parte,np.full(len(P),V) if np.ndim(V)==0 else V))
    def chiudi(s,OS,PT,KT,pesi):
        s.OS=OS; s.NO=list(OS); s.IX={n:i for i,n in enumerate(s.NO)}; P,c,parte,sz=[np.concatenate(k) for k in zip(*s.L)]; P=P.copy(); h=(parte==30)|(parte==31); P[h]=(P[h]-PT)*KT+PT; sz[h]*=KT; W=np.zeros((len(P),len(s.NO)))
        def pesa(m,ossa,q=.03):
            d=np.stack([seg(P[m],OS[o][1],OS[o][2])[0] for o in ossa],1); w=np.exp(-(d-d.min(1,keepdims=True))/q); w[w<.02]=0; W[np.ix_(m,[s.IX[o] for o in ossa])]=w/w.sum(1,keepdims=True)
        pesa(parte==0,['bacino','addome','torace','collo'],.06)
        for l,k in(('s',2),('d',5)):
            for kk,tr,os_,(z0,z1) in((k,'torace',('omero','avam','mano'),pesi[0]),(k+6,'bacino',('femore','tibia','piede'),pesi[1])):
                m=parte==kk; pesa(m,[o+l for o in os_],.024); h=np.clip((P[:,2]-z0)/(z1-z0),0,1); h=h*h*(3-2*h)*.85; W[m]*=(1-h[m])[:,None]; W[m,s.IX[tr]]+=h[m]
        W[parte==30,s.IX['testa']]=1; W[parte==31,s.IX['mandibola']]=1
        for p,o in((40,'manos'),(41,'manod')): W[parte==p,s.IX[o]]=1
        s.P,s.c,s.W,s.sz,s.parte=P,c,W,sz,parte
        for q in s.CH:
            if s.CH[q][0] in('testa','mandibola'): s.CH[q]=(s.CH[q][0],tuple((np.array(s.CH[q][1])-PT)*KT+PT))
    def scheletro(s,p):
        OS=s.OS; g=p.get; R={};J={}; R['bacino']=rz(-g('piega',0)*.5)@ry(g('pitch',0))@rx(g('roll',0)); J['bacino']=OS['bacino'][1]+A(g('dx',0),g('dy',0),g('dz',0))
        def fig(n,loc): f=OS[n][0]; R[n]=R[f]@loc; J[n]=J[f]+R[f]@(OS[n][1]-OS[f][1])
        pi=g('piega',0); fig('addome',ry(g('sch1',0))@rz(pi*.5)); fig('torace',ry(g('sch2',0))@rz(pi*.5)); fig('collo',ry(g('collo',0))@rz(g('colloz',0))); fig('testa',ry(g('testa',0))@rz(g('testaz',0))@rx(g('testax',0))); fig('mandibola',ry(-g('bocca',0)))
        for l,sg in(('s',1),('d',-1)):
            for tipo,o1,o2,o3,tr,pg,sx in(('a','omero','avam','mano','torace',-1,s.sole[0]),('p','femore','tibia','piede','bacino',1,s.sole[1])):
                z=g(tipo+l) or dict(x=0,z=0,a=0); n1,n2,n3=o1+l,o2+l,o3+l; a0=J[tr]+R[tr]@(OS[n1][1]-OS[tr][1]); v1=(OS[n2][1]-OS[n1][1])[[0,2]]; v2=(OS[n3][1]-OS[n2][1])[[0,2]]
                if 'fk' in z: q=z['fk']; B=R[tr]@rx((q[3] if len(q)>3 else z.get('apri',0))*sg); R[n1]=B@ry(q[0]); J[n1]=a0; J[n2]=a0+R[n1]@(OS[n2][1]-OS[n1][1]); R[n2]=R[n1]@rz(-(q[4] if len(q)>4 else 0)*sg)@ry(q[1]); J[n3]=J[n2]+R[n2]@(OS[n3][1]-OS[n2][1]); R[n3]=R[n2]@ry(q[2])
                if 'fk' not in z or z.get('mix') is not None:
                    suolo=np.array([sx+z.get('x',0),z.get('z',0)]); pol=OS[n3][1][[0,2]]-np.array([sx,0]); ca,sa=math.cos(z.get('a',0)),math.sin(z.get('a',0)); pu=suolo+np.array([pol[0]*ca-pol[1]*sa,pol[0]*sa+pol[1]*ca]); h=a0[[0,2]]; k,e=ik(h,pu,np.hypot(*v1),np.hypot(*v2),pg); dy=OS[n3][1][1]+z.get('y',0)-a0[1]; Ra=ry(ang(k-h)-ang(v1)); Rb=ry(ang(e-k)-ang(v2)); Rc=ry(z.get('a',0)); T2,T3=A(k[0],a0[1]+dy*.6,k[1]),A(e[0],a0[1]+dy,e[1])
                    if 'fk' in z:
                        m=z['mix']; mi=lambda U_,V_:ort(U_*(1-m)+V_*m); R[n1]=mi(Ra,R[n1]); J[n2]=J[n1]+R[n1]@(OS[n2][1]-OS[n1][1]); R[n2]=mi(Rb,R[n2]); J[n3]=J[n2]+R[n2]@(OS[n3][1]-OS[n2][1]); R[n3]=mi(Rc,R[n3])
                    else: R[n1],R[n2],R[n3]=Ra,Rb,Rc; J[n1],J[n2],J[n3]=a0,T2,T3
        return np.stack([R[n] for n in s.NO]),np.stack([J[n]-R[n]@OS[n][1] for n in s.NO])
    def vertici(s,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        """giro: rotazione 3x3 finale attorno all'origine dell'animale (per stare sul mappamondo)"""
        Rm,T=s.scheletro(p); M=np.einsum('ij,jkl->ikl',s.W,Rm); t=s.W@T; v0=np.einsum('ikl,il->ik',M,s.P)+t; off=np.einsum('ikl,vl->ivk',M,CV)*s.sz[:,None,None]; G=(giro if giro is not None else np.eye(3))@rz(yaw)*sc; loc=np.array(loc,float)
        return (v0[:,None]+off).reshape(-1,3)@G.T+loc,{n:(Rm[s.IX[o]]@A(*q)+T[s.IX[o]])@G.T+loc for n,(o,q) in s.CH.items()}
def denti(f,x,z,yc,lu,ld,larg):
    D=[];M=[]
    for sg in(1,-1):
        for h in range(lu): D+=[(x-a*VD,sg*(yc+b*VD),z-h*VD) for a in range(2 if h<lu*.6 else 1) for b in range(2 if h<lu*.5 else 1)]
        for h in range(ld): M+=[(x-.016-a*VD,sg*(yc-.010),z-.012+h*VD) for a in range(2 if h<ld*.6 else 1)]
        for j in range(4): D+=[(x-.045-j*.027,sg*(yc+.008+j*.003),z-.004-h*VD) for h in range(2)]; M+=[(x-.055-j*.027,sg*(yc+.004+j*.003),z-.010+h*VD) for h in range(2)]
    n=int(2*(yc-.014)/.013)+1
    for j in range(n): q=(j-(n-1)/2)*.013; D+=[(x+.014,q,z-.002),(x+.014,q,z-.002-VD)]; M+=[(x-.002,q,z-.010)]
    for q,p in((D,30),(M,31)): f.add(np.array(q),np.tile(lin('#fff6e0'),(len(q),1)),p,VD)
def occhi(col,P,x0,ez,ey,r,iride,bordo,pal,inc=.42):
    x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); fr=x>x0; sop=z-ez-(ay-ey)*inc; e=np.hypot(ay-ey,(z-ez)*1.05); k=r/.029; col[fr&(e<.043*k)&(sop<.030*k)]=lin(bordo); col[fr&(e<r)&(sop<.013*k)]=lin(iride); col[fr&(np.hypot(ay-ey+.004,z-ez+.002)<.0125*k)&(sop<.013*k)]=lin('#030202'); col[fr&(np.hypot(ay-ey-.009*k,z-ez-.004*k)<.0085)]=lin('#fffdf5'); col[fr&(abs(sop-.022*k)<.0095)&(abs(ay-ey)<.05*k)]=lin(pal)
def gorilla():
    f=Forma(); OS={'bacino':(None,A(-.42,0,.64),A(-.20,0,.72)),'addome':('bacino',A(-.20,0,.72),A(.05,0,.82)),'torace':('addome',A(.05,0,.82),A(.36,0,.98)),'collo':('torace',A(.36,0,1.02),A(.54,0,1.16)),'testa':('collo',A(.54,0,1.16),A(.82,0,1.14)),'mandibola':('testa',A(.60,0,1.075),A(.82,0,1.02))}
    lati(OS,(.30,.245,.98),(.25,.335,.57),(.36,.30,.19),(.42,.30,.045),(-.40,.15,.62),(-.20,.225,.38),(-.42,.20,.13),(-.26,.20,.04)); f.sole=(.40,-.32)
    f.CH={'naso':('testa',(.87,0,1.15)),'fronte':('testa',(.62,0,1.46)),'zanna':('testa',(.84,.04,1.04)),'bocca':('mandibola',(.84,0,1.05)),'spalla':('torace',(.25,0,1.22)),'petto':('torace',(.30,0,.66)),'centro':('addome',(-.05,0,.78)),'groppa':('bacino',(-.45,0,.86)),'manos':('manos',(.44,.30,.05)),'manod':('manod',(.44,-.30,.05))}
    P=griglia((-.85,-.52,0),(.72,.52,1.36),VB); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.40,0,.64),A(-.12,0,.72),.225,.275,.98),0); metti(cono(P,A(-.12,0,.72),A(.18,0,.86),.275,.285,1.05),0); metti(cono(P,A(.18,0,.88),A(.34,0,.98),.285,.235,1.16),0); metti(cono(P,A(.34,0,1.02),A(.52,0,1.18),.225,.165,1.0),0)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.29,sg*.25,.97),o('omero')[2],.178,.118,.92),k); metti(cono(P,o('avam')[1],o('avam')[2],.122,.078),k); metti(cono(P,o('mano')[1],A(.40,sg*.30,.08),.072,.078),k); metti(ell(P,(.425,sg*.30,.065),(.090,.082,.072)),k)
        metti(cono(P,A(-.38,sg*.14,.60),o('femore')[2],.195,.115,.82),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.112,.066),k+6); metti(ell(P,(-.30,sg*.20,.055),(.155,.078,.062)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,6,3); fl=n_(P*[1,1,.35],22,5)
    col=lin('#3b3944')*(.62+.85*nf[...,None]*fl[...,None]*2); g=np.clip((z-.74-.20*np.clip(x+.05,0,1))/.10,0,1)*np.clip((.26-x)/.12,0,1)*(parte==0); g=np.maximum(g,((parte>5)&(parte!=5)&(x<-.25)&(z>.42))*np.clip((z-.42)/.2,0,1)*.75); g=np.clip(g*(.75+.7*(ng-.4)),0,1)[...,None]; col=col*(1-g)+lin('#b9bcc4')*(.62+.75*nf[...,None])*g
    pe=(parte==0)&(ell(P,(.32,0,.66),(.20,.24,.16))<1)&(z<.74); col[pe]=(lin('#4a4344')*(.8+.4*nf[...,None]))[pe]
    ma=((parte>1)&(z<.105)); col[ma]=(lin('#3f393b')*(.8+.4*nf[...,None]))[ma]
    q=ma&(x>.36)&(abs((ay-.30)%.040)<.011)&(x<.6); col[q]*=.45; q=ma&(x<-.20)&(abs((ay-.20)%.036)<.010)&(x>-.45); col[q]*=.45
    k=pelle(on); k2=on&~k; k3=pelle(k2)&(z>.45); kk=k|k3; f.add(P[kk],col[kk],parte[kk],np.where((z>.4)[kk],VB*1.17,VB*1.02))
    # ciuffi di pelo che sporgono
    r=np.random.default_rng(5); C=np.argwhere(k&(z>.42)&((parte<=0)|(z>.5))); C=C[r.random(len(C))<.20]; p=P[tuple(C.T)]; cen=np.where((parte[tuple(C.T)]==0)[:,None],np.c_[p[:,0],0*p[:,0],.55+.35*np.clip(p[:,0]+.4,0,1)],np.c_[p[:,0],np.sign(p[:,1])*.29,p[:,2]]); d=p-cen; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.020+A(-.008,0,-.010),col[tuple(C.T)]*1.18,parte[tuple(C.T)],VB*.8)
    # testa
    P=griglia((.36,-.24,1.075),(.94,.24,1.60),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,46); ng=n_(P,14,2); fl=n_(P*[1,1,.35],34,5)
    sk=ell(P,(.60,0,1.245),(.175,.150,.150)); cr=ell(P,(.560,0,1.350),(.155,.088,.115)); br=ell(P,(.735,0,1.290),(.055,.122,.036)); mu=ell(P,(.765,0,1.130),(.105,.100,.082)); fa=ell(P,(.705,0,1.205),(.105,.112,.10)); na=ell(Pa,(.835,.030,1.178),(.040,.036,.028)); lb=ell(P,(.835,0,1.105),(.045,.078,.034)); ore=ell(Pa,(.585,.158,1.245),(.030,.022,.040)); gu=ell(Pa,(.60,.10,1.13),(.12,.075,.09))
    F=np.minimum.reduce([sk,cr,br,mu,fa,na,lb,ore,gu]); on=(F<=1)&(z>1.082); col=lin('#393740')*(.60+.85*nf[...,None]*fl[...,None]*2); cap=np.clip((z-1.33+.10*(ng-.5))/.13,0,1)[...,None]*.75; col=col*(1-cap)+lin('#6b4030')*(.60+.85*nf[...,None]*fl[...,None]*2)*cap
    pelle_=(x>.70)&(np.minimum.reduce([br*1.0,mu,fa*.98,na,lb])<1.06)&(z<1.325)&(ay<.128); col[pelle_]=(lin('#47403f')*(.80+.42*nf[...,None]))[pelle_]
    m=pelle_&(z<1.16)&(z>1.085); col[m]=(lin('#574d4a')*(.82+.36*nf[...,None]))[m]; m=pelle_&(br<1.05); col[m]=(lin('#3a3335')*(.85+.4*nf[...,None]))[m]
    ru=pelle_&(z<1.262)&(z>1.17)&(ay>.045)&(np.sin((z-ay*.8)*190)>.55); col[ru]*=.62
    occhi(col,P,.730,1.242,.057,.0255,'#e0912f','#0d0909','#171213',.25); nr=(np.hypot(ay-.028,z-1.170)<.0155)&(x>.835); col[nr]=lin('#0a0707'); col[(abs(ell(Pa,(.835,.030,1.178),(.040,.050,.040))-1)<.10)&(x>.82)&(z>1.16)]*=.65
    col[(ore<1.05)&(ell(Pa,(.60,.165,1.245),(.02,.03,.024))<1)]=lin('#4a3f3c'); dentro=(z<1.10)&(ell(P,(.76,0,1.09),(.112,.074,.2))<1); col[dentro]=lin('#8e2230'); k=pelle(on); f.add(P[k],col[k],30,VT)
    P=griglia((.50,-.16,.94),(.92,.16,1.10),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,46); r_=np.minimum(ell(P,(.725,0,1.050),(.150,.098,.075)),ell(P,(.80,0,1.035),(.070,.075,.052))); on=(r_<=1)&(z<1.078); col=lin('#4f4644')*(.80+.42*nf[...,None]); b=x<.68; col[b]=(lin('#37353d')*(.7+.7*nf[...,None]))[b]; t=z>1.078-VT*1.05; q=ell(P,(.735,0,1.07),(.125,.078,.3)); col[t&(q<1)]=lin('#9c2a38'); col[t&(ell(P,(.75,0,1.07),(.10,.042,.3))<1)]=lin('#d9606f'); col[t&(q>=1)]=lin('#2a2020'); k=pelle(on); f.add(P[k],col[k],31,VT)
    denti(f,.832,1.083,.050,6,5,.05); f.chiudi(OS,A(.56,0,1.16),1.12,((.72,1.0),(.42,.62))); return f
def orso():
    f=Forma(); OS={'bacino':(None,A(-.66,0,.80),A(-.34,0,.86)),'addome':('bacino',A(-.34,0,.86),A(.08,0,.88)),'torace':('addome',A(.08,0,.88),A(.54,0,.94)),'collo':('torace',A(.54,0,.97),A(.88,0,1.05)),'testa':('collo',A(.88,0,1.05),A(1.26,0,1.02)),'mandibola':('testa',A(.98,0,.975),A(1.24,0,.93))}
    lati(OS,(.46,.20,.82),(.36,.235,.50),(.44,.215,.17),(.54,.215,.045),(-.62,.17,.76),(-.45,.225,.45),(-.72,.205,.17),(-.52,.205,.045)); f.sole=(.50,-.58)
    f.CH={'naso':('testa',(1.36,0,1.04)),'fronte':('testa',(1.02,0,1.26)),'zanna':('testa',(1.27,.05,.92)),'bocca':('mandibola',(1.26,0,.96)),'spalla':('torace',(.40,0,1.30)),'petto':('torace',(.40,0,.62)),'centro':('addome',(-.10,0,.86)),'groppa':('bacino',(-.66,0,1.12)),'manos':('manos',(.64,.215,.05)),'manod':('manod',(.64,-.215,.05))}
    P=griglia((-1.10,-.48,0),(1.02,.48,1.42),VB); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.62,0,.82),A(-.20,0,.82),.300,.325,.95),0); metti(cono(P,A(-.20,0,.82),A(.40,0,.87),.325,.315,.95),0); metti(cono(P,A(.40,0,.95),A(.88,0,1.06),.285,.185,.92),0); metti(ell(P,(.36,0,1.17),(.30,.20,.16)),0); metti(ell(P,(-.98,0,.90),(.07,.055,.07)),0)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.44,sg*.19,.82),o('omero')[2],.205,.130,.85),k); metti(cono(P,o('avam')[1],o('avam')[2],.135,.092),k); metti(cono(P,o('mano')[1],A(.49,sg*.215,.08),.088,.090),k); metti(ell(P,(.535,sg*.215,.062),(.125,.102,.068)),k)
        metti(cono(P,A(-.62,sg*.16,.76),o('femore')[2],.245,.145,.80),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.142,.085),k+6); metti(ell(P,(-.60,sg*.205,.060),(.175,.092,.066)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,6,3); fl=n_(P*[1,1,.35],22,5); b=lin('#7a4a24'); s_=lin('#3a2313'); o_=lin('#c89a5e')
    k_=np.clip((.60-z)/.34,0,1)[...,None]*(parte>1)[...,None]; col=b*(1-k_)+s_*k_; g=np.clip((z-.98-.06*(ng-.5)*4)/.16,0,1)[...,None]*(parte==0)[...,None]*np.clip((x+.8)/.5,0,1)[...,None]; col=(col*(1-g*.8)+o_*g*.8)*(.60+.95*nf[...,None]*fl[...,None]*2)
    col[(z<.075)&(parte>1)]*=.7; q=(z<.10)&(parte>1)&((x>.56)|((x>-.54)&(x<-.2)))&(abs((ay-.210)%.042)<.011); col[q]*=.4
    k=pelle(on); k2=on&~k; k3=pelle(k2)&(z>.45); kk=k|k3; f.add(P[kk],col[kk],parte[kk],np.where((z>.4)[kk],VB*1.17,VB*1.02))
    r=np.random.default_rng(6); C=np.argwhere(k&(z>.40)); C=C[r.random(len(C))<.24]; p=P[tuple(C.T)]; pa=parte[tuple(C.T)]; cen=np.where((pa==0)[:,None],np.c_[p[:,0],0*p[:,0],0*p[:,0]+.86],np.c_[p[:,0],np.sign(p[:,1])*.19,p[:,2]]); d=p-cen; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.022+A(-.010,0,-.008),col[tuple(C.T)]*1.22,pa,VB*.8)
    # artigli: lunghi davanti, corti dietro
    for sg,p in((1,40),(-1,41)):
        Q=[]; 
        for j in range(5):
            yy=sg*(.215+(j-2)*.041); x0=.640-abs(j-2)*.014
            for h in range(9): u=h/8; Q+=[(x0+.100*u,yy+dy*VD*.5,.072+.020*math.sin(u*2.4)-.060*u*u) for dy in((-1,1) if h<6 else (0,))]
        f.add(np.array(Q),np.tile(lin('#ecd9ae'),(len(Q),1))*np.linspace(1.0,.9,len(Q))[:,None],p,VD*1.15)
        Q=[(-.440-abs(j-2)*.012+h*.010,sg*(.205+(j-2)*.036),.050-h*.005) for j in range(5) for h in range(4)]; f.add(np.array(Q),np.tile(lin('#cbb48a'),(len(Q),1)),8 if sg>0 else 11,VD)
    # testa
    P=griglia((.74,-.27,.94),(1.42,.27,1.34),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,46); ng=n_(P,14,2); fl=n_(P*[.5,1,.5],36,5)
    sk=ell(P,(1.00,0,1.100),(.185,.172,.150)); mu=ell(P,(1.215,0,1.020),(.145,.084,.074)); po=ell(P,(1.14,0,1.075),(.13,.066,.060)); gu=ell(Pa,(.985,.115,1.030),(.140,.105,.115)); lb=ell(Pa,(1.275,.034,1.000),(.070,.048,.046)); ore=ell(Pa,(.945,.140,1.245),(.036,.056,.056)); an=ell(Pa,(.985,.140,1.245),(.03,.034,.034)); na=ell(P,(1.350,0,1.050),(.032,.044,.032)); so=ell(Pa,(1.115,.062,1.160),(.050,.048,.024))
    F=np.minimum.reduce([sk,mu,po,gu,lb,ore,na,so]); on=(F<=1)&(z>.965)&~((an<1)&(ore>.5)&(x>.97)); col=(lin('#8a5a30')*(1-.35*ng[...,None])+lin('#c89a5e')*.25*ng[...,None])*(.62+.95*nf[...,None]*fl[...,None]*2); m=(np.minimum.reduce([mu,po,lb])<1.03)&(x>1.13); col[m]=(lin('#b98d5c')*(.84+.32*nf[...,None]))[m]; m=(gu<1.05)&(ay>.10); col[m]=(col*.86)[m]; m=(so<1.1); col[m]=(lin('#9a6a3c')*(.84+.32*nf[...,None]))[m]
    col[(ore<1.05)&(x>=.965)&(an<1.3)]=lin('#3a2416'); occhi(col,P,1.090,1.122,.072,.0265,'#d98a2a','#0e0805','#1c110a',.35)
    col[(na<1.07)&(x>1.322)]=lin('#17110f'); col[(np.hypot(ay-.020,z-1.046)<.011)&(x>1.35)]=lin('#030202'); col[(ay<.009)&(x>1.325)&(z<1.025)]=lin('#1c110d'); dentro=(z<.984)&(ell(P,(1.19,0,.97),(.145,.064,.2))<1); col[dentro]=lin('#8e2230'); k=pelle(on); f.add(P[k],col[k],30,VT)
    P=griglia((.86,-.18,.84),(1.36,.18,.99),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,46); r_=np.minimum(ell(P,(1.135,0,.945),(.180,.082,.062)),ell(P,(1.245,0,.930),(.060,.050,.040))); on=(r_<=1)&(z<.962); col=lin('#9c7347')*(.80+.42*nf[...,None]); t=z>.962-VT*1.05; q=ell(P,(1.155,0,.96),(.150,.062,.3)); col[t&(q<1)]=lin('#9c2a38'); col[t&(ell(P,(1.17,0,.96),(.12,.034,.3))<1)]=lin('#e0717c'); col[t&(q>=1)]=lin('#2a1512'); k=pelle(on); f.add(P[k],col[k],31,VT)
    denti(f,1.290,.964,.044,6,5,.045); f.chiudi(OS,A(.92,0,1.05),1.10,((.62,.90),(.58,.80))); return f
def polare():
    f=Forma(); OS={'bacino':(None,A(-.66,0,.80),A(-.34,0,.86)),'addome':('bacino',A(-.34,0,.86),A(.08,0,.88)),'torace':('addome',A(.08,0,.88),A(.54,0,.94)),'collo':('torace',A(.54,0,.97),A(.88,0,1.05)),'testa':('collo',A(.88,0,1.05),A(1.26,0,1.02)),'mandibola':('testa',A(.98,0,.975),A(1.24,0,.93))}
    lati(OS,(.46,.20,.82),(.36,.235,.50),(.44,.215,.17),(.54,.215,.045),(-.62,.17,.76),(-.45,.225,.45),(-.72,.205,.17),(-.52,.205,.045)); f.sole=(.50,-.58)
    f.CH={'naso':('testa',(1.36,0,1.04)),'fronte':('testa',(1.02,0,1.26)),'zanna':('testa',(1.27,.05,.92)),'bocca':('mandibola',(1.26,0,.96)),'spalla':('torace',(.40,0,1.30)),'petto':('torace',(.40,0,.62)),'centro':('addome',(-.10,0,.86)),'groppa':('bacino',(-.66,0,1.12)),'manos':('manos',(.64,.215,.05)),'manod':('manod',(.64,-.215,.05))}
    P=griglia((-1.10,-.48,0),(1.02,.48,1.42),VB); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.62,0,.82),A(-.20,0,.82),.300,.325,.95),0); metti(cono(P,A(-.20,0,.82),A(.40,0,.87),.325,.315,.95),0); metti(cono(P,A(.40,0,.95),A(.88,0,1.06),.285,.185,.92),0); metti(ell(P,(.34,0,1.09),(.32,.21,.16)),0); metti(ell(P,(-.98,0,.90),(.07,.055,.07)),0)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.44,sg*.19,.82),o('omero')[2],.205,.130,.85),k); metti(cono(P,o('avam')[1],o('avam')[2],.135,.092),k); metti(cono(P,o('mano')[1],A(.49,sg*.215,.08),.088,.090),k); metti(ell(P,(.535,sg*.215,.062),(.125,.102,.068)),k)
        metti(cono(P,A(-.62,sg*.16,.76),o('femore')[2],.245,.145,.80),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.142,.085),k+6); metti(ell(P,(-.60,sg*.205,.060),(.175,.092,.066)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,6,3); fl=n_(P*[1,1,.35],22,5); b=lin('#ece3cc'); s_=lin('#d6c7a2'); o_=lin('#fffaf0')
    k_=np.clip((.60-z)/.34,0,1)[...,None]*(parte>1)[...,None]; col=b*(1-k_)+s_*k_; g=np.clip((z-.98-.06*(ng-.5)*4)/.16,0,1)[...,None]*(parte==0)[...,None]*np.clip((x+.8)/.5,0,1)[...,None]; col=(col*(1-g*.8)+o_*g*.8)*(.80+.42*nf[...,None]*fl[...,None]*2)
    col[(z<.075)&(parte>1)]*=.86; q=(z<.10)&(parte>1)&((x>.56)|((x>-.54)&(x<-.2)))&(abs((ay-.210)%.042)<.011); col[q]*=.4
    k=pelle(on); k2=on&~k; k3=pelle(k2)&(z>.45); kk=k|k3; f.add(P[kk],col[kk],parte[kk],np.where((z>.4)[kk],VB*1.17,VB*1.02))
    r=np.random.default_rng(6); C=np.argwhere(k&(z>.40)); C=C[r.random(len(C))<.24]; p=P[tuple(C.T)]; pa=parte[tuple(C.T)]; cen=np.where((pa==0)[:,None],np.c_[p[:,0],0*p[:,0],0*p[:,0]+.86],np.c_[p[:,0],np.sign(p[:,1])*.19,p[:,2]]); d=p-cen; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.022+A(-.010,0,-.008),col[tuple(C.T)]*1.04,pa,VB*.8)
    # artigli: lunghi davanti, corti dietro
    for sg,p in((1,40),(-1,41)):
        Q=[]; 
        for j in range(5):
            yy=sg*(.215+(j-2)*.041); x0=.640-abs(j-2)*.014
            for h in range(9): u=h/8; Q+=[(x0+.100*u,yy+dy*VD*.5,.072+.020*math.sin(u*2.4)-.060*u*u) for dy in((-1,1) if h<6 else (0,))]
        f.add(np.array(Q),np.tile(lin('#2a2420'),(len(Q),1))*np.linspace(1.0,.9,len(Q))[:,None],p,VD*1.15)
        Q=[(-.440-abs(j-2)*.012+h*.010,sg*(.205+(j-2)*.036),.050-h*.005) for j in range(5) for h in range(4)]; f.add(np.array(Q),np.tile(lin('#2a2420'),(len(Q),1)),8 if sg>0 else 11,VD)
    # testa
    P=griglia((.74,-.27,.94),(1.42,.27,1.34),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,46); ng=n_(P,14,2); fl=n_(P*[.5,1,.5],36,5)
    sk=ell(P,(1.00,0,1.100),(.185,.172,.150)); mu=ell(P,(1.225,0,1.018),(.155,.080,.070)); po=ell(P,(1.14,0,1.075),(.13,.066,.060)); gu=ell(Pa,(.985,.115,1.030),(.140,.105,.115)); lb=ell(Pa,(1.275,.034,1.000),(.070,.048,.046)); ore=ell(Pa,(.945,.140,1.245),(.036,.056,.056)); an=ell(Pa,(.985,.140,1.245),(.03,.034,.034)); na=ell(P,(1.350,0,1.050),(.032,.044,.032)); so=ell(Pa,(1.115,.062,1.160),(.050,.048,.024))
    F=np.minimum.reduce([sk,mu,po,gu,lb,ore,na,so]); on=(F<=1)&(z>.965)&~((an<1)&(ore>.5)&(x>.97)); col=(lin('#efe7d2')*(1-.10*ng[...,None]))*(.80+.42*nf[...,None]*fl[...,None]*2); m=(np.minimum.reduce([mu,po,lb])<1.03)&(x>1.13); col[m]=(lin('#f6f0e0')*(.84+.32*nf[...,None]))[m]; m=(gu<1.05)&(ay>.10); col[m]=(col*.95)[m]; m=(so<1.1); col[m]=(lin('#efe6cf')*(.84+.32*nf[...,None]))[m]
    col[(ore<1.05)&(x>=.965)&(an<1.3)]=lin('#6f655a'); occhi(col,P,1.090,1.122,.072,.0265,'#3a2314','#0e0805','#8f8571',.35)
    col[(na<1.07)&(x>1.322)]=lin('#17110f'); col[(np.hypot(ay-.020,z-1.046)<.011)&(x>1.35)]=lin('#030202'); col[(ay<.009)&(x>1.325)&(z<1.025)]=lin('#3a3230'); dentro=(z<.984)&(ell(P,(1.19,0,.97),(.145,.064,.2))<1); col[dentro]=lin('#8e2230'); k=pelle(on); f.add(P[k],col[k],30,VT)
    P=griglia((.86,-.18,.84),(1.36,.18,.99),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,46); r_=np.minimum(ell(P,(1.135,0,.945),(.180,.082,.062)),ell(P,(1.245,0,.930),(.060,.050,.040))); on=(r_<=1)&(z<.962); col=lin('#e9e0c8')*(.80+.42*nf[...,None]); t=z>.962-VT*1.05; q=ell(P,(1.155,0,.96),(.150,.062,.3)); col[t&(q<1)]=lin('#9c2a38'); col[t&(ell(P,(1.17,0,.96),(.12,.034,.3))<1)]=lin('#e0717c'); col[t&(q>=1)]=lin('#2a1512'); k=pelle(on); f.add(P[k],col[k],31,VT)
    denti(f,1.290,.964,.044,6,5,.045); f.chiudi(OS,A(.92,0,1.05),1.02,((.62,.90),(.58,.80))); return f
if __name__=='__main__':
    for q in(gorilla(),polare()): print(len(q.P),q.P.min(0),q.P.max(0))
