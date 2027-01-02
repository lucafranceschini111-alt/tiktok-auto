"""Dunkleosteus (pesce corazzato) e scorpione di mare gigante a cubetti. Muso verso +x. i,y,z in decimi di unita'."""
from animali import *
import animali as _A
import math
LD=62.; ZB=-1.95
def _guscio(on):
    p=np.pad(on,1); return on&~(p[2:,1:-1,1:-1]&p[:-2,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,:-2,1:-1]&p[1:-1,1:-1,2:]&p[1:-1,1:-1,:-2])
def dunk():
    L=LD; G=griglia(L,17,17); i,y,z=[q*K for q in G]; t=np.clip(i/L,0,1); ay=abs(y)
    TA=[(0,3.0),(.02,4.3),(.06,5.7),(.12,6.9),(.20,7.9),(.30,8.5),(.395,8.3),(.41,7.3),(.55,6.1),(.70,4.0),(.83,2.3),(.93,1.5),(1,1.)]; TB=[(0,2.6),(.02,3.7),(.06,4.9),(.12,5.9),(.20,6.7),(.30,7.2),(.395,6.9),(.41,5.9),(.55,4.8),(.70,2.9),(.83,1.6),(.93,1.1),(1,.6)]; TC=[(0,-.9),(.06,-.3),(.15,.1),(.3,.2),(.5,.1),(.75,.4),(1,1.1)]
    a,b,c=curva(t,TA),curva(t,TB),curva(t,TC); r=(ay/b)**2.35+(abs(z-c)/a)**2.35; on=(r<=1)&(i>=0)&(i<=L); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.5,y*1.5,z*1.5); q=n2[...,None]; su=np.clip((z-c)/a,-1,1)
    # dietro: pelle verde petrolio a macchie, pancia chiara
    dor=mescola('#3c8187','#123942',np.clip(.35+.6*su+.5*(n2-.5),0,1)); ma=(rumore(i*.55+4,y*.55,z*.55)>.60)&(su>-.1); dor[ma]=(lin('#0d2a33')*(.8+.5*q))[ma]; lim=c-.42*a+1.1*(n-.5)*2; f=np.clip((z-lim)/.6,0,1)[...,None]; col=dor*f+lin('#d9dcc2')*(.82+.26*q)*(1-f)
    # davanti: corazza di piastre color bronzo
    ar=i<=.40*L; br=mescola('#d99b46','#7a4420',np.clip(.30+.55*su+.55*(n2-.5),0,1)); pa=np.clip((z-c+a*.55)/(a*.35),0,1)[...,None]; br=br*pa+lin('#e6c48a')*(.80+.3*q)*(1-pa); tub=(np.floor(i/1.3)+np.floor(z/1.3)+np.floor(ay/1.3))%3==0; br[tub]*=1.16; col[ar]=br[ar]
    cu=lambda m,cc='#3a1f12':col.__setitem__(m&on&ar,lin(cc)*(.8+.5*q)[m&on&ar]) 
    cu((abs(i-15.6-.30*(z-c))<.42)&(z>-4.5))                                  # giuntura testa-torace
    cu((abs(z-(3.9-.10*(i-15)))<.34)&(i>15.8)&(ay>1.5)); cu((abs(z+3.2-.16*(i-16))<.34)&(i>15.8)); cu((abs(i-21.0+.35*abs(z-.6))<.34)&(z<3.6)&(z>-3)&(ay>1))
    cu((abs(ay-2.1-.10*i)<.34)&(z>c+.45*a)&(i<15)); cu((abs(i-6.1-.25*(z-3))<.32)&(z>3.0)&(i<14)); cu((abs(i-.395*L)<.5),'#ffd27a')
    parte=np.zeros(on.shape,int)
    # occhio grande con anello di piastrine
    la=(r>.40)&on; o=np.hypot(i-8.4,z-1.55); col[(o<2.25)&la]=lin('#3a1f12'); col[(o<1.85)&la]=lin('#ffdf86'); col[(o<1.15)&la]=lin('#050607'); col[(np.hypot(i-8.0,z-2.05)<.48)&la]=lin('#ffffff')
    m=(abs(z-3.75-.34*(i-8.4))<.62)&(abs(i-8.3)<3.0)&la; col[m]=lin('#3a1f12')  # sopracciglio cattivo
    col[(np.hypot(i-1.9,z-2.0)<.5)&la]=lin('#2a150c')
    bocca_(G,on,col,parte,ZB,.0,13.2,TA,TB,TC,L,3.0,[1],.42,-.75,'#fff1c9',1.9); DENTI.pop()
    # niente denti: lame d'osso. Due zanne davanti sopra, due sotto, poi un bordo tagliente
    X=[];C=[];PA=[]; h_=K/2; rr=np.random.default_rng(5)
    def lama(x0,x1,H,y0,y1,su_,esp=.8,av=.0):
        for h in np.arange(0,H,h_):
            w=(x1-x0)*(1-h/H)**esp; xc=x0+(x1-x0)*.45+av*h
            for x in np.arange(xc-w*.45,xc+w*.55+.01,h_):
                e=(x-x0)/max(x1-x0,.1); yy=y0+(y1-y0)*min(1,max(0,e))
                for d in(-.5,0,.5) if h<H*.7 else(-.25,.25):
                    for sg in(-1,1): X.append((-x/K,sg*(yy+d*.62)/K,(ZB+(1.2-h if su_ else -1.3+h))/K)); C.append(.72+.30*h/H); PA.append(0 if su_ else 1)
    yb=lambda x:float(np.interp(x/L,[p for p,_ in TB],[v for _,v in TB]))*.80
    lama(.2,3.9,4.6,yb(.2)*.62,yb(3.9)*.86,True,.75,.10); lama(4.3,6.9,2.7,yb(4.3)*.90,yb(6.9)*.92,True); lama(7.2,12.2,1.7,yb(7.2)*.92,yb(12)*.93,True,.25)
    lama(1.6,4.4,4.2,yb(1.6)*.60,yb(4.4)*.74,False,.75,-.06); lama(4.8,11.5,1.7,yb(4.8)*.80,yb(11.5)*.86,False,.25)
    X=np.array(X); C=np.array(C)[:,None]; DENTI.append((X,lin('#fff1c9')*C*rr.uniform(.92,1.05,len(X))[:,None],np.array(PA)))
    def pinna(m,f,c1='#35757c',c2='#0f313a'): on[m]=True; col[m]=mescola(c1,c2,np.clip(f+.4*(n2-.5),0,1))[m]
    k=z-5.4; m=(k>=0)&(k<7.5)&(i>=33+.75*k+.03*k*k)&(i<=44+.30*k-.05*(7.5-k)*k)&(ay<=np.clip(1.3*(1-k/9),.35,9)); pinna(m,k/8)
    k=-z-2.6; m=(k>=0)&(k<4)&(i>=42+k)&(i<=48+.4*k)&(ay<.55); pinna(m,k/4)
    k=(ay-4.9)/.86; zz=-3.2-.40*k; w_=7.5*curva(k/11,[(0,.75),(.3,1.),(.65,.9),(.88,.55),(1,.2)]); m1=25.5+.70*k; m=(k>=0)&(k<11)&(i>=m1)&(i<=m1+w_)&(abs(z-zz)<=np.clip(.95-.04*k,.45,2)); pinna(m,k/12); parte[m]=np.where(y>0,2,3)[m]
    k=z-1.0; m=(k>=0)&(k<13)&(i>=55+.72*k)&(i<=63+.42*k)&(ay<.55); pinna(m,k/13); k=1.0-z; m=(k>=0)&(k<9)&(i>=55.5+.60*k)&(i<=63+.12*k)&(ay<.55); pinna(m,k/10)
    return con_denti(*chiudi(G,on,col,parte))+(L/K,)
