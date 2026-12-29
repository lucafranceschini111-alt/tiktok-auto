"""Caimano a cubetti con scheletro e coda. Muso verso +x, terra a z=0, metri."""
from bestie import *
import bestie
VC=.0235
class Rettile(Forma):
    """come Forma, piu quattro ossa di coda"""
    def scheletro(s,p):
        tutte=s.NO; s.NO=[n for n in tutte if n[:4]!='coda']; r_,t_=super().scheletro(p); ii=[s.IX[n] for n in s.NO]; s.NO=tutte; R=np.zeros((len(tutte),3,3)); T=np.zeros((len(tutte),3)); R[ii]=r_; T[ii]=t_; g=p.get; t=g('t',0); am=g('codaamp',.10); w=g('codav',2.4); alz=g('coda',0.); rit=g('codarit',.85); f='bacino'
        for i in range(4):
            n=f'coda{i+1}'; k,kp=s.IX[n],s.IX[f]; g0=s.OS[n][1]; J=R[kp]@g0+T[kp]; R[k]=R[kp]@ry(-alz*(1 if i else .5)+g('codac',0)*(i-1))@rz(am*(.6+.25*i)*math.sin(t*w-i*rit)+g('codapiega',0)); T[k]=J-R[k]@g0; f=n
        return R,T
