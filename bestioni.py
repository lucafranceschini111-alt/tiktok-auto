"""Elefante africano e rinoceronte bianco a cubetti. Muso verso +x, terra a z=0. 1 unita' = 2,2 metri veri."""
from dino import *
import dino
NT=7
class Pachi(Dino):
    """come Dino, piu' proboscide a 7 ossa e orecchie che si aprono"""
    def chiudi(s,OS,pesi,nz=.07):
        s.bipede=False; super().chiudi(OS,pesi,nz); s.base=[n for n in s.NO if n[:3] not in('tro','ore')]
        m=s.parte==50
        if m.any():
            ossa=['testa']+[f'tro{i}' for i in range(1,NT+1)]; seg_=[(OS['tro1'][1]+A(-.10,0,.12),OS['tro1'][1])]+[OS[o][1:] for o in ossa[1:]]
            d=np.stack([seg(s.P[m],*q)[0] for q in seg_],1); w=np.exp(-(d-d.min(1,keepdims=True))/.035); w[w<.02]=0; W=np.zeros((m.sum(),len(s.NO))); W[:,[s.IX[o] for o in ossa]]=w/w.sum(1,keepdims=True); s.W[m]=W
        for p,o in((51,'orecs'),(52,'orecd')):
            m=s.parte==p
            if m.any(): h=np.clip((.93-s.P[m,0])/.10,0,1); W=np.zeros((m.sum(),len(s.NO))); W[:,s.IX[o]]=h; W[:,s.IX['testa']]=1-h; s.W[m]=W
    def scheletro(s,p):
        no=s.NO; s.NO=s.base; R,Tr=super().scheletro(p); s.NO=no; R={n:R[i] for i,n in enumerate(s.base)}; Tr={n:Tr[i] for i,n in enumerate(s.base)}; OS=s.OS
        if 'tro1' in OS:
            q=list(p.get('tro',())); q+= [0]*(NT-len(q)); z=list(p.get('troz',())); z+=[0]*(NT-len(z)); f='testa'
            for i in range(NT): n=f'tro{i+1}'; J=R[f]@OS[n][1]+Tr[f]; R[n]=R[f]@rz(z[i]*(1 if i<2 else 0))@ry(q[i])@rx(z[i]*(0 if i<2 else 1)); Tr[n]=J-R[n]@OS[n][1]; f=n
        for n,sg,k in(('orecs',1,'ores'),('orecd',-1,'ored')):
            if n in OS: a=p.get('ore',0)+p.get(k,0); J=R['testa']@OS[n][1]+Tr['testa']; R[n]=R['testa']@rz(-sg*a)@rx(sg*.10*a); Tr[n]=J-R[n]@OS[n][1]
        return np.stack([R[n] for n in s.NO]),np.stack([Tr[n] for n in s.NO])
