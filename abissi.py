"""Capodoglio e calamaro gigante a cubetti. Muso (e braccia) verso +x. 1 unita' = circa 2 metri veri."""
from animali import *
import math
CICATRICI=((6.6,4.6,2.0),(13.4,1.2,2.6),(19.6,5.4,1.9),(10.2,-3.0,1.6),(21.8,-.6,1.9))
def capodoglio():
    L=84; G=griglia(L,20,22); i,y,z=[q*K for q in G]; t=np.clip(i/L,0,1); ay=abs(y)
    TA=[(0,5.0),(.012,6.6),(.04,7.8),(.10,8.5),(.20,8.8),(.32,8.5),(.45,8.2),(.57,6.9),(.70,4.8),(.83,2.9),(.93,1.7),(1,1.0)]; TB=[(0,3.0),(.012,4.4),(.04,5.4),(.10,6.0),(.20,6.3),(.32,6.5),(.45,6.7),(.57,5.6),(.70,3.7),(.83,2.1),(.93,1.3),(1,1.5)]; TC=[(0,1.9),(.10,1.5),(.20,1.2),(.33,.5),(.45,0),(.7,.4),(1,.9)]
    a,b,c=curva(t,TA),curva(t,TB),curva(t,TC); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.3,y*1.3,z*1.3); n3=rumore(i*.22+9,y*.9,z*.9); q=n2[...,None]; te=np.clip((30-i)/6,0,1); e=2.2+1.5*te
    ZT=-5.4; giu=np.clip((c-.15*a-z)/(.85*a),0,1); w=1-te*.50*giu**1.4; r=(ay/(b*w))**e+(abs(z-c)/a)**e; on=(r<=1)&(i>=0)&(i<=L)
    parte=np.zeros(on.shape,int); su=np.clip((z-c)/a,-1,1); h=np.clip(.5+.5*su+.35*(n-.5),0,1)[...,None]
    col=lin('#a9adb4')*(1-h)+lin('#565d6b')*h; col=col*(.72+.56*q)
    ru=(i>29)&(np.sin(z*2.6+5*n+.10*i)+.7*n3>1.05)&(t<.86); col[ru]*=.60; ru=(i>31)&(np.sin(i*1.25+4*n)>.93)&(t<.8); col[ru]*=.78
    # sotto la testa: palato chiaro, taglio della bocca
    T0,T1=4.6,26.; bo=(i>=T0-1.6)&(i<=T1); on[bo&(z<ZT)]=False; on[(i<T0-1.6)&(z<ZT+.9)]=False; pal=on&bo&(z<ZT+.7); col[pal]=(lin('#e9a6a6')*(.85+.3*q))[pal]
    lab=on&bo&(z>=ZT+.7)&(z<ZT+2.1); col[lab]=(lin('#d9dcda')*(.80+.32*q))[lab]; m=on&(i>T1)&(i<T1+7)&(z<ZT+1.2)&(n>.52); col[m]=(lin('#c4c8c8')*(.8+.3*q))[m]
    for sg in(-1,1):
        for x in np.arange(6.6,22.6,1.6): col[on&bo&(z<ZT+.7)&((i-x)**2+(y-sg*1.05)**2<.30)]=lin('#8a3f49')
    # mandibola lunga e stretta
    u=np.clip((i-T0)/(T1-T0),0,1); lw=1.15+.75*u**1.0+1.9*np.clip((u-.72)/.28,0,1)**1.6; al=1.7+1.0*np.clip((u-.6)/.4,0,1); ma=(i>=T0)&(i<=T1+1.)&(z<ZT-.05)&(z>=ZT-al)&((ay/lw)**2.6+(np.clip(ZT-z,0,9)/al)**2.6<=1.); ma|=(i>=T0-.8)&(i<T0)&(ay<.8)&(z<ZT-.05)&(z>ZT-1.3); on[ma]=True; parte[ma]=1; col[ma]=(lin('#b4b7bb')*(.72+.5*q))[ma]; k=ma&(z>ZT-.75); col[k]=(lin('#f0c4bf')*(.85+.25*q))[k]; k=ma&(ay>lw-1.0)&(z>ZT-1.2); col[k]=(lin('#dfe1de')*(.85+.25*q))[k]
    # occhio, cicatrici rotonde delle ventose
    la=ay>.45*b*w; o=(i-28.6)**2+(z-ZT-1.7)**2; col[(o<2.9)&la&on]=lin('#a3a5a8'); col[(o<1.5)&la&on]=lin('#2a1c18'); col[(o<.55)&la&on]=lin('#050404'); col[((i-28.2)**2+(z-ZT-2.2)**2<.20)&la&on]=lin('#ffffff')
    for x,zz,R in CICATRICI:
        d=np.hypot(i-x,z-zz); m=on&la&(abs(d-R)<.33); col[m]=(lin('#f1e4dc')*(.80+.25*q))[m]*.9+col[m]*.1; m=on&la&(d<R-.33); col[m]*=1.10
    def pinna(m,f): on[m]=True; col[m]=(lin('#5d6472')*(.72+.56*q)*(1.1-.35*np.clip(f,0,1)[...,None]))[m]
    k=z-6.0; m=(k>=0)&(k<3.6)&(i>=50+1.0*k)&(i<=59.5-.7*k)&(ay<=1.3-.2*k); pinna(m,k/4)
    for x in(62.5,66.5,70.5,74.): kk=z-curva(np.array(x/L),TC)-curva(np.array(x/L),TA)+.5; m=(kk>=0)&(kk<1.4)&(abs(i-x)<1.3-.5*kk)&(ay<.7); pinna(m,kk*0)
    k=(ay-4.6)/.84; w_=curva(k,[(0,5),(3,6.2),(7,6.0),(9.5,4.4),(11,2.2)]); m1=33.+.50*k; zz=-4.6-.55*k; m=(k>=0)&(k<11)&(i>=m1)&(i<=m1+w_)&(abs(z-zz)<=np.clip(1.05-.05*k,.5,2)); pinna(m,k/11); parte[m]=np.where(y>0,2,3)[m]
    k=ay-.3; m=(k>=0)&(k<17.5)&(i>=77.5+.40*k+.006*k*k)&(i<=89.5-.10*k-.5*np.clip(3-k,0,9))&(abs(z-.9)<=np.clip(.95-.03*k,.4,1)); pinna(m,k/17)
    P,cc,p=chiudi(G,on,col,parte); D=[]; H=K*.5
    for sg in(-1,1):
        for j,x in enumerate(np.arange(6.4,22.4,1.6)):
            lw_=1.15+.75*(x-T0)/(T1-T0)
            for hh,dd in((0,2),(1,2),(2,2),(3,1),(4,1)):
                for a1 in range(dd):
                    for a2 in range(dd): D.append((-(x+(a1-(dd-1)/2)*H)/K,sg*(lw_-.42)/K+(a2-(dd-1)/2)*.5,(ZT+.05+hh*H)/K,hh))
    D=np.array(D); cd=lin('#fff6df')*(.80+.05*D[:,3:4]); s1=np.r_[np.ones(len(P)),np.full(len(D),.54)]
    return np.r_[P,D[:,:3]],np.r_[cc,cd],np.r_[p,np.ones(len(D),int)],s1,L/K
