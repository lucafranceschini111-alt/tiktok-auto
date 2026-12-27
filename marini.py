"""Tricheco e foca a cubetti. Muso verso +x, terra a z=0, metri."""
from bestie import *
import bestie
VC=.031
def tricheco():
    f=Forma(); OS={'bacino':(None,A(-1.42,0,.24),A(-.92,0,.38)),'addome':('bacino',A(-.92,0,.38),A(-.25,0,.56)),'torace':('addome',A(-.25,0,.56),A(.42,0,.82)),'collo':('torace',A(.42,0,.86),A(.80,0,1.16)),'testa':('collo',A(.80,0,1.18),A(1.20,0,1.18)),'mandibola':('testa',A(.92,0,1.075),A(1.16,0,1.04))}
    lati(OS,(.30,.40,.52),(.24,.50,.30),(.34,.55,.075),(.62,.68,.030),(-1.20,.20,.26),(-1.38,.25,.17),(-1.50,.28,.060),(-1.86,.40,.030)); f.sole=(.46,-1.62)
    f.CH={'naso':('testa',(1.29,0,1.20)),'fronte':('testa',(.96,0,1.40)),'zanna':('testa',(1.14,.10,.42)),'zannad':('testa',(1.14,-.10,.42)),'radice':('testa',(1.17,-.10,1.04)),'bocca':('mandibola',(1.18,0,1.02)),'spalla':('torace',(.20,0,1.30)),'petto':('torace',(.62,0,.70)),'fianco':('addome',(-.30,-.62,.60)),'schiena':('addome',(-.40,0,1.12)),'centro':('addome',(-.30,0,.60)),'groppa':('bacino',(-1.2,0,.56)),'manos':('manos',(.62,.70,.04)),'manod':('manod',(.62,-.70,.04))}
    P=griglia((-2.0,-.86,0),(.98,.86,1.52),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-1.40,0,.22),A(-.90,0,.42),.19,.40,1.16),0); metti(cono(P,A(-.90,0,.42),A(-.25,0,.58),.40,.545,1.16),0); metti(cono(P,A(-.25,0,.58),A(.30,0,.76),.545,.520,1.12),0); metti(cono(P,A(.30,0,.78),A(.86,0,1.17),.515,.275,1.03),0)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]; pinna=lambda a,b,ra,rb,c,sp:np.where(abs(z-c)<sp,cono(P*[1,1,0],a*[1,1,0],b*[1,1,0],ra,rb),9.)
        metti(cono(P,A(.28,sg*.34,.52),o('omero')[2],.21,.150),k); metti(cono(P,o('avam')[1],A(.36,sg*.56,.10),.145,.100),k); metti(pinna(A(.36,sg*.56,0),A(.62,sg*.70,0),.125,.150,.045,.046),k)
        for j in range(5): a=sg*(.18+j*.24); metti(pinna(A(.50,sg*.62,0),A(.50+.36*math.cos(a),sg*.62+.36*math.sin(a),0),.060,.030,.035,.034),k)
        metti(cono(P,A(-1.18,sg*.16,.25),o('femore')[2],.20,.14),k+6); metti(cono(P,o('tibia')[1],A(-1.52,sg*.28,.08),.13,.085),k+6)
        for j in range(5): a=math.pi-sg*(-.10+j*.21); metti(pinna(A(-1.50,sg*.28,0),A(-1.50+.42*math.cos(a),sg*.28+.42*math.sin(a),0),.075,.030,.035,.034),k+6)
    on=(F<=1)&(z>0); nf=n_(P,26); ng=n_(P,5,3); nm=n_(P,11,6)
    col=(lin('#8f5a42')*(1-ng[...,None])+lin('#c08a68')*ng[...,None])*(.74+.50*nf[...,None])
    # pieghe profonde sul collo e sulle spalle, piu larghe dietro
    s_=x*.90+z*.55; pi_=np.sin(s_*34+3.2*nm)>.80; pi2=np.sin((x*1.0-z*.35)*19+4.0*nm+ay*3)>.93; m=(parte==0)&((pi_&(x>.05))|(pi2&(x<=.05))); col[m]*=.52
    pa=(parte==0)&(z<.30-.02*x); col[pa]=(lin('#b98168')*(.78+.40*nf[...,None]))[pa]; g=parte>1; col[g]=(lin('#6f4636')*(.78+.45*nf[...,None]))[g]; q=g&(z<.09)&((np.sin(np.arctan2(ay-.60,x-.44)*13)>.55)&(x>.45)|(np.sin(np.arctan2(ay-.28,x+1.45)*15)>.55)&(x<-1.5)); col[q]*=.60
    k=pelle(on); k2=on&~k; k3=pelle(k2)&(z>.10); kk=k|k3; f.add(P[kk],col[kk],parte[kk],np.where((z>.25)[kk],VC*1.12,VC*1.03)); f.nc=int(kk.sum())
    # bitorzoli del maschio su collo e petto
    r=np.random.default_rng(5); C=np.argwhere(k&(parte==0)&(x>.02)&(z>.45)); C=C[r.random(len(C))<.10]; p=P[tuple(C.T)]; c0=np.c_[p[:,0]-.10,0*p[:,0],.70+.62*np.clip(p[:,0]-.1,0,1)]; d=p-c0; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.020,np.tile(lin('#d3a584'),(len(p),1))*r.uniform(.8,1.1,len(p))[:,None],0,VC*.95)
    # testa: cranio tondo, grande muso a cuscinetti, baffi, zanne
    V=.0185; P=griglia((.58,-.34,.90),(1.36,.34,1.52),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,42); ng=n_(P,12,2)
    sk=ell(P,(.90,0,1.235),(.27,.225,.185)); cu=ell(Pa,(1.150,.098,1.130),(.125,.128,.128)); po=ell(P,(1.09,0,1.225),(.16,.125,.095)); na=ell(P,(1.225,0,1.215),(.052,.070,.045)); gu=ell(Pa,(.95,.13,1.10),(.18,.12,.14)); so=ell(Pa,(1.035,.128,1.325),(.060,.050,.030)); F=np.minimum.reduce([sk,cu,po,na,gu,so]); on=(F<=1)&(z>1.015)
    col=(lin('#8a563f')*(1-ng[...,None])+lin('#b98463')*ng[...,None])*(.76+.46*nf[...,None]); m=(cu<1.04)&(x>1.06); col[m]=(lin('#d2a582')*(.84+.30*nf[...,None]))[m]; pun=m&(np.sin(z*140)*np.sin(ay*150+np.floor(z*22)*1.5)>.35); col[pun]*=.60
    ri=(np.sin((x*.8-z)*70+3*ng)>.86)&(x<1.03)&(sk<1.05); col[ri]*=.56; col[(na<1.10)&(x>1.215)]=lin('#4a2f28'); col[(np.hypot(ay-.028,z-1.222)<.0165)&(x>1.23)]=lin('#0c0706'); col[(ay<.011)&(x>1.18)&(z<1.17)]=lin('#6a4232')
    e=np.hypot((x-1.045)*1.0,(z-1.283)*1.1); la=(ay>.120)&(x>.98)&(x<1.11); col[la&(e<.043)]=lin('#5a2a22'); col[la&(e<.031)]=lin('#120a08'); col[la&(np.hypot(x-1.056,z-1.294)<.0125)]=lin('#fffdf5'); col[la&(abs(z-1.283-.040)<.012)&(abs(x-1.045)<.052)]=lin('#4a2c20'); k=pelle(on); f.add(P[k],col[k],30,V)
    P=griglia((.80,-.20,.93),(1.26,.20,1.09),V); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,42); q=ell(P,(1.02,0,1.055),(.185,.135,.095)); on=(q<=1)&(z<1.062); col=lin('#a06c50')*(.80+.42*nf[...,None]); t=z>1.062-V*1.05; q2=ell(P,(1.03,0,1.05),(.145,.092,.4)); col[t&(q2<1)]=lin('#b0404a'); col[t&(ell(P,(1.04,0,1.05),(.11,.055,.4))<1)]=lin('#e98a90'); k=pelle(on); f.add(P[k],col[k],31,V)
    # zanne: lunghe, un po' curve all'indietro e aperte
    Vz=.0145; Q=[];C=[]
    for sg in(1,-1):
        for h in range(47):
            u=h/46; cx=1.165-.085*u*u; cy=sg*(.098+.050*u); cz=1.055-.66*u; R_=.036*(1-u)**.42*(1 if u<.97 else .6)+.006
            for a in np.arange(-3,4):
                for b in np.arange(-3,4):
                    d=math.hypot(a,b)*Vz
                    if d<=R_ and (d>R_-Vz*1.25 or h>43): Q.append((cx+a*Vz,cy+b*Vz,cz)); C.append(lin('#fff4d6')*(1-.22*(1-u)**3)*(.90+.10*((a+b+h)%3)/2)*(1. if h%9 else .93))
    f.add(np.array(Q),np.array(C),30,Vz*1.03)
    # baffi: spazzola di setole che scende
    Q=[]; r=np.random.default_rng(3)
    for sg in(1,-1):
        for i in range(7):
            for j in range(6):
                a0=(i-3)*.040; b0=1.085+j*.024; dy=.098+a0*.92; dx=1.150+.122*math.sqrt(max(.05,1-(a0/.135)**2-((b0-1.13)/.135)**2)); L_=int(r.integers(4,8))
                for h in range(L_): Q.append((dx+h*.0085,sg*(dy+(a0*.30+.02)*h*.09),b0-h*.0060-h*h*.0009))
    f.add(np.array(Q),np.tile(lin('#fff0cf'),(len(Q),1))*r.uniform(.82,1.05,len(Q))[:,None],30,.0092)
    f.chiudi(OS,A(.80,0,1.18),1.08,((.40,.62),(.18,.34))); return f
