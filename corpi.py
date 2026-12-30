"""Megalodonte e mosasauro a cubetti, piu' autobus, dente, mano e ossa di balena. Muso verso +x. 1 cubetto = .65 (decimi di unita')."""
from animali import *
import animali as _A
import math
SM=1.36
def megalodonte():
    S=SM; L=54*S; G=griglia(L,25,24); ii,yy,zz_=[q*K for q in G]; i,y,z=ii/S,yy/S,zz_/S; Lo=54; t=np.clip(i/Lo,0,1); ay=abs(y)
    TA=[(0,.7),(.02,1.7),(.05,2.6),(.10,3.7),(.17,4.7),(.26,5.5),(.38,5.8),(.52,5.1),(.68,3.5),(.82,1.9),(.93,1.1),(1,.9)]; TB=[(0,.8),(.02,1.8),(.05,2.7),(.10,3.7),(.17,4.5),(.26,5.0),(.38,5.1),(.52,4.2),(.68,2.6),(.82,1.4),(.93,1.0),(1,.5)]; TC=[(0,1.2),(.1,.6),(.3,0),(.7,.3),(1,.6)]
    a,b,c=curva(t,TA),curva(t,TB),curva(t,TC); r=(ay/b)**2.15+(abs(z-c)/a)**2.15; on=(r<=1)&(i>=0)&(i<=Lo); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.5,y*1.5,z*1.5); n3=rumore(i*.8+7,y*.8,z*.8); q=n2[...,None]
    lim=c-.8-.12*a+1.6*(n-.5)*2-1.0*np.sin(i*.31)*(i>14)+1.0*(i<9); f=np.clip((z-lim)/.5,0,1); su=np.clip((z-c)/a,0,1)
    col=mescola('#77808a','#2c3540',np.clip(su*1.05+.6*(n2-.5),0,1)); m=(n3>.66)&(z>lim+.8); col[m]*=.74
    col=col*f[...,None]+(lin('#efe9da')*(.84+.24*q))*(1-f[...,None]); parte=np.zeros(on.shape,int)
    for g in range(5): col[(abs(i-(14.4+g*1.45)-.25*(z+1))<.34)&(z>-3.4+.2*g)&(z<2.6)&(r>.6)&on]=lin('#1c242c')
    # cicatrici
    for x0,z0,ln,pe in((24,2.2,5,.5),(25.6,1.9,5,.5),(27.2,1.6,4.6,.5),(10.6,3.0,2.6,-.7),(37,1.2,4,.35)):
        u=(i-x0); m=(abs((z-z0)-pe*u)<.34)&(abs(u)<ln/2)&(ay>.5*b)&on; col[m]=(lin('#c9ced0')*(.85+.2*q))[m]
    o=(i-8.0)**2+(z-1.75)**2; col[(o<1.35)&(r>.45)&on]=lin('#1b2128'); col[(o<.62)&(r>.45)&on]=lin('#040507'); col[((i-7.65)**2+(z-2.15)**2<.14)&(r>.45)&on]=lin('#ffffff')
    col[(abs(i-2.0)<.38)&(abs(z-1.3)<.38)&(ay>.6)&on]=lin('#161c22')
    bocca_(G,on,col,parte,-1.0*S,1.7*S,11.6*S,[(p,v*S) for p,v in TA],[(p,v*S) for p,v in TB],[(p,v*S) for p,v in TC],L,2.15,[6,6,5,4,3,2,1,1],.42,-.75,'#ffffff',1.55)
    def pinna(m,c1,c2,f): on[m]=True; col[m]=mescola(c1,c2,np.clip(f+.35*(n2-.5),0,1))[m]
    k=z-4.6; m=(k>=0)&(k<12)&(i>=19.5+.95*k+.02*k*k)&(i<=32+.35*k-.02*(12-k)*k*.6)&(ay<=np.clip(1.5*(1-k/13),.35,9)); m&=~((i>30+.35*k)&(abs(k-6.5)<.8)); pinna(m,'#57636f','#27313b',k/12)
    k=z-3.2; m=(k>=0)&(k<3)&(i>=40.5+k)&(i<=43.5+k*.8)&(ay<.5); pinna(m,'#57636f','#2e3943',k/3); k=-z-1.2; m=(k>=0)&(k<3.2)&(i>=41+k)&(i<=44+k*.8)&(ay<.5); pinna(m,'#dcd8cc','#b0b3b2',k/3)
    k=(ay-3.8)/.86; zz=-3.0-.45*k; m=(k>=0)&(k<14.5)&(i>=16.5+.72*k+.012*k*k)&(i<=27+.40*k)&(abs(z-zz)<=np.clip(.95-.035*k,.42,2)); pinna(m,'#57636f','#27313b',k/16); parte[m]=np.where(y>0,2,3)[m]; w=m&(z<zz-.1); col[w]=(lin('#dfdccf')*(.9+.2*q))[w]
    k=(ay-1.5)/.8; m=(k>=0)&(k<4)&(i>=33.5+k)&(i<=37.5+k*.6)&(abs(z+3.6+.5*k)<.5); pinna(m,'#d3d2c8','#9aa3a8',k/4)
    k=z-.8; m=(k>=0)&(k<13)&(i>=50.5+.74*k)&(i<=55.8+.46*k)&(ay<.55); pinna(m,'#57636f','#27313b',k/14); k=.8-z; m=(k>=0)&(k<11)&(i>=50.5+.62*k)&(i<=55.6+.28*k)&(ay<.55); pinna(m,'#57636f','#2e3943',k/11)
    return con_denti(*chiudi(G,on,col,parte))+(L/K,)