ZT=-.54; CERN=2.62 # taglio della bocca e distanza muso-cerniera, in unita'
def testa_capo(xx,psi,fuori=0.):
    """punto e normale sulla testa del capodoglio: xx = distanza dal muso (unita'), psi angolo attorno (90 = sopra)"""
    t=np.clip(xx*10/84,0,1); TA=[(0,5.0),(.012,6.6),(.04,7.8),(.10,8.5),(.20,8.8),(.32,8.5),(.45,8.2)]; TB=[(0,3.0),(.012,4.4),(.04,5.4),(.10,6.0),(.20,6.3),(.32,6.5),(.45,6.7)]; TC=[(0,1.9),(.10,1.5),(.20,1.2),(.33,.5),(.45,0)]; a,b,c=[curva(t,Q)*.1 for Q in(TA,TB,TC)]
    e=3.4; C,S=np.cos(psi),np.sin(psi); z0=c+a*np.sign(S)*abs(S)**(2/e); giu=np.clip((c-.15*a-z0)/(.85*a),0,1); w=1-.5*giu**1.4; y0=b*w*np.sign(C)*abs(C)**(2/e); N=np.stack([0*C,C/b,S/a],-1); N/=np.linalg.norm(N,axis=-1)[...,None]; return np.stack([8.4*.45-xx,y0,z0],-1)+N*np.asarray(fuori)[...,None],N
