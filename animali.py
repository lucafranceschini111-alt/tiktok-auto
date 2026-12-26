"""Squalo e orca disegnati a cubetti (1 cubetto = 0.1 m). Muso verso +x."""
import numpy as np
V=.065
def lin(h): c=np.array([int(h[i:i+2],16) for i in(1,3,5)])/255; return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def curva(t,P): P=np.array(P); return np.interp(t,P[:,0],P[:,1])
class Corpo:
    def __init__(s): s.v={}
    def metti(s,x,y,z,c,parte=0): s.v[(int(x),int(y),int(z))]=(c,parte)
K=V/.1  # lato del cubetto nelle vecchie unità (0.1 m)
_r=np.random.default_rng(9); _N=_r.random((24,24,24))
def rumore(a,b,c):
    a,b,c=[np.asarray(q,float) for q in np.broadcast_arrays(a,b,c)]; o=0
    i,j,k=[np.floor(q).astype(int) for q in(a,b,c)]; f=[q-np.floor(q) for q in(a,b,c)]; f=[q*q*(3-2*q) for q in f]
    for x in(0,1):
        for y in(0,1):
            for z in(0,1): o=o+_N[(i+x)%24,(j+y)%24,(k+z)%24]*(f[0] if x else 1-f[0])*(f[1] if y else 1-f[1])*(f[2] if z else 1-f[2])
    return o
def griglia(L,Y,Z):
    i=np.arange(-2,(L+16)/K); y=np.arange(-int(Y/K),int(Y/K)+1); z=np.arange(-int(Z/K),int(Z/K)+1); return np.meshgrid(i,y,z,indexing='ij')
def mescola(a,b,f): return lin(a)*(1-f[...,None])+lin(b)*f[...,None]
def chiudi(G,on,col,parte):
    """visibili soltanto; muso verso +x, unità cubetti, origine al muso"""
    p=np.pad(np.where(on,parte+1,0),1); c=p[1:-1,1:-1,1:-1]; vis=np.zeros(on.shape,bool)
    for ax in range(3):
        for sh in(-1,1):
            n=np.roll(p,sh,ax)[1:-1,1:-1,1:-1]; vis|=(n==0)|((n!=c)&((n==2)|(c==2)))
    m=on&vis; I,Yy,Zz=[q[m] for q in G]; return np.c_[-I,Yy,Zz].astype(float),np.clip(col[m],0,1),parte[m]
def er(m): # assottiglia di un cubetto nel piano orizzontale
    p=np.pad(m,1); return m&p[2:,1:-1,1:-1]&p[:-2,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,:-2,1:-1]
DENTI=[]
def con_denti(P,c,p):
    D=DENTI.pop(); return np.r_[P,D[0]],np.r_[c,D[1]],np.r_[p,D[2]],np.r_[np.ones(len(P)),np.full(len(D[0]),.5)]