def curva(Q,C,p0,p1,p2,r0,n,V,ca,cb,esp=.72,rmin=.004,anelli_=.0):
    for i in range(n):
        u=i/(n-1); c=(1-u)**2*p0+2*u*(1-u)*p1+u*u*p2; d=2*(1-u)*(p1-p0)+2*u*(p2-p1); d/=np.linalg.norm(d); a_=np.cross(d,A(0,1,0)); a_/=np.linalg.norm(a_); b_=np.cross(d,a_); r_=r0*(1-u)**esp+rmin; k=int(r_/V+.5)
        for q in range(-k,k+1):
            for w in range(-k,k+1):
                e=math.hypot(q,w)
                if e<=k+.25 and(e>k-1.1 or i>n-4): Q.append(c+a_*q*V+b_*w*V); C.append((ca*(1-min(1,u*1.6+.05))+cb*min(1,u*1.6+.05))*(.94+.06*((i*7+q*3+w*5)%3))*(1-anelli_*((i//2)%2)))
def elefante():
    f=Pachi(); f.sole=(.46,-.70); V=.034
    OS={'bacino':(None,A(-.70,0,1.16),A(-.30,0,1.16)),'addome':('bacino',A(-.30,0,1.16),A(.10,0,1.14)),'torace':('addome',A(.10,0,1.14),A(.55,0,1.18)),'collo':('torace',A(.55,0,1.30),A(.88,0,1.46)),'testa':('collo',A(.88,0,1.50),A(1.30,0,1.45)),'mandibola':('testa',A(1.04,0,1.22),A(1.24,0,1.06)),
     'coda1':('bacino',A(-1.02,0,1.30),A(-1.10,0,1.12)),'coda2':('coda1',A(-1.10,0,1.12),A(-1.13,0,.94)),'coda3':('coda2',A(-1.13,0,.94),A(-1.14,0,.78)),'coda4':('coda3',A(-1.14,0,.78),A(-1.14,0,.60))}
    lati(OS,(.44,.25,1.10),(.38,.285,.72),(.45,.285,.30),(.47,.285,.05),(-.70,.23,1.10),(-.60,.275,.68),(-.71,.27,.28),(-.69,.27,.05))
    T_=[A(1.29,0,1.42),A(1.385,0,1.20),A(1.435,0,.99),A(1.455,0,.79),A(1.455,0,.61),A(1.445,0,.45),A(1.435,0,.31),A(1.430,0,.18)]; RT=[.165,.135,.112,.094,.080,.069,.060,.054]
    for i in range(NT): OS[f'tro{i+1}']=('testa' if i==0 else f'tro{i}',T_[i],T_[i+1])
    for l,sg in(('s',1),('d',-1)): OS['orec'+l]=('testa',A(.93,sg*.235,1.56),A(.40,sg*.36,1.40))
    f.CH={'fronte':('testa',(1.20,0,1.80)),'cima':('testa',(1.0,0,1.92)),'occhio':('testa',(1.17,-.24,1.56)),'punta':('tro7',(1.43,0,.17)),'presa':('tro6',(1.36,0,.34)),'tromba4':('tro4',(1.455,0,.62)),'zannad':('testa',(1.80,-.235,1.02)),'zannas':('testa',(1.80,.235,1.02)),'zbased':('testa',(1.27,-.165,1.20)),'zmezzod':('testa',(1.58,-.22,.93)),'bocca':('mandibola',(1.24,0,1.12)),'petto':('torace',(.75,0,1.1)),'centro':('addome',(-.1,0,1.1)),'schiena':('addome',(-.1,0,1.62)),'spalla':('torace',(.45,0,1.68)),'pieded':('manod',(.46,-.28,.03)),'piedes':('manos',(.46,.28,.03))}
    P=griglia((-1.24,-.56,0),(1.02,.56,1.84),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.66,0,1.17),A(-.10,0,1.10),.425,.485,.94),0); metti(cono(P,A(-.10,0,1.10),A(.42,0,1.17),.485,.435,.92),0); metti(cono(P,A(.42,0,1.20),A(.90,0,1.48),.420,.270,.86),0); metti(ell(P,(.42,0,1.44),(.30,.24,.25)),0); metti(ell(P,(-.58,0,1.42),(.30,.23,.21)),0)
    for a,b,ra,rb in((A(-1.00,0,1.32),OS['coda1'][2],.055,.042),(*OS['coda2'][1:],.042,.034),(*OS['coda3'][1:],.034,.028),(*OS['coda4'][1:],.040,.050)): metti(cono(P,a,b,ra,rb),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.44,sg*.24,1.10),o('omero')[2],.235,.170,.80),k); metti(cono(P,o('avam')[1],o('avam')[2],.170,.138),k); metti(cono(P,o('mano')[1],A(.46,sg*.285,.08),.138,.150),k); metti(ell(P,(.475,sg*.285,.060),(.165,.158,.075)),k)
        metti(cono(P,A(-.68,sg*.22,1.08),o('femore')[2],.280,.180,.76),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.178,.130),k+6); metti(cono(P,o('piede')[1],A(-.69,sg*.27,.08),.130,.142),k+6); metti(ell(P,(-.68,sg*.27,.060),(.158,.150,.072)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,26); ng=n_(P,4,3); nm=n_(P,10,6)
    base=lin('#8a817c'); scu=lin('#67605f'); pol=lin('#b08a66'); h=np.clip((z-.85)/.7,0,1)[...,None]; col=base*(1-h*.55)+scu*h*.55; g=np.clip((.52-z)/.45,0,1)[...,None]*.55; col=col*(1-g)+pol*g; g=(np.clip((z-1.50)/.12,0,1)*np.clip((ng-.42)*4,0,1))[...,None]*.40; col=col*(1-g)+pol*g
    ru=(parte<=1)&(abs(np.sin(x*21+3.2*nm+z*3))<.13)&(ng>.35); col[ru]*=.66; ru=(parte>1)&(abs(np.sin(z*34+2.6*nm))<.17); col[ru]*=.66; ru=(parte<=0)&(abs(np.sin(z*20+x*4+3*nm))<.09); col[ru]*=.76
    col=col*(.72+.55*nf[...,None])
    for cx in(.475,-.68):
        q=(z<.085)&(parte>1)&(np.hypot(x-cx,ay-.28)>.125)&(x>cx+.02); an=np.arctan2(ay-.28,x-cx); col[q&(abs(np.sin(an*3.4))<.72)]=lin('#d9cbb2'); 
    col[(parte==1)&(z<.74)]=lin('#241f1f'); k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.4)[k],V*1.10,V*1.03))
    # testa
    V=.022; P=griglia((.66,-.36,.98),(1.52,.36,1.98),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,38); ng=n_(P,8,2); nm=n_(P,14,4)
    sk=ell(P,(1.00,0,1.60),(.295,.250,.320)); fr=cono(P,A(1.06,0,1.72),A(1.29,0,1.40),.200,.172,1.0); ba=cono(P,A(1.24,0,1.46),A(1.36,0,1.22),.180,.142,1.0); gu=ell(Pa,(1.08,.150,1.34),(.17,.105,.19)); zi=ell(Pa,(1.10,.170,1.60),(.13,.080,.10)); ma=ell(Pa,(1.235,.140,1.235),(.090,.075,.090)); so=ell(Pa,(1.165,.195,1.640),(.075,.050,.032)); F=np.minimum.reduce([sk,fr,ba,gu,zi,ma,so]); on=(F<=1)&(z>1.10)
    h=np.clip((z-1.35)/.45,0,1)[...,None]; col=lin('#918781')*(1-h*.6)+lin('#6a6262')*h*.6; g=(np.clip((z-1.78)/.1,0,1)*np.clip((ng-.4)*4,0,1))[...,None]*.45; col=col*(1-g)+lin('#b08a66')*g; ru=(abs(np.sin(z*46+2.4*nm+x*8))<.16)&(x>1.16); col[ru]*=.66; ru=(abs(np.sin(x*40+z*22+3*nm))<.10)&(x<1.16); col[ru]*=.74; col=col*(.74+.50*nf[...,None])
    e=np.hypot(x-1.178,(z-1.575)*1.15); la=ay>.17; col[la&(e<.052)]=lin('#3a3232'); col[la&(e<.034)]=lin('#120b08'); col[la&(e<.026)]=lin('#c9812b'); col[la&(e<.0135)]=lin('#050302'); col[la&(np.hypot(x-1.190,z-1.590)<.012)]=lin('#ffffff'); col[la&(abs(ell(Pa,(1.178,.2,1.568),(.078,.2,.064))-1)<.12)&(z<1.565)]*=.6
    on&=~((ell(P,(1.20,0,1.14),(.10,.07,.07))<1)); k=pelle(on); q=(ba[k]<1.03)&(P[k][:,2]<1.36)&(P[k][:,0]>1.24)&(abs(P[k][:,1])<.15); f.add(P[k],col[k],30,V)
    # labbro sotto
    P=griglia((.98,-.12,.98),(1.32,.12,1.22),V*.9); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,38); on=(cono(P,A(1.06,0,1.17),A(1.235,0,1.075),.095,.050,1.)<=1); col=lin('#918781')*(.74+.50*nf[...,None]); col[(z>1.115+(1.24-x)*.3)&(abs(y)<.05)]=lin('#b8606a'); k=pelle(on); f.add(P[k],col[k],31,V*.95)
    # proboscide
    V=.0205; P=griglia((1.12,-.19,.10),(1.60,.19,1.50),V); x,y,z=P[...,0],P[...,1],P[...,2]; F=np.full(x.shape,9.); nf=n_(P,40); nm=n_(P,12,4)
    for i in range(NT): F=np.minimum(F,cono(P,T_[i],T_[i+1],RT[i],RT[i+1],1.0))
    on=(F<=1)&(z>.155)&(z<1.44); h=np.clip((z-.3)/1.0,0,1)[...,None]; col=lin('#a0877a')*(1-h)+lin('#7d7471')*h; an=abs(np.sin(z*62+1.1*nm+(x-1.4)*6)); col[an<.30]*=.60; dav=x>1.43-.10*np.clip((1.1-z),-1,1)*0; col=col*(.76+.46*nf[...,None]); pu=(z<.20); col[pu]=(lin('#8d6a62')*(.8+.4*nf[...,None]))[pu]; col[(z<.18)&(np.minimum(np.hypot(x-1.43,y-.018),np.hypot(x-1.43,y+.018))<.014)]=lin('#2a1a18'); k=pelle(on); f.add(P[k],col[k],50,V*1.08)
    f.add(np.array([(1.43+a*V,b*V,.150-c*V) for a,b in((2,0),(2,1),(2,-1),(-2,0)) for c in(0,1)]),np.tile(lin('#8d6a62'),(8,1)),50,V)
    # zanne
    V=.0185; Q=[];C=[]
    for sg in(1,-1): curva(Q,C,A(1.245,sg*.150,1.245),A(1.42,sg*.225,.78),A(1.84,sg*.240,1.06),.052,62,V,lin('#d8c49a'),lin('#fff6df'),.55,.006)
    n0=sum(len(q[0]) for q in f.L); f.add(np.array(Q),np.array(C),30,V*1.05); Q_=np.array(Q); f.zan=(n0,len(Q),np.clip((Q_[:,0]-1.20)/.66,0,1))
    # orecchie: grandi ventagli
    V=.0235
    for sg,pm in((1,51),(-1,52)):
        Q=[];C=[]; r=np.random.default_rng(4)
        for i in range(-1,29):
            for j in range(-26,18):
                u=i*V; w=j*V; # u: indietro dal cardine ; w: in alto
                L_=.60*(1-(max(0,w)/.36)**2.6*.55) if w>0 else .60*(1-(-w/.60)**1.7*.80); bordo=.030*math.sin(w*17)+.018*math.sin(w*41)
                if u<.42*max(0,-w-.20) or w>.345-.10*(u/.6)**2-.9*max(0,.10-u) or w<-.585+.10*max(0,.2-u) or u>L_+bordo: continue
                fuori=-.006+.44*u*(1-.62*min(1,u/.5))+.028*math.sin(w*9+u*5)*u/.5; x0=.945-u*.97; ed=(L_+bordo-u)<V*1.6 or w<-.53
                for s_ in((0,1) if not ed else (0,)):
                    Q.append((x0,sg*(.235+fuori+s_*V),1.56+w)); n1=.5+.5*math.sin(u*31+w*17)*math.sin(w*23-u*9); ve=abs(math.sin((w+.1)*13+u*4+1.2*math.sin(u*9)))<.13 and u>.08
                    c=lin('#8f827c') if s_==0 else lin('#7d7471'); c=c*(1-.35*u/.6)+lin('#b08078')*.35*u/.6; C.append(c*(.80+.30*n1*r.uniform(.6,1.2))*(.74 if ve else 1)*(.84 if ed else 1))
        f.add(np.array(Q),np.array(C),pm,V*1.06)
    f.chiudi(OS,((.86,1.18),(.82,1.16)),.08); return f