# ---------------- scorpione di mare: pezzi separati e snodati
LS=47.
ROS,ROS2,CRE,SCU='#e2502f','#8a1c2b','#ffd79a','#2a0d16'
def _campo(x0,x1,y0,y1,z0,z1,v): return np.meshgrid(np.arange(x0,x1+v,v),np.arange(y0,y1+v,v),np.arange(z0,z1+v,v),indexing='ij')
def _prendi(on,C,G,v,seme=3):
    m=_guscio(on); rr=np.random.default_rng(seme); I,Y,Z=[q[m] for q in G]; return np.c_[-I,Y,Z],np.clip(C[m]*rr.uniform(.88,1.07,m.sum())[:,None],0,1),np.full(m.sum(),v)
def _tubo(pts,v,cf,piatto=1.):
    """tubo a cubetti lungo una spezzata: pts = (i,y,z,raggio); cf(s,d)->colore, s da 0 a 1"""
    p=np.array(pts,float); lo=p[:,:3].min(0)-p[:,3].max()-v; hi=p[:,:3].max(0)+p[:,3].max()+v; lo=np.floor(lo/v)*v; G=_campo(lo[0],hi[0],lo[1],hi[1],lo[2],hi[2],v); Q=np.stack(G,-1); best=np.full(Q.shape[:3],9.); ss=np.zeros(Q.shape[:3]); l=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p[:,:3],axis=0),axis=1))]
    for j in range(len(p)-1):
        a,b=p[j,:3],p[j+1,:3]; d=b-a; u=np.clip(((Q-a)@d)/(d@d),0,1); w=(Q-a-u[...,None]*d)*[1,1,1/piatto]; e=np.linalg.norm(w,axis=-1)/(p[j,3]+(p[j+1,3]-p[j,3])*u); m=e<best; best[m]=e[m]; ss[m]=((l[j]+u*(l[j+1]-l[j]))/l[-1])[m]
    return _prendi(best<=1,cf(ss,G),G,v)