LMO=66.; MB=-.7 # taglio della bocca del mosasauro
def mosasauro():
    L=LMO; G=griglia(L,15,14); i,y,z=[q*K for q in G]; t=np.clip(i/L,0,1); ay=abs(y)
    TA=[(0,.9),(.015,1.5),(.05,1.9),(.10,2.25),(.15,2.9),(.20,3.3),(.24,2.9),(.33,3.9),(.44,4.3),(.55,3.5),(.67,2.3),(.80,1.5),(.92,1.0),(1,.7)]; TB=[(0,.9),(.015,1.5),(.05,1.9),(.10,2.3),(.15,3.0),(.20,3.4),(.24,2.8),(.33,3.8),(.44,4.2),(.55,3.2),(.67,1.9),(.80,1.05),(.92,.7),(1,.5)]; TC=[(0,-.5),(.05,-.35),(.12,0),(.20,.3),(.26,.25),(.4,0),(.8,.1),(.92,-.1),(1,-.6)]
    a,b,c=curva(t,TA),curva(t,TB),curva(t,TC); r=(ay/b)**2.25+(abs(z-c)/a)**2.25; on=(r<=1)&(i>=0)&(i<=L); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.5,y*1.5,z*1.5); q=n2[...,None]; su=np.clip((z-c)/a,-1,1)
    lim=c-.18*a+.9*(n-.5)*2; f=np.clip((z-lim)/.7,0,1)[...,None]; sq=((np.floor(i/1.3)+np.floor(z/1.3)+np.floor(ay/1.3))%2)[...,None]
    dorso=mescola('#5f9a3d','#23562f',np.clip(.25+.75*su+.5*(n2-.5),0,1))*(.86+.20*sq); fa=(np.sin(i*.62+1.6*(n-.5)*2-.35*z)>.42)&(su>-.05)&(i>13); dorso[fa]=(lin('#153524')*(.8+.5*q))[fa]
    col=dorso*f+(lin('#f0e2a6')*(.82+.26*q))*(1-f); m=(abs(z-lim)<.45)&(i>12); col[m]=(lin('#d9b43c')*(.8+.35*q))[m]; parte=np.zeros(on.shape,int)
    # cresta di scaglie basse, occhio giallo, narici
    k=z-c-a; m=(k>-.6)&(k<.75)&(ay<.5)&(np.floor(i/1.3)%2==0)&(i>14)&(i<58); on[m]=True; col[m]=(lin('#e0a52e')*(.8+.3*q))[m]
    bocca_(G,on,col,parte,MB,.7,12.6,TA,TB,TC,L,1.5,[4,4,3,3,2,1,1],.42,-.75,'#fff7dd',1.35)
    la=(r>.42)&on&(parte==0); o=(i-11.6)**2+(z-1.75)**2; col[(o<1.7)&la]=lin('#12261a'); col[(o<.95)&la]=lin('#ffc928'); col[(abs(i-11.6)<.36)&(abs(z-1.75)<.95)&la]=lin('#0a0805'); col[(abs(i-3.0)<.4)&(abs(z-.75)<.36)&(ay>.5)&la]=lin('#10201a')
    # seconda fila di denti sul palato: due file che pendono verso il basso, rivolte all'indietro
    D=DENTI.pop(); al=int(round(1.35/K)); zi=int(round(MB/K)); X=[]
    for sg in(-1,1):
        for j,x in enumerate(np.arange(6.6,12.0,1.05)):
            for h,w in enumerate((3,3,3,2,2,1,1)):
                for a1 in range(w):
                    for a2 in range(w): X.append((-(x+.10*h+(a1-(w-1)/2)*K*.5)/K,(sg*(.62+.06*j))/K+(a2-(w-1)/2)*.5,zi+al-.75-h*.5))
    X=np.array(X); rr=np.random.default_rng(3); DENTI.append((np.r_[D[0],X],np.r_[D[1],lin('#ffc94a')*rr.uniform(.92,1.04,len(X))[:,None]],np.r_[D[2],np.zeros(len(X),int)])); PAL[0]=len(X)
    def pinna(m,f,c1='#4d8437',c2='#1d4a2a'): on[m]=True; col[m]=mescola(c1,c2,np.clip(f+.4*(n2-.5),0,1))[m]
    for i0,ln,y0,w0,ali in((20.5,11.5,3.2,6.2,True),(37.5,8.5,2.9,5.0,False)):
        k=(ay-y0)/.84; w_=w0*curva(k/ln,[(0,.72),(.3,1.0),(.65,.95),(.88,.62),(1,.25)]); m1=i0+.62*k; zz=-2.0-.50*k; m=(k>=0)&(k<ln)&(i>=m1)&(i<=m1+w_)&(abs(z-zz)<=np.clip(.95-.04*k,.45,2)); pinna(m,k/ln); 
        if ali: parte[m]=np.where(y>0,2,3)[m]
        w=m&(z<zz-.1); col[w]=(lin('#dccb86')*(.85+.25*q))[w]
    k=-z; m=(k>=0)&(k<11.5)&(i>=57.5+.62*k)&(i<=65.5+.50*k-.02*k*k)&(ay<.55); pinna(m,k/12); k=z; m=(k>=0)&(k<7)&(i>=55.5+1.15*k)&(i<=61.5+.72*k)&(ay<.5); pinna(m,k/8)
    return con_denti(*chiudi(G,on,col,parte))+(L/K,)
