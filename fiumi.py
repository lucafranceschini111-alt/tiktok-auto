"""Ippopotamo e coccodrillo del Nilo a cubetti. Muso verso +x, terra a z=0. 1 unita' = 2 metri veri."""
from bestioni import *
import bestioni, rettili, inspect
from bestie import lati
from rettili import cammina,nuota_c,fermo_c,VELC
class Ippo(Pachi):
    def chiudi(s,OS,pesi,nz=.07):
        super().chiudi(OS,pesi,nz); m=s.parte==32; h=np.clip((.500-s.P[m,2])/.085,0,1); h=h*h*(3-2*h); s.W[m]=0; s.W[m,s.IX['testa']]=1-h; s.W[m,s.IX['mandibola']]=h
        s.zan=np.where((s.parte==31)&(s.sz<.0108)&(abs(s.P[:,1])>.10)&(s.P[:,2]>.44))[0]; s.P0=s.P
    def vertici(s,p,*a,**k):
        g=min(1,max(0,p.get('bocca',0))/.40); P=s.P0.copy(); z=s.zan; c=np.array([1.15,0,.44]); P[z,2]=.44+(P[z,2]-.44)*(.42+.58*g); P[z,0]=1.13+(P[z,0]-1.13)*(.5+.5*g); P[z,1]*=(.88+.12*g); s.P=P; o=super().vertici(p,*a,**k); s.P=s.P0; return o