def caimano():
    f=Rettile(); OS={'bacino':(None,A(-.46,0,.30),A(-.15,0,.30)),'addome':('bacino',A(-.15,0,.30),A(.15,0,.30)),'torace':('addome',A(.15,0,.30),A(.48,0,.31)),'collo':('torace',A(.48,0,.31),A(.76,0,.34)),'testa':('collo',A(.76,0,.345),A(1.34,0,.33)),'mandibola':('testa',A(.82,0,.290),A(1.32,0,.27)),
     'coda1':('bacino',A(-.52,0,.30),A(-.85,0,.265)),'coda2':('coda1',A(-.85,0,.265),A(-1.17,0,.215)),'coda3':('coda2',A(-1.17,0,.215),A(-1.48,0,.165)),'coda4':('coda3',A(-1.48,0,.165),A(-1.84,0,.125))}
    lati(OS,(.37,.165,.26),(.25,.285,.18),(.37,.30,.065),(.47,.31,.022),(-.41,.165,.26),(-.28,.29,.185),(-.45,.30,.075),(-.31,.32,.022)); f.sole=(.42,-.38)
    f.CH={'naso':('testa',(1.36,0,.40)),'fronte':('testa',(.86,0,.50)),'occhio':('testa',(.93,0,.49)),'zanna':('testa',(1.27,.05,.30)),'bocca':('mandibola',(1.30,0,.30)),'spalla':('torace',(.35,0,.50)),'schiena':('addome',(0,0,.50)),'centro':('addome',(0,0,.28)),'groppa':('bacino',(-.46,0,.48)),'coda':('coda4',(-1.80,0,.16)),'manos':('manos',(.50,.31,.03)),'manod':('manod',(.50,-.31,.03))}
    P=griglia((-1.90,-.44,0),(.86,.44,.62),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    pi=lambda a,b,ra,rb,sy: cono(P,a,b,ra,rb,sy)
    metti(pi(A(-.46,0,.285),A(-.02,0,.285),.155,.180,1.32),0); metti(pi(A(-.02,0,.285),A(.36,0,.295),.180,.160,1.34),0); metti(pi(A(.36,0,.30),A(.78,0,.345),.160,.118,1.36),0)
    metti(pi(A(-.46,0,.285),A(-.85,0,.255),.152,.118,1.05),1); metti(pi(A(-.85,0,.255),A(-1.17,0,.21),.118,.092,.85),1); metti(pi(A(-1.17,0,.21),A(-1.48,0,.165),.092,.070,.65),1); metti(pi(A(-1.48,0,.165),A(-1.84,0,.125),.070,.034,.55),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.37,sg*.15,.265),o('omero')[2],.088,.058),k); metti(cono(P,o('avam')[1],o('avam')[2],.058,.040),k); metti(ell(P,(.42,sg*.305,.030),(.070,.052,.034)),k)
        metti(cono(P,A(-.41,sg*.15,.265),o('femore')[2],.108,.070),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.070,.044),k+6); metti(ell(P,(-.38,sg*.31,.032),(.092,.058,.036)),k+6)
        for j in range(4): # dita
            a=(j-1.5)*.34; metti(cono(P,A(.44,sg*.305,.024),A(.44+.105*math.cos(a),sg*(.305+.105*math.sin(a)),.014),.020,.015),k); metti(cono(P,A(-.33,sg*.315,.024),A(-.33+.13*math.cos(a),sg*(.315+.13*math.sin(a)),.014),.022,.016),k+6)
    on=(F<=1)&(z>0); nf=n_(P,34); ng=n_(P,7,3); sq=(np.sin(x*92)*np.sin(np.arctan2(y,z-.27)*22)>.25)
    b=lin('#5d6a34'); col=b*(.72+.55*nf[...,None]); col=col*np.where(sq&(z<.40),.80,1.04)[...,None]
    band=np.clip((np.sin(x*17.5+1.6*(ng-.5)*2)-.25)*3,0,1)*np.clip((z-.17)/.10,0,1)*(parte<2); col=col*(1-.62*band[...,None]); col+=lin('#8d8a3e')*.18*(ng[...,None]>.55)
    # pancia crema con piastre quadrate
    zp=np.where(parte==1,.235-(-.46-x)*.115,.205); pa=(z<zp)&(parte<2); cr=lin('#e9dca4')*(.88+.18*nf[...,None]); cr=np.where((np.modf(abs(x*13))[0]<.17)[...,None],cr*.74,cr); tr=np.clip((zp+.022-z)/.03,0,1)[...,None]*(parte<2)[...,None]; col=col*(1-tr)+cr*tr
    g=(parte>1); col[g]=(col*(.86+.25*(np.sin(z*110+x*40)>.2)[...,None]))[g]; m=g&(z<.035); col[m]*=.62
    k=pelle(on); f.add(P[k],col[k],parte[k],VC*1.02)
    # corazza: file di piastre ossee sulla schiena, doppia cresta sulla coda che diventa una
    sc=[]; scc=[]; scp=[]; scs=[]
    def alt(xx,yy,la): # superficie del dorso
        m=k&(abs(P[...,0]-xx)<VC*.7)&(abs(P[...,1]-yy)<VC*.8)&(parte<2); return P[m][:,2].max() if m.any() else None
    rr=np.random.default_rng(4)
    for i,xx in enumerate(np.arange(.66,-.50,-.064)):
        n=2 if xx>.50 else 3; la=.052 if n==3 else .060
        for j in range(-n,n+1):
            if j==0: continue
            yy=(abs(j)-.5)*la*np.sign(j)*(1+.18*math.sin(min(1,(.66-xx)/.5)*math.pi)); h=alt(xx,yy,0)
            if h is None: continue
            for a in(-1,0,1):
                for e in range((3 if a==-1 else 2 if a==0 else 1)-(abs(j)>=3)): sc.append((xx+a*.0165,yy,h+.012+e*.0135)); scc.append(lin('#98a24e')*(1.18 if e else .86)*rr.uniform(.85,1.12)*(.62 if math.sin(xx*17.5)>.35 else 1.)); scp.append(50); scs.append(.0175)
    for i,xx in enumerate(np.arange(-.52,-1.80,-.052)):
        u=(-.52-xx)/1.28; for_=[-1,1] if u<.52 else [0]
        for j in for_:
            yy=j*mix_(.070,.020,u/.52); h=alt(xx,yy,0)
            if h is None: h=.27-u*.12
            H=int(round(mix_(4,5.5,u/.52) if u<.52 else mix_(6,2.4,(u-.52)/.48)))
            for a in(-1,0,1):
                for e in range(max(1,H-(1+a)*1)): sc.append((xx+a*.0150-e*.0035,yy,h+.010+e*.0135)); scc.append(lin('#98a24e')*(.80+.10*e)*rr.uniform(.85,1.12)*(.60 if math.sin(xx*17.5)>.35 else 1.)); scp.append(51); scs.append(.0165)
    f.add(np.array(sc),np.array(scc),np.array(scp),np.array(scs))
    # unghie
    for sg,p,q in((1,40,8),(-1,41,11)):
        Q=[(.548+h*.010-abs(j-1.5)*.012,sg*(.305+(j-1.5)*.052),.016) for j in range(4) for h in range(3)]; f.add(np.array(Q),np.tile(lin('#1c1a14'),(len(Q),1)),p,.012); Q=[(-.198+h*.010-abs(j-1.5)*.014,sg*(.315+(j-1.5)*.062),.016) for j in range(4) for h in range(3)]; f.add(np.array(Q),np.tile(lin('#1c1a14'),(len(Q),1)),q,.012)
    # testa: cranio largo, muso lungo e piatto, occhi e narici in alto
    V=.0150; P=griglia((.68,-.24,.285),(1.42,.24,.56),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,50); ng=n_(P,15,2); u=np.clip((x-.86)/.48,0,1)
    lar=.178-.085*u**.8+.012*np.exp(-((u-.90)/.10)**2); hh=.118-.066*u**.75; mus=np.where((x>.80)&(x<1.40),((ay/lar)**2.6+(np.clip(z-.312,0,9)/hh)**2.2)**(1/2.4)+np.clip((x-1.335)/.045,0,2)**2*.9,9.); cr=ell(P,(.855,0,.355),(.150,.172,.098)); gu=ell(Pa,(.86,.125,.330),(.13,.075,.070)); oc=ell(Pa,(.945,.072,.448),(.062,.046,.052)); so=ell(Pa,(.93,.072,.478),(.070,.034,.024)); na=ell(P,(1.330,0,.372),(.042,.052,.026)); ta=np.where((x>.74)&(x<.90)&(ay<.118)&(z<.462)&(z>.40),.9,9.)
    F=np.minimum.reduce([mus,cr,gu,oc,so,na,ta]); on=(F<=1)&(z>.300); col=lin('#59662f')*(.74+.52*nf[...,None])*np.where(np.sin(x*105)*np.sin(y*105)>.3,.84,1.03)[...,None]; ma=(ng>.60)&(z>.33); col[ma]*=.66; b=np.sin(x*24)>.45; col[b&(z>.34)&(x>1.0)]*=.70
    lab=(z<.336)&(ay>lar*.55); col[lab]=(lin('#cfc284')*(.84+.26*nf[...,None])*np.where((np.sin(x*52)>.62)[...,None],.45,1.))[lab]
    col[(oc<1.06)&(z>.45)]=(lin('#6c7838')*(.8+.4*nf[...,None]))[(oc<1.06)&(z>.45)]
    # ponte osseo tra gli occhi ("occhiali")
    br=(abs(x-1.005)<.012)&(ay<.075)&(z>.40); col[br]*=1.35
    fr=oc<1.10; e=np.hypot((x-.957)*.95,(z-.452)*1.1); la=fr&(ay>.082); col[la&(e<.036)]=lin('#15160c'); col[la&(e<.0265)]=lin('#d7d63c'); col[la&(abs(x-.957)<.0085)&(abs(z-.452)<.021)]=lin('#050504')
    e=np.hypot((ay-.074)*.95,(z-.452)*1.1); da=fr&(x>.972); col[da&(e<.034)]=lin('#15160c'); col[da&(e<.0245)]=lin('#d7d63c'); col[da&(abs(ay-.074)<.0085)&(abs(z-.452)<.020)]=lin('#050504')
    nr=(np.hypot(ay-.022,x-1.335)<.0125)&(z>.375); col[nr]=lin('#0b0b08'); den=(z<.300+V*1.05)&(ay<lar-.030)&(x<1.352); col[den]=(lin('#e8c79a')*(.9+.15*nf[...,None]))[den]; col[den&(ay<.012)]*=.86; k=pelle(on); f.add(P[k],col[k],30,V)
    # mandibola
    P=griglia((.72,-.24,.19),(1.42,.24,.32),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,50); ng=n_(P,15,2); u=np.clip((x-.86)/.48,0,1); lar2=.166-.086*u**.8; h2=.080-.040*u**.7; q=np.where((x>.76)&(x<1.37),((ay/lar2)**2.6+(np.clip(.298-z,0,9)/h2)**2.2)**(1/2.4)+np.clip((x-1.31)/.045,0,2)**2*.9,9.); on=(q<=1)&(z<.300); col=lin('#ddcf96')*(.82+.28*nf[...,None]); col[(ng>.57)&(z<.285)]*=.40; col[(np.sin(x*50+1)>.5)&(z>.255)&(z<.285)]*=.42
    t=z>.300-V*1.05; q=ay<lar2-.030; col[t&q&(x<1.33)]=(lin('#efc39a')*(.9+.15*nf[...,None]))[t&q&(x<1.33)]; li=t&(ay<lar2*.50)&(x<1.24)&(x>.84); col[li]=(lin('#e8967c')*(.9+.15*nf[...,None]))[li]; k=pelle(on); f.add(P[k],col[k],31,V)
    # denti: tanti, a coni, lunghezze diverse
    VDc=.0100
    for sup,p in((1,30),(0,31)):
        D=[]
        for sg in(1,-1):
            for j in range(18):
                xx=1.335-j*.0262-(0 if sup else .013); uu=np.clip((xx-.86)/.48,0,1); l=(.178-.085*uu**.8+.012*math.exp(-((uu-.90)/.10)**2) if sup else .166-.086*uu**.8)-.020; L_=[5,6,4,7,5,4,3,4,6,7,6,4,4,3,3,3,2,2][j]-(0 if sup else 1); xx=xx if j else 1.345
                if j==0: l=.045
                if xx<.90: continue
                for h in range(max(2,L_)):
                    zz=(.300-h*VDc) if sup else (.296+h*VDc)
                    for a in range(2 if h<L_*.55 else 1):
                        for b_ in range(2 if h<L_*.4 else 1): D.append((xx-a*VDc,sg*(l-b_*VDc),zz))
        for y_ in(-.022,0,.022):
            for h in range(3 if y_ else 2): D.append((1.352 if sup else 1.335,y_,(.300-h*VDc) if sup else (.298+h*VDc)))
        f.add(np.array(D),np.tile(lin('#fffbea'),(len(D),1)),p,VDc*1.08)
    f.PC=None; bs=f.chiudi(OS,A(.80,0,.34),1.10,((.20,.31),(.20,.31)))
    j=3; xx=(1.335-j*.0262-.80)*1.10+.80; f.den=np.where((f.parte==30)&(f.sz<.0125)&(f.sz>.0110)&(f.P[:,1]<-.05)&(abs(f.P[:,0]-xx+.005)<.0125))[0]
    # pesi di coda e piastre
    d=np.stack([seg(f.P,OS[o][1],OS[o][2])[0] for o in('bacino','coda1','coda2','coda3','coda4')],1); w=np.exp(-(d-d.min(1,keepdims=True))/.035); w[w<.02]=0; w/=w.sum(1,keepdims=True); m=(f.parte==1)|(f.parte==51); f.W[m]=0; f.W[np.ix_(m,[f.IX[o] for o in('bacino','coda1','coda2','coda3','coda4')])]=w[m]
    os_=('bacino','addome','torace','collo'); d=np.stack([seg(f.P,OS[o][1],OS[o][2])[0] for o in os_],1); w=np.exp(-(d-d.min(1,keepdims=True))/.05); w[w<.02]=0; w/=w.sum(1,keepdims=True); m=f.parte==50; f.W[m]=0; f.W[np.ix_(m,[f.IX[o] for o in os_])]=w[m]
    return f