def rinoceronte():
    f=Pachi(); f.sole=(.27,-.53); V=.0275
    OS={'bacino':(None,A(-.56,0,.62),A(-.26,0,.62)),'addome':('bacino',A(-.26,0,.62),A(.02,0,.60)),'torace':('addome',A(.02,0,.60),A(.34,0,.62)),'collo':('torace',A(.34,0,.66),A(.64,0,.62)),'testa':('collo',A(.64,0,.62),A(1.12,0,.40)),'mandibola':('testa',A(.80,0,.42),A(1.10,0,.28)),
     'coda1':('bacino',A(-.86,0,.70),A(-.92,0,.60)),'coda2':('coda1',A(-.92,0,.60),A(-.945,0,.50)),'coda3':('coda2',A(-.945,0,.50),A(-.955,0,.42)),'coda4':('coda3',A(-.955,0,.42),A(-.96,0,.34))}
    lati(OS,(.26,.20,.54),(.17,.245,.35),(.26,.245,.16),(.28,.245,.035),(-.54,.18,.56),(-.43,.235,.36),(-.57,.23,.17),(-.52,.23,.035))
    f.CH={'naso':('testa',(1.23,0,.36)),'corno':('testa',(1.27,0,1.02)),'cbase':('testa',(1.12,0,.47)),'cmezzo':('testa',(1.25,0,.70)),'corno2':('testa',(.99,0,.80)),'bocca':('mandibola',(1.16,0,.29)),'occhio':('testa',(.90,-.15,.56)),'petto':('torace',(.45,0,.5)),'centro':('addome',(-.12,0,.58)),'schiena':('addome',(-.1,0,.92)),'gobba':('torace',(.33,0,.98)),'pieded':('manod',(.28,-.24,.03)),'piedes':('manos',(.28,.24,.03))}
    P=griglia((-1.02,-.44,0),(.78,.44,1.04),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.54,0,.61),A(-.12,0,.58),.310,.350,.96),0); metti(cono(P,A(-.12,0,.58),A(.26,0,.60),.350,.325,.95),0); metti(cono(P,A(.26,0,.62),A(.68,0,.62),.320,.215,.88),0); metti(ell(P,(.34,0,.82),(.22,.17,.155)),0); metti(ell(P,(-.52,0,.79),(.24,.18,.13)),0)
    for a,b,ra,rb in((A(-.84,0,.71),OS['coda1'][2],.040,.032),(*OS['coda2'][1:],.032,.026),(*OS['coda3'][1:],.026,.024),(*OS['coda4'][1:],.030,.034)): metti(cono(P,a,b,ra,rb),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.26,sg*.19,.55),o('omero')[2],.190,.130,.82),k); metti(cono(P,o('avam')[1],o('avam')[2],.128,.092),k); metti(cono(P,o('mano')[1],A(.27,sg*.245,.06),.092,.102),k); metti(ell(P,(.285,sg*.245,.045),(.118,.110,.055)),k)
        metti(cono(P,A(-.53,sg*.17,.56),o('femore')[2],.225,.145,.78),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.142,.092),k+6); metti(cono(P,o('piede')[1],A(-.53,sg*.23,.06),.092,.102),k+6); metti(ell(P,(-.515,sg*.23,.045),(.118,.110,.055)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,30); ng=n_(P,5,3); nm=n_(P,12,6)
    h=np.clip((z-.35)/.45,0,1)[...,None]; col=lin('#a59a85')*(1-h)+lin('#cdc0a6')*h; g=np.clip((.34-z)/.30,0,1)[...,None]*.6; col=col*(1-g)+lin('#9a7450')*g
    pi=np.zeros(x.shape,bool)
    for x0,k0 in((.47,.16),(.05,-.10),(-.30,.10)): pi|=(parte==0)&(abs(x-x0-k0*(z-.6)-.02*np.sin(z*14))<.019)&(z>.32)
    pi|=(parte==0)&(abs(z-.37-.03*np.sin(x*9))<.014)&(abs(x)<.42); pi|=(parte>1)&(abs(z-.27-.02*np.sin(y*20))<.013); col[pi]*=.50
    ru=(parte<=1)&(abs(np.sin(z*30+x*7+3*nm))<.10); col[ru]*=.80; col=col*(.74+.52*nf[...,None])*(.9+.24*ng[...,None])
    for cx in(.285,-.515): q=(z<.072)&(parte>1)&(np.hypot(x-cx,ay-.24)>.082)&(x>cx+.01); an=np.arctan2(ay-.24,x-cx); col[q&(abs(np.sin(an*2.2+.1))>.35)]=lin('#4a4038')
    col[(parte==1)&(z<.42)]=lin('#241c18'); k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.3)[k],V*1.10,V*1.03))
    # testa lunga e bassa, labbra quadrate
    V=.0175; P=griglia((.50,-.24,.22),(1.30,.24,.86),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,44); ng=n_(P,9,2); nm=n_(P,14,4)
    nk=cono(P,A(.56,0,.64),A(.76,0,.60),.200,.180,.92); sk=cono(P,A(.74,0,.60),A(1.00,0,.46),.178,.130,.88); mu=cono(P,A(1.00,0,.455),A(1.14,0,.375),.130,.112,1.0); lb=((abs(x-1.155)/.095)**3+(ay/.128)**3+(abs(z-.345)/.085)**3)**(1/3); gu=ell(Pa,(.86,.110,.45),(.15,.065,.12)); so=ell(Pa,(.895,.135,.610),(.065,.038,.030)); bz=ell(P,(1.115,0,.465),(.085,.080,.050)); F=np.minimum.reduce([nk,sk,mu,lb,gu,so,bz]); on=(F<=1)&(z>.315-.10*np.clip(x-1.02,0,1)+.10*np.clip(.95-x,0,1))
    h=np.clip((z-.38)/.28,0,1)[...,None]; col=lin('#aa9f8a')*(1-h)+lin('#cdc0a6')*h; ru=(abs(np.sin(x*44+z*20+3*nm))<.12); col[ru]*=.76; col=col*(.76+.48*nf[...,None]); m=lb<1.03; col[m]=(lin('#94866f')*(.78+.45*nf[...,None]))[m]
    e=np.hypot(x-.905,(z-.555)*1.1); la=ay>.095; col[la&(e<.040)]=lin('#4a4038'); col[la&(e<.027)]=lin('#0f0906'); col[la&(e<.0205)]=lin('#8a4f1e'); col[la&(e<.0115)]=lin('#040202'); col[la&(np.hypot(x-.914,z-.566)<.0095)]=lin('#ffffff'); col[(np.hypot((x-1.195)/1.25,z-.385)<.020)&(ay>.075)]=lin('#1c1512'); k=pelle(on); f.add(P[k],col[k],30,V)
    P=griglia((.78,-.16,.18),(1.24,.16,.40),V); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,44); on=(np.minimum(cono(P,A(.84,0,.375),A(1.06,0,.300),.105,.085,1.),((abs(x-1.125)/.080)**3+(abs(y)/.100)**3+(abs(z-.265)/.045)**3)**(1/3))<=1)&(z<.308-.10*np.clip(x-1.02,0,1)+.10*np.clip(.95-x,0,1)); col=lin('#a0947f')*(.78+.45*nf[...,None]); t=(z>.27)&(abs(y)<.06)&(x<1.17); col[t]=lin('#a85a62'); k=pelle(on); f.add(P[k],col[k],31,V)
    # orecchie a tubo
    V=.0155; Q=[];C=[]
    for sg in(1,-1):
        for i in range(15):
            u=i/14; c=A(.70-.05*u,sg*(.115+.075*u),.735+.215*u); r_=.050*math.sin(math.pi*min(1,.30+.70*u))**.7+.004; k=int(r_/V+.5)
            for a in range(-k,k+1):
                for b in range(-k,k+1):
                    e=math.hypot(a,b)
                    if e<=k+.2: de=a>=0 and e<k-.4 and u>.2; 
                    else: continue
                    if e>k-1.1 or de and i%1==0 and a<=1: Q.append(c+A(a*V,b*V,0)); C.append(lin('#6b4a44') if de else lin('#bfb39b')*(.8+.25*((i*5+a*3+b)%3)/2))
    f.add(np.array(Q),np.array(C),30,V*1.05)
    V=.0112; Q=[];C=[]; curva(Q,C,A(1.110,0,.455),A(1.275,0,.62),A(1.265,0,1.03),.078,66,V,lin('#5c4f44'),lin('#9c8d78'),.62,.007,.10); curva(Q,C,A(.965,0,.545),A(1.015,0,.64),A(.990,0,.805),.060,30,V,lin('#5c4f44'),lin('#8f806c'),.70,.007,.10); f.add(np.array(Q),np.array(C),30,V*1.05)
    f.chiudi(OS,((.44,.64),(.44,.66)),.06); return f
