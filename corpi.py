"""Anaconda verde e drago di Komodo a cubetti. Muso verso +x, terra a z=0, metri veri (anaconda accorciata)."""
from fiumi import *
from bestie import lati
from rettili import Rettile
exec(open(__import__('os').path.dirname(__import__('os').path.abspath(__file__))+'/serpe_base.txt').read())
class Boa(Serpe):
    """corpo grosso senza cappuccio; C = punti dalla coda alla testa"""
    L=6.6
    def raggio(s,q): return np.interp(q,[0,.15,.45,1.0,1.8,3.0,4.2,5.2,6.0,6.45,6.6],[.098,.092,.100,.138,.178,.196,.180,.135,.080,.038,.022])
    def capp(s,q): return 0.
    def __init__(f,g=1.,cucciolo=False):
        f.V=V=.030*g; P=[];C=[];SL=[]; n=int(f.L/V); ol=lin('#66782c') if not cucciolo else lin('#7f9436'); ne=lin('#15170c'); gi=lin('#f0c93a'); cr=lin('#e6d98c'); s1,s2=.40,.235
        for j in range(n):
            q=j*V; R=float(f.raggio(q)); k=int(R/V+1.5); Y,Z=np.meshgrid(np.arange(-k,k+1)*V,np.arange(-k,k+1)*V,indexing='ij'); on=np.hypot(Y,Z)<=R*1.02+V*.12; p=np.pad(on,1); vis=on&~(p[2:,1:-1]&p[:-2,1:-1]&p[1:-1,2:]&p[1:-1,:-2])
            if j in(0,n-1): vis=on
            y,z=Y[vis],Z[vis]; m=len(y); nf=rumore(np.full(m,q*30),y*30+9,z*30+9); ng=rumore(np.full(m,q*6),y*8+9,z*8+9); an=np.arctan2(abs(y),z); col=np.tile(ol,(m,1))*(.66+.62*nf[:,None])*(.86+.3*ng[:,None]); col[((j+np.round(y/V).astype(int))%2==0)]*=.90
            for sg in(1,-1): # macchie nere tonde sul dorso, sfalsate
                fa=(q+(s1/2 if sg>0 else 0))%s1-s1/2; b=((fa/.122)**2+((np.arctan2(y,z)-sg*.62)*R/.078)**2<1)&(q>.30); col[b]=ne*(.7+.8*nf[b,None])
            fa=(q%s2)-s2/2; d=np.hypot(fa,(an-1.62)*R*1.1); la=(q>.35); a=la&(d<.066); col[a]=ne; a=la&(d<.041); col[a]=gi*(.85+.3*nf[a,None])
            pa=an>2.12; col[pa]=(cr*(.80+.30*nf[:,None]))[pa]; b=pa&(ng>.60); col[b]=ne*1.3
            P.append(np.c_[y,z]); C.append(col); SL.append(np.full(m,j))
        f.yz=np.concatenate(P); f.sl=np.concatenate(SL); f.kw=np.ones(len(f.sl)); cb=np.concatenate(C); f.nb=len(cb); f.n=n; H=[]
        V=.0150*(g if g<1.5 else 1.6); P=griglia((-.10,-.17,-.12),(.46,.17,.16),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,46)
        cra=ell(P,(.10,0,.012),(.175,.128,.082)); mu=ell(P,(.265,0,.002),(.165,.094,.062)); pu=ell(P,(.360,0,-.002),(.070,.074,.050)); gu=ell(Pa,(.09,.078,-.010),(.13,.060,.060)); so=ell(Pa,(.235,.060,.058),(.062,.030,.024)); oc=ell(Pa,(.245,.066,.042),(.036,.028,.030)); nk=ell(P,(-.05,0,.0),(.12,.092,.090)); F=np.minimum.reduce([cra,mu,pu,gu,so,oc,nk]); on=(F<=1)&((z>-.022)|(x<.01))
        h=np.clip((z+.01)/.07,0,1)[...,None]; col=(lin('#8a8a3a')*(1-h)+lin('#56652a')*h)*(.72+.5*nf[...,None]); col[(abs(np.sin(x*40+1))<.15)&(z>.03)]*=.72
        # riga scura dietro l'occhio con bordo arancio
        rz_=.030-(.245-x)*.16; st=(x<.225)&(x>-.06)&(ay>.050); col[st&(abs(z-rz_-.026)<.013)]=lin('#e08a2a'); col[st&(abs(z-rz_)<.016)]=ne; col[st&(abs(z-rz_+.026)<.012)]=lin('#e8b23c')
        lb=(z<-.004)&(x>.08); col[lb]=(lin('#cdbb62')*(.8+.3*nf[...,None]))[lb]; col[lb&(abs((x%.050)-.025)<.007)]*=.45; col[(x<.02)&(z<-.05)]=lin('#e6d98c')
        e=np.hypot(x-.250,(z-.040)*1.05); la=ay>.064; col[la&(e<.036)]=lin('#120d06'); col[la&(e<.0275)]=lin('#f2a51c'); col[la&(abs(x-.250)<.0075)&(e<.026)]=lin('#050302'); col[la&(np.hypot(x-.260,z-.050)<.0085)]=lin('#fffdf0'); col[(np.hypot(x-.395,z-.020)<.012)&(ay>.026)]=lin('#0c0804'); de=(z<-.022+V*1.1)&(x>.04)&(ell(P,(.23,0,0),(.175,.076,.2))<1); col[de]=lin('#f0a3a6'); k=pelle(on); H.append((P[k],col[k],30,V))
        P=griglia((-.03,-.16,-.11),(.44,.16,-.01),V); x,y,z=P[...,0],P[...,1],P[...,2]; nf=n_(P,46); on=(np.minimum(ell(P,(.11,0,-.024),(.16,.112,.052)),ell(P,(.25,0,-.024),(.158,.082,.040)))<=1)&(z<-.024); col=lin('#e2d284')*(.80+.28*nf[...,None]); col[(abs((x%.050)-.025)<.007)&(z>-.045)]*=.5; t=z>-.024-V*1.2; col[t&(ell(P,(.21,0,0),(.175,.066,.3))<1)]=lin('#e58d96'); k=pelle(on); H.append((P[k],col[k],31,V))
        # tante file di dentini all'indietro, niente zanne da veleno
        def riga(x0,x1,ya,yb,m,giu): return [(x0+(x1-x0)*i/(m-1)-h*.006,sg*(ya+(yb-ya)*(i/(m-1))**1.6),giu*(h*.0088)) for sg in(1,-1) for i in range(m) for h in range(4 if i>m*.45 else 3)]
        Q=[(a,b,-.026+c) for a,b,c in riga(.12,.385,.082,.036,9,-1)]+[(a,b,-.026+c) for a,b,c in riga(.14,.31,.036,.018,6,-1)]; H.append((np.array(Q),np.tile(lin('#fffdf2'),(len(Q),1)),30,.0105)); Q=[(a-.005,b,-.026+c) for a,b,c in riga(.12,.360,.074,.034,9,1)]; H.append((np.array(Q),np.tile(lin('#fffdf2'),(len(Q),1)),31,.0105))
        Q=[(i*.013,0,0) for i in range(15)]+[(.195+i*.012,sg*(.006+i*.0075),.0025*i) for sg in(1,-1) for i in range(7)]; H.append((np.array(Q),np.tile(lin('#1d1016'),(len(Q),1)),32,.0145))
        f.hP=np.concatenate([q[0] for q in H]); hc=np.concatenate([q[1] for q in H]); f.hk=np.concatenate([np.full(len(q[0]),q[2]) for q in H]); f.hv=np.concatenate([np.full(len(q[0]),q[3]) for q in H]); f.c=np.clip(np.concatenate([cb,hc]),0,1); f.P=np.zeros((len(f.c),3))
        ks=1.30*(1. if not cucciolo else 1.25); f.hP*=ks; f.hv*=ks; f.CH={a:tuple(np.array(b)*ks) for a,b in {'naso':(.42,0,.0),'occhio':(.25,-.09,.040),'cima':(.10,0,.10),'bocca':(.34,0,-.03),'nuca':(-.02,0,.08),'dente':(.33,-.05,-.05)}.items()}
    def telaio(f,p):
        K=np.asarray(p['C'],float); q=np.arange(f.n)*f.V; s=np.linspace(0,1,len(K)); 
        S=dolce(K)[::-1]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; X=np.stack([np.interp(q,s,S[:,i]) for i in range(3)],1); fu=q>s[-1]; d=S[-1]-S[-6]; d/=np.linalg.norm(d)+1e-9; X[fu]=S[-1]+(q[fu]-s[-1])[:,None]*d
        T=-np.gradient(X,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; N=np.zeros_like(T); n=A(0,0,1.); w=p.get('torna',.05)*f.V/.03; U_=np.tile(A(0,0,w),(f.n,1))
        if 'fuori' in p: (yc,zc,R_,x0,x1)=p['fuori']; d_=X[:,1:]-A(yc,zc); r_=np.linalg.norm(d_,axis=1)+1e-6; m=np.exp(-((r_-R_)/.13)**2)*np.clip((X[:,0]-x0)/.1+1,0,1)*np.clip((x1-X[:,0])/.1+1,0,1)*.35; U_=U_+np.c_[0*r_,d_/r_[:,None]*m[:,None]]
        for j in range(f.n-1,-1,-1): n=n+U_[j]; n=n-T[j]*(n@T[j]); n/=np.linalg.norm(n)+1e-9; N[j]=n
        return X,T,np.cross(N,T),N
def dolce(K,m=16):
    """curva morbida che passa per tutti i punti"""
    K=np.asarray(K,float); E=np.r_[[2*K[0]-K[1]],K,[2*K[-1]-K[-2]]]; u=np.linspace(0,1,m,endpoint=False)[:,None]; S=[]
    for i in range(1,len(E)-2): a,b,c,d=E[i-1:i+3]; S.append(.5*(2*b+(c-a)*u+(2*a-5*b+4*c-d)*u**2+(3*b-a-3*c+d)*u**3))
    return np.concatenate(S+[K[-1:]])
NC=64
def filo(K,L=Boa.L):
    """ricampiona il sentiero (coda->testa) in NC punti uguali, lungo esattamente L contando dalla testa"""
    S=dolce(K)[::-1]; s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(S,axis=0),axis=1))]; q=np.linspace(0,L,NC); X=np.stack([np.interp(q,s,S[:,i]) for i in range(3)],1); fu=q>s[-1]; d=S[-1]-S[-8]; d/=np.linalg.norm(d)+1e-9; X[fu]=S[-1]+(q[fu]-s[-1])[:,None]*d; return X[::-1]