# ---------------------------------------------------------------- calamaro
VC=.046; NB=26
class Forma_:
    def __init__(s):
        r=np.random.default_rng(5); P=[];C=[];S=[];F=[]; R1,R2,CH,PA=[lin(q) for q in('#d8402f','#8f1f2a','#ffb49a','#ffe6d6')]
        g=np.arange(-2.5,.75,VC); h=np.arange(-.85,.86,VC); X,Y,Z=np.meshgrid(g,h,h,indexing='ij'); rr=np.hypot(Y,Z); ux=np.clip(-X/2.35,0,1); ra=np.where(X<=0,.335*np.clip(1-ux**2.3,0,1)**.75+.0,0); ma=(X<=0)&(X>-2.35)&(rr<ra)
        te=(X>-.06)&(X<.62)&((rr/(.235+.05*np.sin(np.clip(X/.6,0,1)*np.pi)))<1); im=(X>-.10)&(X<=0)&(rr<.365); fi=(X<-1.28)&(X>-2.42)&(abs(Z)<VC*.75)&(abs(Y)<.80*np.clip(1-abs((X+1.86)/.58)**1.55,0,1)); on=ma|te|im|fi
        p=np.pad(on,1); vis=on&~(p[2:,1:-1,1:-1]&p[:-2,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,:-2,1:-1]&p[1:-1,1:-1,2:]&p[1:-1,1:-1,:-2])
        n=rumore(X*5+20,Y*5+20,Z*5+20); n2=rumore(X*17+50,Y*17+50,Z*17+50); k=np.clip(.5+1.1*(n-.5)-.9*Z/.35*.3,0,1)[...,None]; c=(R1*k+R2*(1-k))*(.72+.56*n2[...,None]); pu=(n2>.70)&(X<-.05); c[pu]=(CH*.75)[None]*1.; c[im]=(CH*(.75+.4*n2[...,None]))[im]; m=fi&~ma; c[m]=(lin('#e8604a')*(.72+.5*n2[...,None]))[m]; b_=m&(abs(Y)>.80*np.clip(1-abs((X+1.86)/.58)**1.55,0,1)-VC*1.2); c[b_]=(CH*(.8+.3*n2[...,None]))[b_]
        P.append(np.stack([X[vis],Y[vis],Z[vis]],1)); C.append(c[vis]); S.append(np.full(vis.sum(),VC*1.03)); F.append(np.where(m[vis],1,0))
        # occhi enormi
        v=.026; q=np.arange(-9,10)*v
        for sg in(-1,1):
            A_,B_,D_=np.meshgrid(q,q,q,indexing='ij'); d=np.sqrt(A_**2+(B_*1.35)**2+D_**2); m=(d<.205)&(d>.205-v*1.9)&(B_*sg>-.02); e=np.hypot(A_,D_); cc=np.where((e<.185)[...,None],lin('#ffe08a'),lin('#ffd9c8')); cc=np.where((e<.150)[...,None],lin('#ffc23a')*(.75+.5*(np.sin(np.arctan2(D_,A_)*14)>0))[...,None],cc); cc=np.where((e<.098)[...,None],lin('#0a0708'),cc); cc=np.where((np.hypot(A_-.052,D_-.062)<.034)[...,None],lin('#ffffff'),cc); P.append(np.stack([A_[m]+.27,B_[m]+sg*.215,D_[m]],1)); C.append(cc[m]); S.append(np.full(m.sum(),v*1.04)); F.append(np.full(m.sum(),2))
        # becco
        v=.03
        for hh in range(7):
            w_=3-hh//2
            for a1 in range(-w_,w_+1):
                for a2 in range(-w_,w_+1):
                    if a1*a1+a2*a2<=w_*w_+.5: P.append(np.array([[.60+hh*v,a1*v,a2*v]])); C.append(lin('#2c1a14')[None]*(.8+.12*hh)); S.append(np.array([v*1.04])); F.append(np.array([3]))
        s.P,s.c,s.S,s.F=[np.concatenate(q) for q in(P,C,S,F)]
        # braccia: u lungo il braccio, sezione (n verso fuori, b di lato)
        J_=[];U_=[];O=[];Q=[];Z_=[]
        for j in range(10):
            lungo=j>=8; Lb=4.0 if lungo else 2.15; st=.042; m=int(Lb/st)
            for k in range(m):
                u=(k+.5)/m; R=(.034+.055*np.exp(-((u-.93)/.052)**2)) if lungo else .094*(1-u)**.75+.014; nn=max(4,int(2*np.pi*R/st+.5)); 
                for a1 in range(nn):
                    an=2*np.pi*a1/nn+.3*k; dn,db=R*np.cos(an),R*np.sin(an)*(1.35 if lungo and u>.86 else 1); f=.72+.5*r.random(); cc=(CH if dn<-.35*R else R1*(.5+.5*min(1,.6+dn/R))+R2*.35)*f; J_.append(j);U_.append(u);O.append((dn,db));Q.append(cc);Z_.append(st*1.12)
                if (not lungo and k%2==0 and u<.93) or(lungo and(u>.86 or k%7==0) and u<.99):
                    for sg in(-1,1): w_=(.50*R) if not lungo else .62*R*1.2; J_.append(j);U_.append(u);O.append((-R-.012,sg*w_));Q.append(PA*r.uniform(.9,1.05));Z_.append(max(.026,.060*(1-u*.55)) if not lungo else .046)
        s.J,s.U=np.array(J_),np.array(U_); s.O=np.array(O); s.cb=np.array(Q); s.Z=np.array(Z_); s.tot=len(s.P)+len(s.J); s.col=np.clip(np.concatenate([s.c,s.cb]),0,1); s.lun=np.array([2.15]*8+[4.0]*2); s.phi=np.r_[(np.arange(8)+.5)*np.pi/4,np.pi*.5-.38+np.pi*np.array([.38,1.])*0+np.array([.38+np.pi/2,.38-np.pi/2])]