mix_=lambda a,b,k:a+(b-a)*k
PC=dict(T=1.05,S=.34,d=.66); VELC=PC['S']/(PC['d']*PC['T'])
def cammina(t,forza=1.):
    """passo del caimano: zampe in diagonale, corpo che serpeggia"""
    o={}; f0=t/PC['T']
    for k,f in dict(ps=0,ad=.04,pd=.5,**{'as':.54}).items():
        p=(f0+f)%1; d=PC['d']
        if p<d: q=p/d; x=PC['S']*(.5-q); z=0; a=-.4*max(0,(q-.75)/.25)**2
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=PC['S']*(-.5+e); z=.075*math.sin(math.pi*q); a=-.4*(1-q)**1.5+.2*math.sin(math.pi*q)
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza)
    w=2*math.pi*f0; o.update(t=t,dz=.035+.008*math.sin(2*w),piega=.20*math.sin(w)*forza,colloz=-.10*math.sin(w)*forza,testaz=-.07*math.sin(w)*forza,codaamp=.24*forza,codav=2*math.pi/PC['T'],roll=.03*math.sin(w)); return o
def nuota_c(t,f=1.):
    """a galla: zampe lungo i fianchi, coda che spinge"""
    fa=dict(fk=(-1.35,-.25,-.3,-.10)); return dict(t=t,piega=.10*math.sin(t*4.2)*f,colloz=-.06*math.sin(t*4.2)*f,codaamp=.34*f+.05,codav=4.2,codarit=1.0,**{'as':fa,'ad':fa},ps=dict(fk=(-1.2,-.5,-.6,-.10)),pd=dict(fk=(-1.2,-.5,-.6,-.10)))
fermo_c=lambda t:dict(t=t,dz=.006*math.sin(t*1.8),codaamp=.10,codav=1.3)
if __name__=='__main__':
    q=caimano(); print(len(q.den),len(q.P),q.P.min(0),q.P.max(0)); import felini; P=felini.felino('giag')[0]; print(len(P))