class Drago(Rettile):
    def vertici(s,p,*a,**k):
        l=p.get('lingua',0.); P0,z0=s.P,s.sz; P=P0.copy(); sz=z0.copy(); i=s.lin; x0=s.lx; P[i,0]=x0+(P0[i,0]-x0)*max(.02,l); P[i,2]+=(P0[i,0]-x0)*l*.35*math.sin(p.get('t',0)*22)-.10*(P0[i,0]-x0)*l; sz[i]=z0[i]*(l>.05); s.P,s.sz=P,sz; r=super().vertici(p,*a,**k); s.P,s.sz=P0,z0; return r
def komodo(g=1.,cucciolo=False):
    f=Drago(); VC=.0235*g; OS={'bacino':(None,A(-.46,0,.37),A(-.15,0,.375)),'addome':('bacino',A(-.15,0,.375),A(.15,0,.38)),'torace':('addome',A(.15,0,.38),A(.48,0,.41)),'collo':('torace',A(.48,0,.42),A(.84,0,.52)),'testa':('collo',A(.84,0,.53),A(1.40,0,.49)),'mandibola':('testa',A(.90,0,.452),A(1.38,0,.43)),
     'coda1':('bacino',A(-.52,0,.36),A(-.90,0,.28)),'coda2':('coda1',A(-.90,0,.28),A(-1.28,0,.19)),'coda3':('coda2',A(-1.28,0,.19),A(-1.68,0,.115)),'coda4':('coda3',A(-1.68,0,.115),A(-2.14,0,.07))}
    lati(OS,(.38,.160,.35),(.27,.300,.25),(.38,.310,.075),(.49,.32,.022),(-.42,.160,.34),(-.27,.31,.24),(-.44,.32,.085),(-.30,.34,.022)); f.sole=(.43,-.37)
    f.CH={'naso':('testa',(1.43,0,.53)),'fronte':('testa',(.98,0,.66)),'occhio':('testa',(1.06,-.11,.60)),'zanna':('testa',(1.33,.04,.44)),'bocca':('mandibola',(1.36,0,.45)),'gola':('collo',(.70,0,.40)),'collo':('collo',(.66,0,.48)),'spalla':('torace',(.35,0,.60)),'schiena':('addome',(0,0,.58)),'centro':('addome',(0,0,.375)),'groppa':('bacino',(-.46,0,.55)),'coda':('coda4',(-2.10,0,.08)),'codam':('coda2',(-1.1,0,.24)),'codaf':('coda3',(-1.52,0,.14)),'manos':('manos',(.50,.32,.03)),'manod':('manod',(.50,-.32,.03))}
    P=griglia((-2.20,-.46,0),(.98,.46,.72),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    pi=lambda a,b,ra,rb,sy: cono(P,a,b,ra,rb,sy); mr=.6*VC
    metti(pi(A(-.46,0,.365),A(-.05,0,.360),.165,.200,1.12),0); metti(pi(A(-.05,0,.360),A(.36,0,.385),.200,.172,1.10),0); metti(pi(A(.36,0,.40),A(.62,0,.46),.168,.128,1.02),0); metti(pi(A(.62,0,.46),A(.92,0,.53),.128,.112,1.0),0); metti(ell(P,(.72,0,.405),(.17,.090,.075)),0)
    metti(pi(A(-.46,0,.365),A(-.90,0,.275),.160,.118,.95),1); metti(pi(A(-.90,0,.275),A(-1.28,0,.19),.118,.086,.72),1); metti(pi(A(-1.28,0,.19),A(-1.68,0,.115),.086,max(.056,mr),.62),1); metti(pi(A(-1.68,0,.115),A(-2.14,0,.07),max(.056,mr),max(.024,mr),.62),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(.37,sg*.14,.355),o('omero')[2],.098,.068),k); metti(cono(P,o('avam')[1],o('avam')[2],.068,.046),k); metti(ell(P,(.43,sg*.315,.034),(.074,.056,.036)),k)
        metti(cono(P,A(-.42,sg*.14,.345),o('femore')[2],.122,.078),k+6); metti(cono(P,o('tibia')[1],o('tibia')[2],.078,.050),k+6); metti(ell(P,(-.38,sg*.33,.036),(.095,.060,.038)),k+6)
        for j in range(5):
            a=(j-2)*.30; metti(cono(P,A(.45,sg*.315,.026),A(.45+.115*math.cos(a),sg*(.315+.115*math.sin(a)),.016),max(.020,mr),max(.015,mr)),k); metti(cono(P,A(-.33,sg*.335,.026),A(-.33+.14*math.cos(a),sg*(.335+.14*math.sin(a)),.016),max(.022,mr),max(.016,mr)),k+6)
    on=(F<=1)&(z>0); nf=n_(P,34); ng=n_(P,6,3); nm=n_(P,14,6)
    a_,b_,c_=(lin('#77756f'),lin('#282725'),lin('#a8946a')) if not cucciolo else (lin('#7f8f45'),lin('#35402a'),lin('#e3b93c')); h=np.clip((z-.28)/.26,0,1)[...,None]; col=c_*(1-h)*.55+a_*(1-(1-h)*.55); m_=(.72*np.clip((ng-.46)*6,0,1))[...,None]; col=col*(1-m_)+b_*m_
    if cucciolo: q=(np.sin(x*30)>.35); col[q]=c_
    sq=(np.round(x/VC).astype(int)+np.round(y/VC).astype(int)*2+np.round(z/VC).astype(int))%3==0; col=col*(.70+.55*nf[...,None])*np.where(sq,1.50,.90)[...,None]
    pie=(parte==0)&(x>.44)&(x<.92)&(abs(np.sin(x*46+z*14+2.*nm))<.30); col[pie]*=.45; pie=(parte==0)&(x<.30)&(x>-.40)&(z<.33)&(abs(np.sin(z*60+3*nm))<.22); col[pie]*=.72; pie=(parte==1)&(abs(np.sin(x*40))<.18); col[pie]*=.80
    pa=(z<.215+.35*np.clip(x-.40,0,1))&(parte==0); col[pa]=(lin('#b09a72')*(.75+.4*nf[...,None]))[pa]; col[(parte>1)&(z<.10)]*=.66; k=pelle(on); f.add(P[k],col[k],parte[k],VC*1.03)
    # scaglie a rilievo sul dorso
    if g==1:
        r=np.random.default_rng(4); C=np.argwhere(k&(parte<=1)&(z>.20)); C=C[r.random(len(C))<.34]; ix=tuple(C.T); p=P[ix]; ce=np.c_[p[:,0]*0,p[:,1],p[:,2]-np.interp(p[:,0],[-2.14,-1.68,-1.28,-.9,-.46,.36,.62,.92],[.07,.115,.19,.275,.365,.385,.46,.53])]; ce/=np.linalg.norm(ce,axis=1)[:,None]+1e-6; f.add(p+ce*.010,col[ix]*1.25,np.where(parte[ix]==1,1,0),VC*.70)
    # unghie lunghe e curve
    for sg,p,q in((1,40,8),(-1,41,11)):
        Q=[(.45+(.115+h*.010)*math.cos((j-2)*.30),sg*(.315+(.115+h*.010)*math.sin((j-2)*.30)),.024+.010*math.sin(h*.6)-h*.0022) for j in range(5) for h in range(6)]; f.add(np.array(Q),np.tile(lin('#17140f'),(len(Q),1)),p,.0135); Q=[(-.33+(.14+h*.010)*math.cos((j-2)*.30),sg*(.335+(.14+h*.010)*math.sin((j-2)*.30)),.024+.010*math.sin(h*.6)-h*.0022) for j in range(5) for h in range(6)]; f.add(np.array(Q),np.tile(lin('#17140f'),(len(Q),1)),q,.0135)
    # testa da varano: lunga, piatta, muso tondo
    V=.0150*(g if g<1.5 else 1.7); ZT=.452; P=griglia((.76,-.20,.42),(1.50,.20,.72),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,50); ng=n_(P,15,2); u=np.clip((x-.94)/.46,0,1)
    lar=.138-.052*u**.9; hh=.140-.052*u; mus=np.where((x>.88)&(x<1.47),((ay/lar)**2.5+(np.clip(z-ZT,0,9)/hh)**2.5)**(1/2.5)+np.clip((x-1.36)/.085,0,2)**2*.62,9.); cr=ell(P,(.955,0,.525),(.150,.135,.105)); gu=ell(Pa,(.96,.090,.480),(.13,.060,.070)); so=ell(Pa,(1.060,.078,.606),(.085,.034,.024)); oc=ell(Pa,(1.070,.094,.576),(.042,.030,.034)); na=ell(Pa,(1.375,.036,.545),(.040,.028,.022)); nk=ell(P,(.86,0,.52),(.12,.115,.112))
    F=np.minimum.reduce([mus,cr,gu,so,oc,na,nk]); on=(F<=1)&((z>ZT)|(x<.90)); base=lin('#6c6a64') if not cucciolo else lin('#8a9a4a'); sq=(np.round(x/V).astype(int)*2+np.round(y/V).astype(int)+np.round(z/V).astype(int))%3==0; col=base*(.70+.55*nf[...,None])*np.where(sq,1.25,.94)[...,None]; ma=ng>.58; col[ma]*=.74; m=(x>1.28)&(z>.47); col[m]=(lin('#8d8676')*(.76+.42*nf[...,None]))[m]; lb=(z<.482)&(x>.96); col[lb]=(lin('#b9a77e')*(.80+.35*nf[...,None])*np.where((abs((x%.046)-.023)<.007)[...,None],.55,1.))[lb]
    b=so<1.08; col[b]=(lin('#5a544a')*(.8+.4*nf[...,None]))[b]; col[(np.hypot(x-.925,z-.545)<.021)&(ay>.10)]=lin('#1a1612')
    e=np.hypot(x-1.078,(z-.574)*1.08); la=ay>.088; col[la&(e<.037)]=lin('#130f0a'); col[la&(e<.0275)]=lin('#b5641e'); col[la&(e<.0165)]=lin('#050302'); col[la&(np.hypot(x-1.089,z-.584)<.0085)]=lin('#fffdf5'); col[(np.hypot(x-1.385,z-.552)<.013)&(ay>.040)]=lin('#0c0906')
    de=(z<ZT+V*1.05)&(x>.95)&(ay<lar-.030)&(x<1.415); col[de]=(lin('#e79a94')*(.9+.15*nf[...,None]))[de]; k=pelle(on); f.add(P[k],col[k],30,V*1.03)
    P=griglia((.82,-.18,.34),(1.48,.18,.47),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,50); u=np.clip((x-.94)/.46,0,1); l2=.128-.050*u**.9; h2=.088-.040*u; q=np.where((x>.88)&(x<1.45),((ay/l2)**2.5+(np.clip(ZT-z,0,9)/h2)**2.3)**(1/2.4)+np.clip((x-1.345)/.085,0,2)**2*.62,9.); on=(q<=1)&(z<ZT); col=(lin('#a8987a') if not cucciolo else lin('#d8cf8a'))*(.72+.45*nf[...,None]); col[(z>.425)&(abs((x%.046)-.023)<.007)]*=.55; t=(z>ZT-V*1.1); qq=t&(ay<l2-.028)&(x<1.395); col[qq]=(lin('#d9737c')*(.9+.15*nf[...,None]))[qq]; k=pelle(on); f.add(P[k],col[k],31,V*1.03)
    # denti a lama curvi all'indietro, punte arancioni di ferro
    VD_=.0098; fe=lin('#ff7a12'); av=lin('#fff6df'); f.L2=[]
    for sup,p in((1,30),(0,31)):
        D=[];CD=[]
        for sg in(1,-1):
            for j in range(13):
                xx=1.405-j*.036-(0 if sup else .017); uu=np.clip((xx-.94)/.46,0,1); fr=np.clip((xx-1.36)/.085,0,1); l=((.138-.052*uu**.9) if sup else (.128-.050*uu**.9))*(1-.45*fr**2)-.020; H=[4,5,6,7,7,7,6,6,5,5,4,3,3][j]-(0 if sup else 1)
                for h in range(H):
                    for a in range(3 if h<H*.35 else 2 if h<H*.75 else 1): D.append((xx-a*VD_-h*.0048,sg*l,(ZT-h*VD_) if sup else (ZT-.004+h*VD_))); CD.append(fe if h>=H-2 else av)
        for y_ in(-.022,0,.022):
            for h in range(3): D.append((1.418 if sup else 1.398,y_,(ZT-h*VD_) if sup else (ZT-.004+h*VD_))); CD.append(fe if h==2 else av)
        f.add(np.array(D),np.array(CD),p,VD_*1.12)
    # lingua gialla biforcuta
    n0=sum(len(q[0]) for q in f.L); Q=[(1.36+i*.013,w*.006,.449) for i in range(22) for w in(-1,1)]+[(1.36+.286+i*.012,sg*(.008+i*.0065),.449) for sg in(1,-1) for i in range(8)]; f.add(np.array(Q),np.tile(lin('#ffcf4a'),(len(Q),1)),30,.0155); f.lin=np.arange(n0,n0+len(Q))
    f.PC=None; f.chiudi(OS,A(.86,0,.50),1.10,((.26,.40),(.26,.40))); f.lx=float(f.P[f.lin,0].min())
    f.ferro=np.where((np.abs(f.c-fe).sum(1)<.02)&((f.parte==30)|(f.parte==31)))[0]
    d=np.stack([seg(f.P,OS[o][1],OS[o][2])[0] for o in('bacino','coda1','coda2','coda3','coda4')],1); w=np.exp(-(d-d.min(1,keepdims=True))/.035); w[w<.02]=0; w/=w.sum(1,keepdims=True); m=f.parte==1; f.W[m]=0; f.W[np.ix_(m,[f.IX[o] for o in('bacino','coda1','coda2','coda3','coda4')])]=w[m]; return f