PAL=[0]
def _guscio(on):
    p=np.pad(on,1); return on&~(p[2:,1:-1,1:-1]&p[:-2,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,:-2,1:-1]&p[1:-1,1:-1,2:]&p[1:-1,1:-1,:-2])
def autobus(v=.10):
    X,Y,Z=np.meshgrid(np.arange(-34,35)*v,np.arange(-9,10)*v,np.arange(-12,13)*v,indexing='ij'); on=(abs(X)<3.15)&(abs(Y)<.82)&(Z>-.75)&(Z<1.02); on&=~((abs(X)>3.0)&(Z>.85)); on&=~((abs(Y)>.72)&(Z>.95)); on|=(X>=3.15)&(X<3.45)&(abs(Y)<.82)&(Z>-.75)&(Z<-.05)
    ru=np.zeros(on.shape,bool)
    for x in(-2.1,2.1): R=np.hypot(X-x,Z+.78); ru|=(R<.44)&(abs(Y)<.86)&(abs(Y)>.5); on&=~((R<.50)&(abs(Y)>.5))
    on|=ru; C=np.tile(lin('#ffb81c'),(*X.shape,1)); C[(abs(Z+.12)<.06)|(abs(Z+.42)<.06)]=lin('#1b1b1f'); fi=(Z>.18)&(Z<.72)&(abs(Y)>.7)&((np.floor((X+3.05)/.10)%7)<5.5)&(abs(X)<2.95); C[fi]=lin('#bfeaff'); pa=(X>2.95)&(Z>.12)&(Z<.78)&(abs(Y)<.68); C[pa]=lin('#bfeaff'); C[Z>.95]=lin('#ffe08a'); C[(X>3.35)&(abs(abs(Y)-.6)<.12)&(abs(Z+.4)<.12)]=lin('#fffbe0'); C[ru]=lin('#17181c'); R=np.minimum(np.hypot(X-2.1,Z+.78),np.hypot(X+2.1,Z+.78)); C[ru&(R<.17)]=lin('#c9ccd2')
    m=_guscio(on); r=np.random.default_rng(6); return np.stack([X[m],Y[m],Z[m]],1),np.clip(C[m]*r.uniform(.90,1.05,m.sum())[:,None],0,1),v
