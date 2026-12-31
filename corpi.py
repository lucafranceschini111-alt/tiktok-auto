"""Mammut lanoso a cubetti. Muso verso +x, terra a z=0. Stesse ossa dell'elefante (1 unita' = circa 1,6 metri veri)."""
from bestioni import *
import bestioni
def spirale(Q,C,U,K,r0,n,V,ca,cb,esp=.5,rmin=.006):
    """zanna lungo una curva dolce che passa per i punti K"""
    K=np.array(K,float); P=np.vstack([2*K[0]-K[1],K,2*K[-1]-K[-2]]); S=[]
    for i in range(1,len(P)-2):
        for t in np.linspace(0,1,30,endpoint=False): a,b,c,d=P[i-1:i+3]; S.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    S=np.array(S+[K[-1]]); s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; q=np.linspace(0,s[-1],n); S=np.stack([np.interp(q,s,S[:,i]) for i in range(3)],1)
    for i in range(n):
        u=i/(n-1); d=S[min(n-1,i+1)]-S[max(0,i-1)]; d/=np.linalg.norm(d); a_=np.cross(d,A(0,0,1)); a_/=np.linalg.norm(a_)+1e-9; b_=np.cross(d,a_); r_=r0*(1-u)**esp+rmin; k=int(r_/V+.5)
        for g in range(-k,k+1):
            for w in range(-k,k+1):
                e=math.hypot(g,w)
                if e<=k+.25 and(e>k-1.1 or i>n-4): Q.append(S[i]+a_*g*V+b_*w*V); U.append(u); C.append((ca*(1-min(1,u*1.5+.05))+cb*min(1,u*1.5+.05))*(.92+.05*((i*7+g*3+w*5)%3))*(.90 if i%9==0 else 1))