PK=dict(T=.95,S=.40,d=.62); VELK=PK['S']/(PK['d']*PK['T'])
def cammina_k(t,forza=1.,T=None):
    """passo del varano: corpo che ondeggia, zampe in diagonale"""
    T=T or PK['T']; o={}; f0=t/T
    for k,f in dict(ps=0,ad=.04,pd=.5,**{'as':.54}).items():
        p=(f0+f)%1; d=PK['d']
        if p<d: q=p/d; x=PK['S']*(.5-q); z=0; a=-.4*max(0,(q-.75)/.25)**2
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=PK['S']*(-.5+e); z=.095*math.sin(math.pi*q); a=-.4*(1-q)**1.5+.2*math.sin(math.pi*q)
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza)
    w=2*math.pi*f0; o.update(t=t,dz=.012*math.sin(2*w)*forza,piega=.24*math.sin(w)*forza,colloz=-.14*math.sin(w)*forza,testaz=-.09*math.sin(w)*forza,codaamp=.24*forza+.04,codav=2*math.pi/T,roll=.04*math.sin(w)*forza); return o
fermo_k=lambda t:dict(t=t,dz=.006*math.sin(t*2.2),codaamp=.12,codav=1.5,collo=-.05+.03*math.sin(t*1.4),testaz=.06*math.sin(t*1.1),lingua=max(0,math.sin(t*3.3))**.5*(math.sin(t*3.3)>.2))
if __name__=='__main__':
    b=Boa(); print('boa',len(b.c)); k=komodo(); print('komodo',len(k.P),k.P.min(0).round(2),k.P.max(0).round(2),len(k.ferro)); print(len(Boa(2.2,True).c),len(komodo(1.8,True).P))