def ippopotamo():
    f=Ippo(); f.sole=(.27,-.53); V=.0265
    OS={'bacino':(None,A(-.56,0,.50),A(-.26,0,.50)),'addome':('bacino',A(-.26,0,.50),A(.02,0,.48)),'torace':('addome',A(.02,0,.48),A(.34,0,.50)),'collo':('torace',A(.34,0,.52),A(.60,0,.56)),'testa':('collo',A(.60,0,.57),A(1.20,0,.52)),'mandibola':('testa',A(.70,0,.455),A(1.18,0,.38)),
     'coda1':('bacino',A(-.86,0,.58),A(-.91,0,.51)),'coda2':('coda1',A(-.91,0,.51),A(-.935,0,.44)),'coda3':('coda2',A(-.935,0,.44),A(-.945,0,.38)),'coda4':('coda3',A(-.945,0,.38),A(-.95,0,.33))}
    lati(OS,(.26,.19,.42),(.18,.235,.27),(.26,.235,.125),(.28,.235,.03),(-.54,.17,.43),(-.44,.225,.28),(-.57,.22,.13),(-.52,.22,.03))
    f.CH={'naso':('testa',(1.27,0,.60)),'fronte':('testa',(.80,0,.76)),'occhio':('testa',(.845,-.125,.735)),'palato':('testa',(1.04,0,.455)),'lingua':('mandibola',(1.04,0,.44)),'bocca':('mandibola',(1.22,0,.42)),'zbase':('mandibola',(1.150,-.120,.44)),'zpunta':('mandibola',(1.130,-.160,.665)),'petto':('torace',(.45,0,.4)),'centro':('addome',(-.12,0,.48)),'schiena':('addome',(-.1,0,.82)),'fianco':('addome',(-.05,-.34,.5)),'gambad':('avamd',(.215,-.235,.20)),'gambas':('avams',(.215,.235,.20)),'pieded':('manod',(.28,-.24,.03)),'piedes':('manos',(.28,.24,.03))}
    P=griglia((-1.0,-.44,0),(.76,.44,.92),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.54,0,.50),A(-.14,0,.475),.315,.350,1.04),0); metti(cono(P,A(-.14,0,.475),A(.26,0,.50),.350,.325,1.02),0); metti(cono(P,A(.26,0,.51),A(.66,0,.555),.322,.215,.95),0); metti(ell(P,(-.50,0,.60),(.30,.24,.20)),0)
    for a,b,ra,rb in((A(-.82,0,.60),OS['coda1'][2],.050,.040),(*OS['coda2'][1:],.040,.030),(*OS['coda3'][1:],.030,.026),(*OS['coda4'][1:],.026,.022)): metti(cono(P,a,b,ra,rb),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.26,sg*.18,.42),o('omero')[2],.190,.135,.85),k); metti(cono(P,o('avam')[1],o('avam')[2],.130,.098),k); metti(cono(P,o('mano')[1],A(.27,sg*.235,.06),.098,.104),k)
        metti(cono(P,A(-.53,sg*.16,.44),o('femore')[2],.215,.145,.82),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.140,.098),k+6); metti(cono(P,o('piede')[1],A(-.53,sg*.22,.06),.098,.104),k+6)
        for cx,kk in((.285,k),(-.515,k+6)):
            for j in(-1.5,-.5,.5,1.5): metti(ell(P,(cx+.075-abs(j)*.018,sg*.228+j*.052,.036),(.052,.032,.042)),kk)
    on=(F<=1)&(z>0); nf=n_(P,30); ng=n_(P,5,3); nm=n_(P,12,6)
    so=lin('#6d5561'); ro=lin('#d99a90'); h=np.clip((z-.20-.10*(ng-.5))/.26,0,1)[...,None]; h=h*h*(3-2*h); col=ro*(1-h)+so*h; g=(parte>1)&(z<.26); col[g]=(lin('#7c5f66')*np.ones(3)); pie=np.zeros(x.shape,bool)
    for x0,k0 in((.50,.20),(.42,.26),(.02,-.10)): pie|=(parte==0)&(abs(x-x0-k0*(z-.5)-.015*np.sin(z*15))<.017)&(z>.26 if x0>.4 else z<.42)
    pie|=(parte>1)&(abs(z-.215-.02*np.sin(y*20))<.012); col[pie]*=.62; co=np.exp(-((x-.46)/.10)**2)*(parte==0)*np.clip((.62-z)/.2,0,1); col=col*(1-.45*co[...,None])+ro*.45*co[...,None]
    col=col*(.80+.40*nf[...,None])*(.90+.22*ng[...,None]); q=(z<.060)&(parte>1)
    for cx in(.285,-.515): col[q&(x>cx+.095)]=lin('#3b2c2e')
    k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.3)[k],V*1.10,V*1.03))
    # testa: cranio stretto, muso larghissimo, occhi e orecchie in cima
    V=.0175; ZB=.462; P=griglia((.46,-.27,.30),(1.32,.27,.84),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,44); ng=n_(P,9,2)
    nk=cono(P,A(.54,0,.555),A(.72,0,.585),.225,.185,.94); sk=cono(P,A(.72,0,.590),A(1.00,0,.560),.170,.120,1.0); mu=((abs(x-1.120)/.150)**2.7+(ay/.198)**2.7+(abs(z-.545)/.110)**2.7)**(1/2.7); na=ell(Pa,(1.165,.085,.640),(.062,.050,.036)); oc=ell(Pa,(.845,.092,.715),(.060,.050,.050)); gu=ell(Pa,(.74,.125,.50),(.13,.070,.13)); lb=ell(Pa,(1.135,.130,.500),(.120,.080,.070))
    F=np.minimum.reduce([nk,sk,mu,na,oc,gu,lb]); taglio=np.where(x>.80,ZB,ZB-.16*np.clip((.80-x)/.10,0,1)); on=(F<=1)&(z>taglio)
    h=np.clip((z-.48)/.14,0,1)[...,None]; col=lin('#d9988e')*(1-h)+so*h; m=np.exp(-((x-1.21)/.09)**2)*np.clip((.60-z)/.1,0,1); col=col*(1-.5*m[...,None])+lin('#e2a79c')*.5*m[...,None]; col[(oc<1.25)]=(lin('#c98a86')*np.ones(3)); col=col*(.80+.42*nf[...,None])
    p=(np.hypot((x-1.18)*22,(ay-.10)*22)%1<.16)&(z<.58)&(x>1.08); col[p&(ng>.45)]*=.62
    e=np.hypot(x-.852,(z-.722)*1.1); la=(oc<1.12)&(ay>.108); col[la&(e<.040)]=lin('#3a2528'); col[la&(e<.029)]=lin('#0f0906'); col[la&(e<.0225)]=lin('#9a5a22'); col[la&(e<.0125)]=lin('#040202'); col[la&(np.hypot(x-.862,z-.734)<.0100)]=lin('#ffffff'); col[(np.hypot((x-1.175)/1.7,ay-.085)<.0165)&(z>.645)]=lin('#1c0f10')
    pal=(z<taglio+V*1.05)&(x>.74); col[pal]=(lin('#ef8f92')*(.86+.22*nf[...,None])*np.where((np.sin(x*62)>.55)[...,None],.80,1.))[pal]; k=pelle(on); f.add(P[k],col[k],30,V*1.03)
    # guance che si tendono quando apre la bocca
    P=griglia((.66,-.20,.40),(.93,.20,.52),.0145); P=np.concatenate([P+A(0,0,q*.0145/3) for q in(-1,0,1)],2); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,44); c_=.132+.02*np.clip((x-.75)/.15,0,1); m=(abs(ay-c_)<.014)&(x>.70)&(x<.90); fo=(abs(x-.705)<.010)&(ay<.135); on=m|fo; col=np.where((ay>c_-.004)[...,None],lin('#cf8d87'),lin('#c25662'))*(.85+.25*nf[...,None]); col[fo]=(lin('#7c2430')*(.8+.4*nf[...,None]))[fo]; f.add(P[on],col[on],32,.0205)
    # mandibola: enorme, con la lingua
    P=griglia((.62,-.25,.24),(1.30,.25,.48),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,44); ng=n_(P,9,2); ba=((abs(x-1.100)/.165)**2.8+(ay/.180)**2.8+(np.clip(.462-z,0,9)/.150)**2.8)**(1/2.8); br=((np.clip(abs(x-.84)-.05,0,9)/.14)**2.6+(ay/.145)**2.6+(np.clip(.462-z,0,9)/.115)**2.6)**(1/2.6); on=(np.minimum(ba,br)<=1)&(z<ZB-V*.4)
    h=np.clip((z-.30)/.10,0,1)[...,None]; col=lin('#e2a79c')*(1-h)+lin('#c98c88')*h; col=col*(.80+.40*nf[...,None]); t=z>ZB-V*1.9; bo=(ba<.86)|((x<.95)&(br<.80)); col[t&bo]=(lin('#e8787f')*(.86+.24*nf[...,None]))[t&bo]; k=pelle(on); f.add(P[k],col[k],31,V*1.03)
    P=griglia((.72,-.10,.43),(1.10,.10,.51),V); x,y,z=P[...,0],P[...,1],P[...,2]; on=ell(P,(.91,0,.445),(.175,.078,.040))<=1; col=lin('#f39aa0')*(.86+.24*n_(P,44)[...,None]); col[abs(y)<.010]*=.78; k=pelle(on); f.add(P[k],col[k],31,V)
    # orecchie piccole e tonde
    V=.0150; Q=[];C=[]
    for sg in(1,-1):
        for i in range(8):
            u=i/7; c=A(.665-.03*u,sg*(.120+.045*u),.745+.095*u); r_=.040*math.sin(math.pi*min(1,.30+.66*u))**.7+.004; k=int(r_/V+.5)
            for a in range(-k,k+1):
                for b in range(-k,k+1):
                    e=math.hypot(a,b)
                    if e<=k+.2 and(e>k-1.1): de=a>=0 and e<k-.1 and u>.2; Q.append(c+A(a*V,b*V,0)); C.append(lin('#e09a94') if de else so*(.85+.25*((i*5+a*3+b)%3)/2))
    f.add(np.array(Q),np.array(C),30,V*1.06)
    # denti: zanne inferiori curve, incisivi che puntano avanti
    V=.0098; Q=[];C=[]; ca,cb=lin('#c9a565'),lin('#fff6dc')
    for sg in(1,-1): curva(Q,C,A(1.150,sg*.118,.430),A(1.215,sg*.158,.560),A(1.125,sg*.168,.690),.036,34,V,ca,cb,.50,.008,.05); curva(Q,C,A(1.135,sg*.042,.430),A(1.170,sg*.045,.480),A(1.225,sg*.047,.545),.024,18,V,ca,cb,.35,.008); curva(Q,C,A(1.165,sg*.082,.430),A(1.180,sg*.085,.465),A(1.205,sg*.088,.495),.014,10,V,ca,cb,.4,.006)
    f.add(np.array(Q),np.array(C),31,V*1.08); Q=[];C=[]
    for sg in(1,-1):
        curva(Q,C,A(1.085,sg*.150,.480),A(1.100,sg*.165,.420),A(1.070,sg*.165,.365),.027,16,V,ca,cb,.5,.008); curva(Q,C,A(1.200,sg*.035,.480),A(1.205,sg*.036,.435),A(1.190,sg*.036,.390),.017,12,V,ca,cb,.4,.006); curva(Q,C,A(1.180,sg*.085,.480),A(1.185,sg*.086,.440),A(1.170,sg*.086,.405),.015,11,V,ca,cb,.4,.006)
        for j in range(5): Q+=[(.80+j*.045+a*V,sg*(.105+.004*j)+b*V,.455-h*V) for a in range(3) for b in range(2) for h in range(3)]; C+=[cb*.9]*18
    f.add(np.array(Q),np.array(C),30,V*1.08); f.chiudi(OS,((.26,.42),(.26,.44)),.06); return f