EP=dict(T=1.45,S=.74,d=.68,fasi=dict(**{'as':0},ad=.5,ps=.74,pd=.24),alz=.10); EC=dict(T=.74,S=.98,d=.52,fasi=dict(**{'as':0},ad=.5,ps=.72,pd=.22),alz=.15)
NP=dict(T=1.0,S=.42,d=.66,fasi=dict(**{'as':0},ad=.5,ps=.72,pd=.22),alz=.08); NC=dict(T=.42,S=.62,d=.42,fasi=dict(**{'as':0},ad=.14,ps=.52,pd=.66),alz=.13)
vel=lambda q:q['S']/(q['d']*q['T']); VEP,VEC,VNP,VNC=map(vel,(EP,EC,NP,NC))
def tromba(t,su=0.,**k):
    """proboscide che dondola; su=1 alzata a esse"""
    r=[.05+.03*math.sin(t*1.3),.04*math.sin(t*1.5),.04+.05*math.sin(t*1.7+.5),.05+.06*math.sin(t*1.7+1),.10+.08*math.sin(t*1.9+1.5),.16+.10*math.sin(t*2.0+2),.22+.12*math.sin(t*2.1+2.4)]; a=[.95,.55,.40,.30,.20,-.20,-.45]; a=[q+.03*math.sin(t*9+i) for i,q in enumerate(a)]
    return dict(tro=[x*(1-su)+y*su for x,y in zip(r,a)],troz=[.05*math.sin(t*1.1+i*.5)*(1-su) for i in range(NT)])