def bocca_(G,on,col,parte,zb,i0,i1,a,b,c,L,passo,righe,sopra,sotto,cs,alto=1.15):
    """cavità rossa, labbro, e denti a triangolo fatti con cubetti grandi la metà"""
    i,y,z=[q*K for q in G]; zi=int(round(zb/K)); dz=G[2]-zi; zona=on&(i>=i0)&(i<=i1); al=int(round(alto/K)); e1=er(zona); e2=er(e1); dentro=zona&(dz>=-al)&(dz<al)
    on[dentro&e2]=False; m=zona&e1&(dz>=-al-2)&(dz<=al+1); col[m]=lin('#a32c3a'); m=on&(i>i1)&(i<=i1+3*K)&(abs(dz)<=al+1)&er(er(on)); col[m]=lin('#7a1c28'); col[zona&~e1&(dz==0)]=lin('#1b1518'); m=zona&(dz<0); parte[m]=1
    I=np.arange(i0,i1+.01,.05); tt=I/L; Y=curva(tt,b)*np.clip(1-(abs(zb-curva(tt,c))/curva(tt,a))**2.2,0,1)**(1/2.2); sx=np.c_[I,Y][::-1]; fr=np.linspace(Y[0],-Y[0],40); C=np.concatenate([sx,np.c_[np.full(40,i0),fr],np.c_[I,-Y]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; n=int((s[-1]-1)/passo); D=[]
    for su in(1,0):
        for j in range(n+su):
            q=s[-1]/2+(j-(n+su-1)/2)*passo; p=np.array([np.interp(q,s,C[:,k]) for k in(0,1)]); g=np.array([np.interp(q+.4,s,C[:,k])-np.interp(q-.4,s,C[:,k]) for k in(0,1)]); g/=np.linalg.norm(g)+1e-9; nn=np.array([g[1],-g[0]]); p[0]=p[0] if su else max(p[0],i0+1.4); nn=nn*np.sign(nn@(p-np.array([i1,0]))+1e-9); f=1-.45*abs(q/s[-1]*2-1)**2
            for r_,w in enumerate(righe):
                if r_>=len(righe)*f+.5: continue
                for k in range(w):
                    u=(k-(w-1)/2)*K*.5; pp=p+g*u+nn*(sopra if su else sotto); D.append([-pp[0]/K,pp[1]/K,(zi-.25-r_*.5 if su else zi-1.25+r_*.5),0 if su else 1])
    D=np.array(D); r=np.random.default_rng(1); DENTI.append((D[:,:3],lin(cs)*r.uniform(.9,1.04,len(D))[:,None],D[:,3].astype(int)))
def squalo():
    L=54; G=griglia(L,19,16); i,y,z=[q*K for q in G]; t=np.clip(i/L,0,1); ay=abs(y)
    TA=[(0,.35),(.03,1.3),(.07,2.4),(.12,3.6),(.24,5.4),(.38,6.0),(.52,5.3),(.68,3.6),(.82,1.9),(.93,1.1),(1,.9)]; a=curva(t,TA); TB=[(0,.3),(.03,1.3),(.07,2.3),(.12,3.2),(.24,4.5),(.38,4.9),(.52,4.1),(.68,2.6),(.82,1.4),(.93,1.1),(1,.5)]; b=curva(t,TB); TC=[(0,1.5),(.1,.7),(.3,0),(.7,.3),(1,.6)]; c=curva(t,TC)
    r=(ay/b)**2.15+(abs(z-c)/a)**2.15; on=(r<=1)&(i>=0)&(i<=L); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.3,y*1.3,z*1.3)
    lim=c-1.0-.12*a+1.6*(n-.5)*2-1.0*np.sin(i*.33)*(i>14)+1.3*(i<9); f=np.clip((z-lim)/.5,0,1); su=np.clip((z-c)/a,0,1)
    col=mescola('#7d93a6','#3f5465',np.clip(su*.95+.5*(n2-.5),0,1)); col=col*(1-(1-f[...,None]))+ (lin('#eef1f0')*(.86+.22*n2[...,None]))*(1-f[...,None])
    parte=np.zeros(on.shape,int)
    # bocca: denti a triangolo su sopra e sotto, vuoto dentro, mandibola che si apre
    BOCCA=lambda:bocca_(G,on,col,parte,-1.0,2.0,11.6,TA,TB,TC,L,1.75,[5,5,3,3,1,1],.42,-.75,'#ffffff')
    for q in range(5): col[(abs(i-(14.2+q*1.45)-.25*(z+1))<.36)&(z>-3.2+.2*q)&(z<2.6)&(r>.6)&on]=lin('#26333f')
    o=(i-8.2)**2+(z-1.75)**2; col[(o<1.0)&(r>.45)&on]=lin('#06080b'); col[((i-7.8)**2+(z-2.2)**2<.16)&(r>.45)&on]=lin('#ffffff')
    col[(abs(i-2.2)<.4)&(abs(z-1.5)<.4)&(ay>.6)&on]=lin('#1d2830'); BOCCA()
    def pinna(m,c1,c2,f): on[m]=True; col[m]=mescola(c1,c2,np.clip(f+.35*(n2-.5),0,1))[m]
    k=z-4.6; m=(k>=0)&(k<12)&(i>=20+.95*k+.02*k*k)&(i<=31.5+.35*k-.02*(12-k)*k*.6)&(ay<=np.clip(1.5*(1-k/13),.35,9)); pinna(m,'#5f7587','#33444f',k/12)
    k=z-3.2; m=(k>=0)&(k<3)&(i>=40.5+k)&(i<=43.5+k*.8)&(ay<.5); pinna(m,'#5f7587','#3a4c59',k/3); k=-z-1.2; m=(k>=0)&(k<3.2)&(i>=41+k)&(i<=44+k*.8)&(ay<.5); pinna(m,'#dfe4e4','#b9c3c6',k/3)
    k=(ay-3.6)/.86; zz=-3.0-.45*k; m=(k>=0)&(k<16)&(i>=16.5+.72*k+.012*k*k)&(i<=26+.42*k)&(abs(z-zz)<=np.clip(.95-.035*k,.42,2)); pinna(m,'#5d7284','#2f3f4b',k/16); parte[m]=np.where(y>0,2,3)[m]; w=m&(z<zz-.1); col[w]=(lin('#dfe5e6')*(.9+.2*n2[...,None]))[w]
    k=(ay-1.5)/.8; m=(k>=0)&(k<4)&(i>=33.5+k)&(i<=37.5+k*.6)&(abs(z+3.6+.5*k)<.5); pinna(m,'#d5dcde','#9fadb5',k/4)
    k=z-.8; m=(k>=0)&(k<14)&(i>=50.5+.74*k)&(i<=55.8+.46*k-.0*k)&(ay<.55); pinna(m,'#5f7587','#33444f',k/14); k=.8-z; m=(k>=0)&(k<11)&(i>=50.5+.62*k)&(i<=55.6+.28*k)&(ay<.55); pinna(m,'#5f7587','#3a4b57',k/11)
    return con_denti(*chiudi(G,on,col,parte))+(L/K,)
def orca():
    L=76; G=griglia(L,21,27); i,y,z=[q*K for q in G]; t=np.clip(i/L,0,1); ay=abs(y)
    TA=[(0,1.2),(.02,2.6),(.05,3.9),(.09,5.2),(.16,6.8),(.28,8.3),(.42,8.7),(.56,7.5),(.7,5.1),(.83,2.9),(.93,1.6),(1,1.0)]; a=curva(t,TA); TB=[(0,1.4),(.02,2.7),(.05,3.8),(.09,4.9),(.16,6.3),(.28,7.6),(.42,7.8),(.56,6.4),(.7,4.1),(.83,2.2),(.93,1.4),(1,1.6)]; b=curva(t,TB); TC=[(0,-.9),(.05,-.35),(.1,.05),(.3,.3),(.7,.7),(1,1.2)]; c=curva(t,TC)
    r=(ay/b)**2.2+(abs(z-c)/a)**2.2; on=(r<=1)&(i>=0)&(i<=L); n=rumore(i*.35,y*.35,z*.35); n2=rumore(i*1.3,y*1.3,z*1.3); q=n2[...,None]
    col=lin('#11141a')*(.75+.9*q)+lin('#2b3340')*np.clip((z-c)/a,0,1)[...,None]*.5; B=lin('#f2f4f2')*(.88+.2*q)
    p=c-a*curva(t,[(0,.0),(.08,.05),(.17,.34),(.26,.70),(.42,.80),(.6,.62),(.78,.80),(.84,1.3),(1,1.3)])
    bianco=(z<p+.4*(n-.5))&(ay<b*curva(t,[(0,2),(.17,1.3),(.27,.72),(.45,.55),(.62,.8),(1,1)]))
    fi=((i-49)/7.5); bianco|=(abs(fi)<1)&(z>c-a*.75)&(z<c-a*.72+(fi+1)*3.0)&(z<c+a*.22)&(ay>b*.35)
    d=((i-15.2)*.985+(z-c-2.7)*.17); e=((z-c-2.7)*.985-(i-15.2)*-.13); bianco|=((d/5.3)**2+(e/1.85)**2<1)&(ay>b*.45)
    col[bianco]=B[bianco]; s=(t>.49)&(t<.63)&(z>c+a*(.5+.25*abs(t-.55)/.07))&(ay>.6); col[s]=(lin('#79848f')*(.8+.35*q))[s]
    parte=np.zeros(on.shape,int); 
    o=(i-10.4)**2+(z-.2)**2; col[(o<.75)&(r>.5)&on]=lin('#2c3a52'); col[(o<.3)&(r>.5)&on]=lin('#05070a'); col[((i-10.0)**2+(z-.65)**2<.12)&(r>.5)&on]=lin('#ffffff')
    bocca_(G,on,col,parte,-2.0,1.0,14.0,TA,TB,TC,L,1.7,[3,3,3,1],-.35,-.75,'#fffbe8')
    def pinna(m,f): on[m]=True; col[m]=(lin('#0f1218')*(.75+.9*q)+lin('#2c3441')*np.clip(f,0,1)[...,None]*.35)[m]
    k=z-7.6; m=(k>=0)&(k<18)&(i>=29.5+.42*k+.006*k*k)&(i<=41.5+.0*k-.012*k*(18-k)*1.2)&(ay<=np.clip(1.5*(1-k/19),.35,9)); pinna(m,k/18)
    k=(ay-5.2)/.82; w=curva(k,[(0,6),(2,8.5),(5,10.5),(9,11),(12,9),(14.5,5.5),(16,2.5)]); m1=19.5+.55*k; zz=-4.8-.62*k; m=(k>=0)&(k<16)&(i>=m1-w*.12)&(i<=m1+w*.88)&(abs(z-zz)<=np.clip(1.1-.04*k,.5,2)); pinna(m,k/16); parte[m]=np.where(y>0,2,3)[m]
    k=ay-.3; m=(k>=0)&(k<15)&(i>=71+.56*k+.008*k*k)&(i<=81.5+.12*k-.35*np.clip(3-k,0,9))&(abs(z-1.2)<=np.clip(.9-.03*k,.4,1)); pinna(m,k/15); w=m&(z<1.0)&(i>73+.6*k)&(i<79+.1*k)&(k<12); col[w]=B[w]
    return con_denti(*chiudi(G,on,col,parte))+(L/K,)
def pesce(c1='#ff8a1e',c2='#ffffff'):
    C=Corpo()
    for x in range(7):
        h=[0,1,2,2,2,1,0][x]
        for z in range(-h,h+1): C.metti(x+2,0,z,c2 if x in(2,5) else c1)
    for z in(-1,0,1): C.metti(1,0,z,c1); C.metti(0,0,z*2,c1)
    C.metti(7,0,1,'#101010'); return C,9
# cubo smussato
def _cubo(b=.09):
    Vv=[];F=[];h=.5;q=h-b; S=[(a,c,d) for a in(-1,1) for c in(-1,1) for d in(-1,1)]; ix={}
    for s in S:
        for ax in range(3): ix[(s,ax)]=len(Vv); Vv.append([s[k]*(h if k==ax else q) for k in range(3)])
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]
        for sg in(-1,1):
            c=[]
            for u,w in((-1,-1),(1,-1),(1,1),(-1,1)): s=[0,0,0]; s[ax]=sg; s[o[0]]=u; s[o[1]]=w; c.append(ix[(tuple(s),ax)])
            F.append(c)
    for ax in range(3):
        o=[k for k in range(3) if k!=ax]
        for u in(-1,1):
            for w in(-1,1):
                a=[0,0,0]; a[o[0]]=u; a[o[1]]=w; p=a.copy(); p[ax]=-1; r=a.copy(); r[ax]=1; p,r=tuple(p),tuple(r); F.append([ix[(p,o[0])],ix[(r,o[0])],ix[(r,o[1])],ix[(p,o[1])]])
    for s in S: F.append([ix[(s,0)],ix[(s,1)],ix[(s,2)]])
    Vv=np.array(Vv); G=[]
    for f in F:
        n=np.cross(Vv[f[1]]-Vv[f[0]],Vv[f[2]]-Vv[f[0]]); G.append(f if n@Vv[f].mean(0)>0 else f[::-1])
    return Vv,G
CV,CF=_cubo()
def pesce_punti():
    C,_=pesce(); K_=C.v; return np.array([k for k in K_],float)-[4,0,0],np.array([lin(v[0]) for v in K_.values()])