def scorpione():
    """ritorna punti, colori, numero del pezzo, lato del cubetto (decimi di unita'), perni"""
    P=[];C=[];N=[];S=[]; perni={}
    def agg(q,n): P.append(q[0]); C.append(q[1]); N.append(np.full(len(q[0]),n)); S.append(q[2])
    v=.62; G=_campo(-1,LS+1,-10,10,-5,6,v); i,y,z=G; ay=abs(y); n2=rumore(i*1.4,y*1.4,z*1.4); q=n2[...,None]
    bordi=np.r_[9.5,9.5+np.cumsum([2.5,2.6,2.7,2.7,2.6,2.5,2.4,2.3,2.2,2.2,2.2,2.3])]; W_=np.interp(i,[0,.8,2.5,5,9.5,14,19,24,29,34,38.7],[2.5,4.2,5.6,6.5,6.9,7.9,7.7,6.3,4.5,3.1,2.3]); H_=np.interp(i,[0,1,4,9,15,22,30,38.7],[1.0,1.7,2.7,3.1,3.3,2.8,2.0,1.4])
    k=np.clip(np.searchsorted(bordi,i.ravel(),side='right').reshape(i.shape)-1,0,11); fr=np.clip((i-bordi[k])/(bordi[k+1]-bordi[k]),0,1); seg=i>9.5; gr=np.where(seg,.90+.13*fr,1.); W2,H2=W_*gr,H_*gr
    sopra=z>=0; r=(ay/W2)**2.3+(abs(z)/np.where(sopra,H2,H2*.62))**2.1; corpo=(r<=1)&(i>=0)&(i<=38.7)
    col=mescola(ROS,ROS2,np.clip(.10+.75*ay/W2+.6*(n2-.5),0,1)); col[~sopra]=(lin(CRE)*(.70+.35*q))[~sopra]; m=seg&(fr>.80)&sopra; col[m]=(lin(CRE)*(.85+.25*q))[m]; m=seg&(fr<.16); col[m]=(lin(SCU)*(.8+.5*q))[m]; m=seg&sopra&(ay<.9)&(fr>.25)&(fr<.8); col[m]=(lin('#ffb14a')*(.85+.3*q))[m]
    m=(~seg)&sopra&(abs(ay-W2*.84)<.5); col[m]=(lin(CRE)*(.8+.3*q))[m]; m=(~seg)&sopra&(abs(np.hypot((i-7.2)*1.1,ay)-2.6)<.34); col[m]=lin(SCU); m=(~seg)&sopra&(np.hypot(i-5.4,ay-.6)<.62); col[m]=lin('#fff0a0')
    # spine ai lati dei segmenti
    sp=seg&(fr>.55)&(ay>W2*.8)&(ay<W2+1.5*(fr-.55)/.45)&(abs(z)<.7)&(i<37); corpo|=sp; col[sp]=(lin(CRE)*(.9+.2*q))[sp]
    # occhi composti
    for sg in(-1,1):
        e=((i-3.9)/2.0)**2+((y-sg*4.5)/1.45)**2+((z-1.75)/1.45)**2; m=e<1; corpo|=m; qd=((np.floor(i/v)+np.floor(y/v)+np.floor(z/v))%2==0); col[m]=lin('#12d8c4')*.55; col[m&qd]=lin('#b8fff0'); m=m&(e>.55)&(z<1.2); col[m]=lin(SCU)
    # paletta della coda con spina
    u=(i-38.2)/8.8; w=3.9*np.sin(np.clip(u*1.02,0,1)**.75*np.pi)**.75+.25; te=(u>=0)&(u<=1)&(ay<=w)&(abs(z)<=.75+.5*(ay<.7)); corpo|=te; col[te]=mescola('#ffb14a',ROS2,np.clip(ay/(w+.1)+.3*(n2-.5),0,1))[te]; m=te&(ay<.7); col[m]=lin(CRE); m=te&(ay>w-.7); col[m]=lin(SCU)
    agg(_prendi(corpo,col,G,v),0)
    fa=lambda c1,c2,nodi:(lambda s,G:np.where((np.min([abs(s-x) for x in nodi],0)<.035)[...,None],lin(SCU),mescola(c1,c2,np.clip(s+.3*(rumore(*[g*1.6 for g in G])-.5),0,1))))
    for sg,o in((1,0),(-1,1)):
        # braccio + mano + dito fisso (1,2), dito mobile (3,4)
        y0=sg*2.3; perni[1+o]=(.6,y0,0.); v2=.5
        agg(_tubo([(.8,y0,0,1.15),(-3.5,y0+sg*1.0,.2,.95),(-7.5,y0+sg*1.3,.1,1.25)],v2,fa(ROS,ROS2,(.5,))),1+o)
        agg(_tubo([(-7.2,y0+sg*1.3,.1,1.5),(-9.5,y0+sg*1.5,.1,2.55),(-12.3,y0+sg*1.9,.1,2.2)],v2,fa('#f26a35',ROS2,(.0,)),.85),1+o)
        xf=y0+sg*3.2; agg(_tubo([(-11.8,y0+sg*2.9,.1,1.35),(-15.5,y0+sg*4.1,.1,1.2),(-19.,y0+sg*3.9,.1,.85),(-21.8,y0+sg*2.3,.1,.35)],v2,fa('#f26a35',SCU,(.02,)),.9),1+o)
        for j,x in enumerate((-13.2,-14.8,-16.4,-18.,-19.5)): yy=np.interp(-x,[11.8,15.5,19,21.8],[y0+sg*2.9,y0+sg*4.1,y0+sg*3.9,y0+sg*2.3]); h=(1.5,2.3,1.6,2.1,1.2)[j]; agg(_tubo([(x,yy-sg*.8,.1,.55),(x-.5,yy-sg*(.9+h),.1,.16)],.36,lambda s,G:lin('#fff1c9')*np.ones(s.shape+(1,))),1+o)
        pf=(-11.9,y0+sg*.6,.1); perni[3+o]=pf
        agg(_tubo([(-11.6,y0+sg*.6,.1,1.25),(-15.3,y0-sg*.9,.1,1.1),(-18.8,y0-sg*.7,.1,.8),(-21.4,y0+sg*.9,.1,.32)],v2,fa('#f26a35',SCU,(.02,)),.9),3+o)
        for j,x in enumerate((-13.6,-15.4,-17.2,-18.9)): yy=np.interp(-x,[11.6,15.3,18.8,21.4],[y0+sg*.6,y0-sg*.9,y0-sg*.7,y0+sg*.9]); h=(1.2,1.9,1.4,1.3)[j]; agg(_tubo([(x,yy+sg*.7,.1,.5),(x-.4,yy+sg*(.8+h),.1,.16)],.36,lambda s,G:lin('#fff1c9')*np.ones(s.shape+(1,))),3+o)
        # zampe (5..10) e remi (11,12)
        for j,(x,av,l) in enumerate(((3.4,-4.5,11.),(5.6,-1.5,11.5),(7.8,2.0,12.))):
            y1=sg*5.4; perni[5+2*j+o]=(x,y1,-.6); agg(_tubo([(x,y1,-.6,.95),(x+av*.35,y1+sg*l*.42,1.3,.75),(x+av*.8,y1+sg*l*.80,-.9,.55),(x+av*1.1,y1+sg*l,-4.0,.28)],v2,fa('#ef7a3c',ROS2,(.36,.70))),5+2*j+o)
        x=10.2; y1=sg*6.0; perni[11+o]=(x,y1,-.3); agg(_tubo([(x,y1,-.3,1.35),(x+1.2,y1+sg*5.5,.2,1.1),(x+3.4,y1+sg*9.0,0,1.3),(x+5.6,y1+sg*12.0,-.1,2.9),(x+7.2,y1+sg*14.6,-.2,1.6)],v2,fa('#f2803c',ROS2,(.34,.56)),.42),11+o)
    return np.concatenate(P),np.concatenate(C),np.concatenate(N),np.concatenate(S),perni
def pescetto(): C_,_=pesce('#7fb4b8','#d7e6c8'); K_=C_.v; return np.array([k for k in K_],float)-[4,0,0],np.array([lin(v[0]) for v in K_.values()])