def fermo_e(t): return dict(t=t,dz=-.012+.007*math.sin(t*1.7),sch2=.006*math.sin(t*1.7),collo=.02*math.sin(t*1.0),testa=.02*math.sin(t*1.3+1),testaz=.04*math.sin(t*.8),codam=.16,codaw=1.9,ore=.22+.16*math.sin(t*2.3),**tromba(t))
def fermo_n(t): return dict(t=t,dz=-.008+.006*math.sin(t*2.1),sch2=.008*math.sin(t*2.1),collo=.03*math.sin(t*1.2),testa=.02*math.sin(t*1.6+1),testaz=.05*math.sin(t*.9),codam=.18,codaw=2.6)
def passo_e(t,q=None,forza=1.): q=q or EP; return {**quattro(t,**q,forza=forza),'ore':.25+.16*math.sin(t*2*math.pi/q['T']),**tromba(t*1.4)}
def corsa_n(t,forza=1.):
    o=quattro(t,**NC,forza=forza); w=2*math.pi*t/NC['T']; o.update(dz=(.012+.034*math.sin(w))*forza,pitch=.075*math.sin(w+.9)*forza,sch1=.05*math.sin(w+2)*forza,sch2=.05*math.sin(w+2.4)*forza,collo=-.05*math.sin(w+1.4)*forza-.04,testa=-.03*math.sin(w+1.8)*forza-.02,roll=0,piega=0,coda=-.5); return o
if __name__=='__main__':
    for q in(elefante(),rinoceronte()): print(len(q.P),q.P.min(0).round(2),q.P.max(0).round(2),np.abs(q.W.sum(1)-1).max()); q.vertici(fermo_e(.3))