def mammut():
    f=Pachi(); f.sole=(.46,-.70); V=.034; S_=lin('#4a2a17'); M_=lin('#7d4a26'); L_=lin('#b57a42')
    OS={'bacino':(None,A(-.70,0,1.12),A(-.30,0,1.14)),'addome':('bacino',A(-.30,0,1.14),A(.10,0,1.16)),'torace':('addome',A(.10,0,1.16),A(.55,0,1.24)),'collo':('torace',A(.55,0,1.36),A(.88,0,1.52)),'testa':('collo',A(.88,0,1.54),A(1.30,0,1.49)),'mandibola':('testa',A(1.04,0,1.24),A(1.24,0,1.08)),
     'coda1':('bacino',A(-1.00,0,1.22),A(-1.08,0,1.06)),'coda2':('coda1',A(-1.08,0,1.06),A(-1.11,0,.92)),'coda3':('coda2',A(-1.11,0,.92),A(-1.12,0,.80)),'coda4':('coda3',A(-1.12,0,.80),A(-1.12,0,.66))}
    lati(OS,(.44,.25,1.10),(.38,.285,.72),(.45,.285,.30),(.47,.285,.05),(-.70,.23,1.06),(-.60,.275,.66),(-.71,.27,.28),(-.69,.27,.05))
    T_=[A(1.29,0,1.44),A(1.385,0,1.20),A(1.435,0,.99),A(1.455,0,.79),A(1.455,0,.61),A(1.445,0,.45),A(1.435,0,.31),A(1.430,0,.18)]; RT=[.160,.130,.108,.092,.079,.068,.060,.054]
    for i in range(NT): OS[f'tro{i+1}']=('testa' if i==0 else f'tro{i}',T_[i],T_[i+1])
    for l,sg in(('s',1),('d',-1)): OS['orec'+l]=('testa',A(.93,sg*.235,1.56),A(.62,sg*.34,1.44))
    ZK=lambda sg:[(1.235,sg*.150,1.26),(1.40,sg*.300,.88),(1.74,sg*.440,.60),(2.12,sg*.450,.70),(2.33,sg*.300,1.02),(2.28,sg*.110,1.32)]
    f.CH={'fronte':('testa',(1.20,0,1.84)),'cima':('testa',(1.0,0,2.08)),'occhio':('testa',(1.17,-.24,1.56)),'punta':('tro7',(1.43,0,.17)),'presa':('tro6',(1.36,0,.34)),'tromba4':('tro4',(1.455,0,.62)),'zannad':('testa',(2.33,-.30,1.02)),'zannas':('testa',(2.33,.30,1.02)),'zpunta':('testa',(2.28,-.11,1.32)),'zgiu':('testa',(1.92,-.45,.60)),'zbased':('testa',(1.28,-.18,1.16)),'zmezzod':('testa',(1.74,-.44,.60)),'bocca':('mandibola',(1.24,0,1.12)),'petto':('torace',(.75,0,1.1)),'centro':('addome',(-.1,0,1.1)),'schiena':('addome',(-.10,0,1.62)),'spalla':('torace',(.40,0,1.90)),'collo':('collo',(.70,0,1.76)),'groppa':('bacino',(-.60,0,1.50)),'pieded':('manod',(.46,-.28,.03)),'piedes':('manos',(.46,.28,.03)),'piededp':('pieded',(-.69,-.27,.03)),'coda':('coda3',(-1.12,0,.85))}
    P=griglia((-1.26,-.60,0),(1.04,.60,2.00),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.66,0,1.10),A(-.10,0,1.12),.415,.490,.96),0); metti(cono(P,A(-.10,0,1.12),A(.42,0,1.26),.490,.470,.94),0); metti(cono(P,A(.42,0,1.32),A(.90,0,1.54),.460,.300,.86),0); metti(ell(P,(.36,0,1.62),(.36,.27,.28)),0); metti(ell(P,(-.55,0,1.30),(.32,.27,.21)),0)
    for a,b,ra,rb in((A(-.98,0,1.24),OS['coda1'][2],.070,.055),(*OS['coda2'][1:],.055,.050),(*OS['coda3'][1:],.055,.060),(*OS['coda4'][1:],.060,.045)): metti(cono(P,a,b,ra,rb),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.44,sg*.24,1.10),o('omero')[2],.260,.205,.84),k); metti(cono(P,o('avam')[1],o('avam')[2],.205,.170),k); metti(cono(P,o('mano')[1],A(.46,sg*.285,.08),.170,.160),k); metti(ell(P,(.475,sg*.285,.060),(.172,.165,.075)),k)
        metti(cono(P,A(-.68,sg*.22,1.04),o('femore')[2],.300,.215,.80),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.212,.165),k+6); metti(cono(P,o('piede')[1],A(-.69,sg*.27,.08),.165,.152),k+6); metti(ell(P,(-.68,sg*.27,.060),(.165,.157,.072)),k+6)
    on=(F<=1)&(z>0); pelo=rumore(x*34+20,y*34+20,z*5+20); ng=n_(P,4,3); nf=n_(P,26)
    def manto(z_,pe,g): # scuro sopra, rossiccio ai fianchi, ciocche chiare
        h=np.clip((z_-1.15)/.55,0,1)[...,None]; c=M_*(1-h*.65)+S_*h*.65; k=np.clip((pe-.52)*3.2,0,1)[...,None]; c=c*(1-k*.60)+L_*k*.60; k=np.clip((.42-pe)*3.5,0,1)[...,None]; c=c*(1-k*.70)+lin('#26140b')*k*.70; return c*(.78+.42*g[...,None])
    col=manto(z,pelo,ng); g=(z<.17)&(parte>1); col[g]=(lin('#5a3a26')*(.7+.5*nf[...,None]))[g]
    for cx in(.475,-.68): q=(z<.085)&(parte>1)&(np.hypot(x-cx,ay-.28)>.132)&(x>cx+.02); an=np.arctan2(ay-.28,x-cx); col[q&(abs(np.sin(an*3.4))<.72)]=lin('#cbb897')
    k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.4)[k],V*1.12,V*1.04))
    # ciuffi che sporgono dal pelo
    r=np.random.default_rng(6); q=np.argwhere(k&(z>.30)&~((z<.34)&(parte==0))); q=q[r.random(len(q))<.30]; t=tuple(q.T); p=P[t]; pr=parte[t]; ce=np.where((pr<=1)[:,None],np.c_[p[:,0],0*p[:,0],np.full(len(p),1.15)],np.c_[np.where(p[:,0]>0,.45,-.68),np.sign(p[:,1])*.28,p[:,2]]); d=p-ce; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    for h in(1,2): m=r.random(len(p))<(1. if h==1 else .55); f.add((p+d*V*.62*h+A(0,0,-V*.42*h*h))[m],np.clip(col[t]*(1.12 if h==1 else 1.30),0,1)[m],pr[m],V*.86)
    # gonna di pelo lungo: ciocche che scendono dalla pancia e dalla gola
    Q=[];C=[]
    for x0 in np.arange(-.98,.90,.030):
        for sg in(1,-1):
            for st in(0,1):
                w=.470*max(0,1-abs((x0+.06)/1.12)**5)**.5-.045*st; n1=math.sin(x0*23+sg)+.6*math.sin(x0*51+st*2); L0=(.44 if abs(x0)<.75 else .34)+.055*n1+.05*r.random()-.07*st; z0=1.02+.10*max(0,x0-.4); n=int(L0/(V*.92)); c0=[S_,M_,M_,L_][r.integers(0,4)]
                for i in range(n): u=i/n; Q.append((x0+.012*math.sin(u*5+x0*30),sg*(w+.022*math.sin(math.pi*u)-.05*u),z0-i*V*.92)); C.append((c0*(1-u*.35)+L_*u*.35)*(.80+.35*r.random()))
    for x0 in np.arange(.60,1.02,.030):
        for y0 in np.arange(-.20,.21,.034):
            if r.random()<.35: continue
            n=int((.30+.08*math.sin(x0*40+y0*30)+.10*r.random())/(V*.92)); z0=1.12+.42*(x0-.6)
            for i in range(n): u=i/n; Q.append((x0,y0*(1-.3*u),z0-i*V*.92)); C.append((M_*(1-u*.4)+L_*u*.4)*(.72+.40*r.random()))
    f.add(np.array(Q),np.clip(np.array(C),0,1),0,V*.98)
    # testa alta a cupola
    V=.022; P=griglia((.62,-.38,1.00),(1.54,.38,2.18),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,38); ng=n_(P,8,2); pelo=rumore(x*44+20,y*44+20,z*8+20)
    sk=ell(P,(1.00,0,1.62),(.300,.255,.330)); du=ell(P,(.985,0,1.86),(.200,.190,.235)); fr=cono(P,A(1.06,0,1.76),A(1.29,0,1.42),.200,.172,1.0); ba=cono(P,A(1.24,0,1.48),A(1.36,0,1.22),.180,.142,1.0); gu=ell(Pa,(1.08,.155,1.36),(.18,.115,.20)); zi=ell(Pa,(1.10,.170,1.60),(.13,.085,.10)); ma=ell(Pa,(1.235,.140,1.250),(.100,.085,.095)); so=ell(Pa,(1.165,.195,1.645),(.080,.055,.034)); F=np.minimum.reduce([sk,du,fr,ba,gu,zi,ma,so]); on=(F<=1)&(z>1.10)
    col=manto(z-.30,pelo,ng); q=(z>1.86)&(pelo>.5); col[q]=col[q]*1.25; e=np.hypot(x-1.178,(z-1.575)*1.15); la=ay>.17; q=la&(e<.085); col[q]=(lin('#5a3a28')*(.7+.5*nf[...,None]))[q]; col[la&(e<.050)]=lin('#20140e'); col[la&(e<.036)]=lin('#120b08'); col[la&(e<.028)]=lin('#d08a2e'); col[la&(e<.0145)]=lin('#050302'); col[la&(np.hypot(x-1.190,z-1.590)<.013)]=lin('#ffffff')
    k=pelle(on); f.add(P[k],col[k],30,V); q=np.argwhere(k&(la==0)|k&(e>.11)&(z>1.25)); q=q[r.random(len(q))<.26]; t=tuple(q.T); p=P[t]; d=p-A(1.02,0,1.62); d/=np.linalg.norm(d,axis=1)[:,None]+1e-6
    for h in(1,2,3): m=(r.random(len(p))<(1,.7,.5)[h-1])&((h<2)|(p[:,2]>1.72)|(p[:,2]<1.45)); f.add((p+d*V*.7*h+A(0,0,-V*.35*h*h))[m],np.clip(col[t]*(1.10+.12*h),0,1)[m],30,V*.9)
    # ciuffo in cima
    Q=[];C=[]
    for i in range(150):
        a=r.uniform(0,6.28); q=.13*math.sqrt(r.random()); c0=A(.97+q*math.cos(a),q*math.sin(a),2.06); n=r.integers(4,9)
        for h in range(n): Q.append(c0+A(-.018*h+.004*h*math.cos(a),.007*h*math.sin(a),V*.9*h-.0012*h*h*3)); C.append((M_ if i%3 else L_)*(.7+.05*h))
    f.add(np.array(Q),np.clip(np.array(C),0,1),30,V)
    # labbro sotto, col pelo
    P=griglia((.98,-.12,.94),(1.32,.12,1.24),V*.9); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,38); on=(cono(P,A(1.06,0,1.19),A(1.235,0,1.095),.095,.050,1.)<=1); col=lin('#6a4126')*(.70+.55*nf[...,None]); col[(z>1.135+(1.24-x)*.3)&(abs(y)<.05)]=lin('#b8606a'); k=pelle(on); f.add(P[k],col[k],31,V*.95)
    # proboscide pelosa
    V=.0205; P=griglia((1.12,-.19,.10),(1.60,.19,1.52),V); x,y,z=P[...,0],P[...,1],P[...,2]; F=np.full(x.shape,9.); nf=n_(P,40); nm=n_(P,12,4); pelo=rumore(x*40+20,y*40+20,z*9+20)
    for i in range(NT): F=np.minimum(F,cono(P,T_[i],T_[i+1],RT[i],RT[i+1],1.0))
    on=(F<=1)&(z>.155)&(z<1.46); h=np.clip((z-.3)/1.0,0,1)[...,None]; col=lin('#8a5a3a')*(1-h)+lin('#6b3f22')*h; k=np.clip((pelo-.55)*3,0,1)[...,None]; col=col*(1-k*.5)+L_*k*.5; an=abs(np.sin(z*62+1.1*nm+(x-1.4)*6)); col[an<.26]*=.58; col=col*(.74+.50*nf[...,None]); pu=z<.20; col[pu]=(lin('#8d6a62')*(.8+.4*nf[...,None]))[pu]; col[(z<.18)&(np.minimum(np.hypot(x-1.43,y-.018),np.hypot(x-1.43,y+.018))<.014)]=lin('#2a1a18'); k=pelle(on); f.add(P[k],col[k],50,V*1.08)
    f.add(np.array([(1.43+a*V,b*V,.150-c*V) for a,b in((2,0),(2,1),(2,-1),(-2,0)) for c in(0,1)]),np.tile(lin('#8d6a62'),(8,1)),50,V)
    # zanne enormi a spirale
    V=.0205; Q=[];C=[];U=[]
    for sg in(1,-1): spirale(Q,C,U,ZK(sg),.068,118,V,lin('#cdb588'),lin('#fff3d8'))
    n0=sum(len(q[0]) for q in f.L); f.add(np.array(Q),np.clip(np.array(C),0,1),30,V*1.08); f.zan=(n0,len(Q),np.array(U))
    # orecchie piccole e pelose
    V=.0235
    for sg,pm in((1,51),(-1,52)):
        Q=[];C=[]
        for i in range(0,13):
            for j in range(-15,6):
                u=i*V; w=j*V
                if ((u-.12)/.155)**2+((w+.11)/.215)**2>1+.10*math.sin(i*2.3+j): continue
                for s_ in(0,1): Q.append((.945-u*.97,sg*(.245+.42*u+s_*V),1.60+w)); C.append((S_ if s_==0 else M_)*(.75+.5*r.random()))
        f.add(np.array(Q),np.array(C),pm,V*1.08)
    f.chiudi(OS,((.86,1.18),(.82,1.12)),.08); return f
if __name__=='__main__':
    q=mammut(); print(len(q.P),q.P.min(0).round(2),q.P.max(0).round(2),np.abs(q.W.sum(1)-1).max()); v,K=q.vertici(fermo_e(.3)); print(v.shape)
    import felini; D=felini.felino('smilo'); print(len(D[0]),D[0].min(0).round(2),D[0].max(0).round(2))