IP=dict(T=.86,S=.30,d=.64,fasi=dict(**{'as':0},ad=.5,ps=.72,pd=.22),alz=.07); IC=dict(T=.42,S=.40,d=.46,fasi=dict(**{'as':0},ad=.5,ps=.55,pd=.05),alz=.10); VIP=IP['S']/(IP['d']*IP['T']); VIC=IC['S']/(IC['d']*IC['T'])
def fermo_i(t): return dict(t=t,dz=-.006+.005*math.sin(t*1.9),sch2=.007*math.sin(t*1.9),collo=.02*math.sin(t*1.1),testa=.02*math.sin(t*1.5+1),testaz=.04*math.sin(t*.9),codam=.35,codaw=9.)
def passo_i(t,q=None,forza=1.): return {**quattro(t,**(q or IP),forza=forza),'codam':.30}
def corsa_i(t,forza=1.): o=passo_i(t,IC,forza); w=2*math.pi*t/IC['T']; o.update(dz=.02+.018*math.sin(2*w),pitch=.035*math.sin(w+.6),collo=.04*math.sin(w),testa=-.04*math.sin(w+.3)); return o
def coccodrillo():
    s=inspect.getsource(rettili.caimano)
    def ca(a,b,n=None):
        nonlocal s; assert a in s,a; s=s.replace(a,b)
    ca("lin('#5d6a34')","lin('#7d7748')"); ca("lin('#8d8a3e')","lin('#a08c50')"); ca("lin('#98a24e')","lin('#b0a364')"); ca("lin('#59662f')","lin('#787044')"); ca("lin('#6c7838')","lin('#8c8250')"); ca("lin('#d7d63c')","lin('#c9b83a')"); ca("lin('#e9dca4')","lin('#efdfa8')")
    ca("lar=.178-.085*u**.8+.012*np.exp(-((u-.90)/.10)**2)","lar=.170-.096*u**.62+.014*np.exp(-((u-.92)/.09)**2)-.010*np.exp(-((u-.76)/.06)**2)"); ca("lar2=.166-.086*u**.8","lar2=.158-.094*u**.62"); ca("(.178-.085*uu**.8+.012*math.exp(-((uu-.90)/.10)**2) if sup else .166-.086*uu**.8)-.020","(.170-.096*uu**.62+.014*math.exp(-((uu-.92)/.09)**2)-.010*math.exp(-((uu-.76)/.06)**2) if sup else .158-.094*uu**.62)-(.018 if sup or j!=4 else -.012)")
    ca("[5,6,4,7,5,4,3,4,6,7,6,4,4,3,3,3,2,2][j]","([5,6,4,7,5,4,3,4,6,7,6,4,4,3,3,3,2,2] if sup else [6,5,5,5,11,5,4,4,5,5,5,4,4,3,3,3,2,2])[j]"); ca("col[br]*=1.35","pass"); ca("f.PC=None; bs=f.chiudi(OS,A(.80,0,.34),1.10,","f.chiudi(OS,A(.80,0,.34),A(1.34,1.06,1.06),"); s='\n'.join(l for l in s.split('\n') if 'f.den=' not in l)
    g=dict(vars(rettili)); 
    class R2(rettili.Rettile):
        def add(q,P,c,parte,V): super().add(P,c,parte,V)
        def chiudi(q,OS,PT,KT,pesi):
            G=[]
            for P,c,pa,sz in q.L: h=(pa==30)|(pa==31); sz=np.array(sz,float); sz[h]*=1.24/1.; G.append((P,c,pa,sz))
            q.L=G; c0=Forma.chiudi; src=inspect.getsource(Forma.chiudi).replace('sz[h]*=KT','pass'); import textwrap; e=dict(vars(__import__('bestie'))); exec(textwrap.dedent(src),e); e['chiudi'](q,OS,PT,KT,pesi)
    g['Rettile']=R2; exec(s,g); return g['caimano']()
if __name__=='__main__':
    for q in(ippopotamo(),coccodrillo()): print(len(q.P),q.P.min(0),q.P.max(0),np.abs(q.W.sum(1)-1).max())