def dente(v=.045):
    """dente di megalodonte: triangolo largo con radice scura, alto 2 unita'"""
    X,Y,Z=np.meshgrid(np.arange(-20,21)*v,np.arange(-7,8)*v,np.arange(-24,25)*v,indexing='ij'); u=np.clip((Z+1.02)/1.45,0,1); w=.03+.74*u**.86; w=np.where(abs(np.sin(Z*28))>.8,w-.03,w); co=(Z>-1.02)&(Z<=.43+.16*(X/.75)**2)&(abs(X)<w)&(abs(Y)<(.05+.20*u)*np.sqrt(np.clip(1-(X/(w+1e-6))**2*.8,0,1))); ra=(Z>.38)&(Z<1.02-.42*np.clip(1-abs(X)/.42,0,1))&(abs(X)<.78-.10*(Z-.4))&(abs(Y)<.27*np.sqrt(np.clip(1-(X/.9)**2*.6,0,1))); on=co|ra; C=np.tile(lin('#f4efe2'),(*X.shape,1)); n=rumore(X*3+9,Y*3,Z*3)[...,None]; C=C*(.80+.32*n); C[ra&~co]=(lin('#8a6a4a')*(.7+.7*n))[ra&~co]; m=_guscio(on); return np.stack([X[m],Y[m],Z[m]],1),np.clip(C[m],0,1),v
def mano(v=.045):
    """mano aperta a cubetti, stessa altezza del dente"""
    X,Y,Z=np.meshgrid(np.arange(-24,25)*v,np.arange(-5,6)*v,np.arange(-30,25)*v,indexing='ij'); on=(abs(X)<.42)&(Z>-.95)&(Z<-.05)&(abs(Y)<.15)
    for x,zt in((-.33,.66),(-.11,.92),(.11,.98),(.33,.82)): on|=(abs(X-x)<.092)&(Z>=-.1)&(Z<zt)&(abs(Y)<.10)
    th=(X-.42)*.72-(Z+.62)*-.0; on|=(abs((Z+.60)-(X-.38)*.95)<.14)&(X>.34)&(X<.80)&(abs(Y)<.10); on|=(abs(X)<.29)&(Z<=-.95)&(Z>-1.30)&(abs(Y)<.14); n=rumore(X*4+3,Y*4,Z*4)[...,None]; C=lin('#e8a878')*(.86+.24*n); C[(Z<=-1.12)]=lin('#2f6fd0'); C[(abs(Z+.42)<.03)&(Y<-.1)]*=.8; m=_guscio(on); return np.stack([X[m],Y[m],Z[m]],1),np.clip(C[m],0,1),v
def ossa(v=.075):
    """gabbia toracica di balena sulla sabbia, con i segni dei morsi sulle coste davanti"""
    P=[];C=[]; r=np.random.default_rng(12)
    for j in range(7):
        x0=-3.3+j*1.1; R=1.75-.10*abs(j-3)
        for sg in(-1,1):
            for a in np.arange(-.25,2.05,.030):
                cx,cy,cz=x0+.25*math.sin(a),sg*R*math.cos(a-.35),R*1.15*math.sin(a-.05)-.1; th=.17*(1-.35*max(0,a-1.2))
                for b in np.arange(-th,th+.01,v):
                    for e in np.arange(-th*.8,th*.8+.01,v): P.append((cx+b,cy+e*math.cos(a),cz+e*math.sin(a)*sg)); C.append((a,j,sg))
    for j in range(11):
        x0=-4.1+j*.8
        for b in np.arange(-.27,.28,v):
            for e in np.arange(-.30,.31,v):
                for h in np.arange(-.30,.31,v):
                    if e*e+h*h<.092: P.append((x0+b,e,h-.15)); C.append((9,j,0))
    P=np.array(P); I=np.array(C,float); q=np.round(P/v).astype(int); _,ix=np.unique(q,axis=0,return_index=True); P=q[ix]*v; I=I[ix]; n=rumore(P[:,0]*3+20,P[:,1]*3+20,P[:,2]*3+20)[:,None]; c=lin('#e9dfc4')*(.62+.55*n); c*=np.where(P[:,2:3]<.1,.72,1)
    # solchi: file oblique scure sulle coste del lato della camera
    gr=np.zeros(len(P),bool)
    for z0 in(.95,1.17,1.39,1.61): gr|=(I[:,2]==-1)&(I[:,1]>=2)&(I[:,1]<=4)&(abs(P[:,2]-z0-.16*np.sin(P[:,0]*5))<.055)
    c[gr]=lin('#2e261f')*(.8+.5*n[gr]); return P,np.clip(c,0,1),v,gr