PT=dict(T=.92,S=.36,d=.60); VELT=PT['S']/(PT['d']*PT['T'])
def striscia(t,forza=1.):
    """il tricheco avanza a balzi pesanti: pinne davanti insieme, poi il corpo che ondeggia"""
    o={}; f0=t/PT['T']
    for k,f in dict(**{'as':0},ad=.05,ps=.50,pd=.54).items():
        p=(f0+f)%1; d=PT['d']
        if p<d: q=p/d; x=PT['S']*(.5-q); z=0; a=0
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=PT['S']*(-.5+e); z=.10*math.sin(math.pi*q); a=-.35*math.sin(math.pi*q)
        o[k]=dict(x=x*forza,z=z*forza*(1 if k[0]=='a' else .5),a=a*forza)
    w=2*math.pi*f0; o.update(t=t,dz=.030+.035*math.sin(w-1.2)*forza,pitch=.050*math.sin(w+.6)*forza,sch1=-.05*math.sin(w+.2)*forza,sch2=.07*math.sin(w-.5)*forza,collo=.10*math.sin(w-1.1)*forza,testa=-.07*math.sin(w-1.5)*forza,piega=.05*math.sin(w/2),testaz=.06*math.sin(w/2+1)); return o
fermo_t=lambda t:dict(t=t,dz=.012*math.sin(t*1.7),sch1=.010*math.sin(t*1.7),collo=.025*math.sin(t*1.1),testa=.02*math.sin(t*1.5+1),testaz=.05*math.sin(t*.8))
def foca():
    """foca piccola, ferma nella tana: ritorna punti, colori, e quali cubetti sono la testa"""
    V=.026; P=griglia((-.62,-.22,0),(.52,.22,.42),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,30); ng=n_(P,13,2); c=cono(P,A(-.42,0,.10),A(.0,0,.155),.075,.155,1.2); c=np.minimum(c,cono(P,A(0,0,.155),A(.24,0,.20),.155,.115,1.1)); te=np.minimum(ell(P,(.34,0,.25),(.115,.105,.098)),ell(P,(.435,0,.222),(.062,.060,.050))); fi=np.where(z<.06,np.minimum(cono(Pa*[1,1,0],A(.08,.12,0),A(-.06,.21,0),.045,.03),cono(Pa*[1,1,0],A(-.42,.03,0),A(-.60,.11,0),.045,.035)),9.); F=np.minimum.reduce([c,te,fi]); on=F<=1
    col=lin('#8f979f')*(.80+.35*nf[...,None]); an=(abs(ng-.52)<.05)&(z>.12); col[an]=lin('#d8dcdc'); m=z<.10; col[m]=(lin('#c9cbc8')*(.85+.25*nf[...,None]))[m]; e=np.hypot(ay-.052,z-.275); col[(e<.030)&(x>.41)]=lin('#08080a'); col[(np.hypot(ay-.045,z-.287)<.014)&(x>.41)]=lin('#ffffff'); col[(np.hypot(ay,z-.243)<.022)&(x>.475)]=lin('#1a1a1e'); k=pelle(on); return P[k],np.clip(col[k],0,1),(te<c)[k],V
if __name__=='__main__':
    q=tricheco(); print(len(q.P),q.P.min(0),q.P.max(0)); p=polare(); print(len(p.P),p.P.min(0),p.P.max(0)); print(len(foca()[0]))