def base(av,rollio=0.):
    f=np.array(av,float); f/=np.linalg.norm(f); su=np.array([0,0,1.]) if abs(f[2])<.985 else np.array([0,-1.,0]); 
    l=np.cross(su,f); l/=np.linalg.norm(l); w=np.cross(f,l); cr,sr=math.cos(rollio),math.sin(rollio); return np.stack([f,l*cr+w*sr,w*cr-l*sr],1)
def braccia(FO,t,apri=.35,curva_=.5,onda=.22,tent=.5,apt=.12,vel=1.,punta=0.):
    """linee delle 10 braccia nel sistema del calamaro: (10,NB,3) e normali verso fuori"""
    s=np.linspace(0,1,NB); C=np.zeros((10,NB,3)); N=np.zeros((10,NB,3))
    for j in range(10):
        lu=j>=8; ph=FO.phi[j]+(.10*np.sin(t*vel*1.1+j)*s); L=FO.lun[j]*((.35+.65*tent) if lu else 1.)
        if lu: th=apt+.10*np.sin(2*np.pi*(s*1.3-t*vel*.40)+j*2.)*(.3+s)+.15*curva_*s
        else: th=apri*np.clip(s*3.2,0,1)*(1-.0*s)-curva_*s**2*1.9*(1 if apri>.3 else .5)+onda*np.sin(2*np.pi*(s*1.05-t*vel*.55)+j*1.7)*(.15+s)
        T=np.stack([np.cos(th),np.sin(th)*np.cos(ph),np.sin(th)*np.sin(ph)],1); T[:,2]+=onda*.7*np.cos(2*np.pi*(s*.9-t*vel*.43)+j*2.3)*s*(.35 if lu else 1); T[:,1]+=onda*.7*np.sin(2*np.pi*(s*.8-t*vel*.37)+j*1.1)*s*(.35 if lu else 1); T/=np.linalg.norm(T,axis=1)[:,None]; p0=np.array([.56,.135*np.cos(FO.phi[j]),.135*np.sin(FO.phi[j])]); C[j]=p0+np.concatenate([[np.zeros(3)],np.cumsum((T[1:]+T[:-1])/2,0)])*L/(NB-1); N[j]=np.stack([-np.sin(th),np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph)],1)
    return C,N
def linee(C,N):
    T=np.gradient(C,axis=1); T/=np.linalg.norm(T,axis=2)[...,None]+1e-9; N=N-(N*T).sum(2)[...,None]*T; N/=np.linalg.norm(N,axis=2)[...,None]+1e-9; return T,N,np.cross(T,N)
if __name__=='__main__':
    P,c,p,s,L=capodoglio(); print('capodoglio',len(P),np.bincount(p)); f=Forma_(); print('calamaro',len(f.P),len(f.J))
