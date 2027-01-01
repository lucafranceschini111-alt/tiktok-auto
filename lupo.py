"""Iena maculata; derivata dai felini: a cubetti con scheletro. Muso verso +x, terra a z=0, metri."""
import numpy as np, math
from animali import rumore, lin, CV, CF
VB,VT,VD=.031,.0165,.011   # cubetto del corpo, della testa, dei denti
A=lambda *a:np.array(a,float)
def ry(t): c,s=math.cos(t),math.sin(t); return np.array([[c,0,-s],[0,1,0],[s,0,c]])   # + alza il muso
def rz(t): c,s=math.cos(t),math.sin(t); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rx(t): c,s=math.cos(t),math.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
# ossa: nome -> (padre, giunto, fine)
OS={'bacino':(None,A(-.62,0,.90),A(-.30,0,.92)),'addome':('bacino',A(-.30,0,.92),A(.10,0,.92)),'torace':('addome',A(.10,0,.92),A(.60,0,.98)),'collo':('torace',A(.60,0,1.0),A(.90,0,1.17)),'testa':('collo',A(.90,0,1.17),A(1.25,0,1.17)),'mandibola':('testa',A(.985,0,1.115),A(1.22,0,1.08)),
 'coda1':('bacino',A(-.80,0,.98),A(-1.05,0,.86)),'coda2':('coda1',A(-1.05,0,.86),A(-1.27,0,.68)),'coda3':('coda2',A(-1.27,0,.68),A(-1.45,0,.55)),'coda4':('coda3',A(-1.45,0,.55),A(-1.68,0,.52))}
for s,sg in(('s',1),('d',-1)):
    OS['omero'+s]=('torace',A(.48,sg*.155,.84),A(.40,sg*.165,.55)); OS['avam'+s]=('omero'+s,A(.40,sg*.165,.55),A(.46,sg*.165,.20)); OS['mano'+s]=('avam'+s,A(.46,sg*.165,.20),A(.54,sg*.165,.045))
    OS['femore'+s]=('bacino',A(-.60,sg*.135,.84),A(-.47,sg*.155,.52)); OS['tibia'+s]=('femore'+s,A(-.47,sg*.155,.52),A(-.74,sg*.155,.30)); OS['piede'+s]=('tibia'+s,A(-.74,sg*.155,.30),A(-.60,sg*.155,.045))
PT=A(.93,0,1.17); KT=1.16; OS['mandibola']=(OS['mandibola'][0],(OS['mandibola'][1]-PT)*KT+PT,(OS['mandibola'][2]-PT)*KT+PT)
def storta(P):
    P=np.array(P,float); x,z=P[...,0],P[...,2]; u=np.clip((x+.62)/1.07,0,1); d=(-.02+.03*u)*np.clip((z-.04)/.72,0,1)+.055*np.clip((x-.58)/.30,0,1)*np.clip((z-.7)/.3,0,1); P[...,2]=z+d; return P
OS0=dict(OS); OS={n:(p,storta(a),storta(b)) for n,(p,a,b) in OS0.items()}; PT0=PT; DT=storta(PT)-PT
OS['testa']=('collo',PT0+DT,A(1.25,0,1.17)+DT); OS['mandibola']=('testa',OS0['mandibola'][1]+DT,OS0['mandibola'][2]+DT)
NO=list(OS); IX={n:i for i,n in enumerate(NO)}
def seg(P,a,b):
    d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1),t
def ell(P,c,r): return np.sqrt((((P-np.array(c))/np.array(r))**2).sum(-1))
def griglia(lo,hi,V): g=[np.arange(math.floor(l/V),math.ceil(h/V)+1)*V+V*.5*(k!=1) for k,(l,h) in enumerate(zip(lo,hi))]; return np.stack(np.meshgrid(*g,indexing='ij'),-1)
def pelle(on):
    p=np.pad(on,1); k=p.copy()
    for ax in range(3): k&=np.roll(p,1,ax)&np.roll(p,-1,ax)
    return on&~k[1:-1,1:-1,1:-1]
def celle(u,v,q,seme=0.):
    """distanza dal centro della macchia piu vicina (griglia a nido d'ape mossa) e numero della macchia"""
    D=np.full(u.shape,9.); I=np.zeros(u.shape); j0=np.floor(v/(q*.87))
    for dj in(-1,0,1):
        j=j0+dj; off=(j%2)*.5; i0=np.floor(u/q-off)
        for di in(-1,0,1,2):
            i=i0+di; h1=np.modf(abs(np.sin(i*127.1+j*311.7+seme)*43758.5))[0]; h2=np.modf(abs(np.sin(i*269.5+j*183.3+seme)*43758.5))[0]; d=np.hypot(u-(i+off+.5+(h1-.5)*.34)*q,v-(j+.5+(h2-.5)*.34)*q*.87); m=d<D; D=np.where(m,d,D); I=np.where(m,h1,I)
    return D,I
def felino(tipo):
    tigre=tipo=='tigre'; giag=tipo=='giag'; smi=False; ien=True
    L=[]; add=lambda P,c,parte,V:L.append((P,np.clip(c,0,1),np.full(len(P),parte),np.full(len(P),V)))
    n_=lambda P,f,o=0:rumore(P[...,0]*f+o+20,P[...,1]*f+o+20,P[...,2]*f+o+20)
    m=.98; mf=.98
    # --- corpo ---
    P=griglia((-1.8,-.34,-.0),(1.0,.34,1.42),VB); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)  # 0 tronco 1 coda 2.. zampe
    def metti(f,p):
        nonlocal F
        q=f<F; parte[q&(f<1.02)]=p; F=np.minimum(F,f)
    c0=lambda a,b,ra,rb,sy=1.: (lambda D:D[0]/(ra+(rb-ra)*D[1]))(seg(P*[1,1/sy,1],a*[1,1/sy,1],b*[1,1/sy,1]))
    metti(c0(A(-.62,0,.88),A(-.15,0,.865),.215*m,.205*m,.82),0); metti(c0(A(-.15,0,.865),A(.46,0,.875),.205*m,.262*m,.84),0); metti(c0(A(.42,0,.92),A(.88,0,1.15),.225*m,.155*m,.88),0)
    for s,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; b=A(0,sg,0); o=lambda n:OS0[n+s]
        metti(c0(A(.44,sg*.13,.86),o('omero')[2],.165*m*mf,.092*m*mf,.72),k); metti(c0(o('avam')[1],o('avam')[2],.09*m*mf,.058*m*mf,.9),k); metti(c0(A(.46,sg*.165,.20),A(.50,sg*.165,.07),.060*m,.066*m),k); metti(ell(P,(.545,sg*.165,.05),(.105*m,.082*m,.062)),k)
        metti(c0(A(-.62,sg*.12,.84),o('femore')[2],.195*m,.10*m,.66),k+6); metti(c0(o('tibia')[1],o('tibia')[2],.10*m,.054*m,.85),k+6); metti(c0(A(-.74,sg*.155,.30),A(-.63,sg*.155,.07),.052*m,.056*m),k+6); metti(ell(P,(-.585,sg*.155,.05),(.105*m,.078*m,.06)),k+6)
    metti(c0(A(-.74,0,.97),A(-1.02,0,.82),.062,.098),1); metti(c0(A(-1.02,0,.82),A(-1.46,0,.56),.102,.046),1)
    metti(c0(A(.50,0,1.00),A(.90,0,1.16),.232*m,.176*m,.95),0); metti(ell(P,(.50,0,.90),(.24,.205,.25)),0)
    if tipo=='leone': metti(ell(P,(-1.67,0,.52),(.12,.062,.07)),1)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,5,3)
    if tigre:
        col=lin('#e8791b')*(.82+.3*nf[...,None])+ (lin('#b04a0c')-lin('#e8791b'))*np.clip((z-.95)/.25,0,1)[...,None]*.7
        pancia=(z<.735+.03*(ng-.5)*4+.10*(abs(x+.1)>.6))&(parte==0)&(x<.55); pancia|=(parte==0)&(x>.45)&(z<.80)&(ay<.13); gi=(parte>1)&(ay<.135)&(z<.72)&(z>.1); pancia|=gi; pancia|=(parte>1)&(z<.075)
        col[pancia]=(lin('#fbf3e2')*(.88+.18*nf[...,None]))[pancia]
        w=ng*2.6+n_(P,2.2,9)*2.2; st=np.sin(x*34+w*2.1+np.sin(z*9+x*3)*.9); lim=.50+.35*np.clip((.80-z)/.12,0,1)-.10*np.clip((z-.95)/.2,0,1); S=(parte==0)&(st>lim)&(z>.70)
        S|=(parte>1)&(z>.14)&(np.sin(z*46+w*2.4+x*8)>.52)&(ay>.10); S|=(parte==1)&(np.sin(np.linalg.norm(P-A(-.8,0,.98),axis=-1)*38)>.25)|((parte==1)&(x<-1.62)); S|=(parte==0)&(ay<.035)&(z>1.0)&(x<.5)
        col[S]=(lin('#17110d')*(.8+.8*nf[...,None]))[S]
    elif giag:
        col=lin('#dc9a3a')*(.84+.28*nf[...,None])+(lin('#b9742a')-lin('#dc9a3a'))*np.clip((z-.93)/.25,0,1)[...,None]*.6
        pancia=((z<.725+.10*(ng-.5))&(parte==0)&(x<.5))|((parte==0)&(x>.42)&(z<.80)&(ay<.14))|((parte>1)&(ay<.13)&(z<.72)&(z>.1)); col[pancia]=(lin('#fbf0da')*(.88+.18*nf[...,None]))[pancia]
        NN=lin('#1a120c')*(.8+.8*nf[...,None]); an_=np.arctan2(y,z-.88); D,I=celle(x*1.0,an_*.235,.150,3.); tr=parte==0; rot=tr&~pancia&(x<.70)
        dentro=rot&(D<.056); col[dentro]=(lin('#a8621f')*(.85+.3*nf[...,None]))[dentro]; ang_=np.modf(abs(np.sin((x*31+an_*7))*9))[0]; an2=rot&(D>.036)&(D<.064)&~((ang_>.80)&(I>.3)); col[an2]=NN[an2]; pt=rot&(D<.014)&(I>.35); col[pt]=NN[pt]
        S=tr&~rot&(D<.034); D2,_=celle(z,np.arctan2(ay-.16,x-np.where(x>0,.46,-.60))*.10,.098,8.); S|=(parte>1)&(D2<.027)&(z>.07); q_=(parte>1)&(z>.55)&(D<.062)&(D>.034); S|=q_; S|=(parte==1)&((np.sin(np.linalg.norm(P-A(-.8,0,.98),axis=-1)*36)>.35)|(x<-1.60)); S|=tr&(ay<.03)&(z>1.0)&(np.sin(x*42)>-.2); col[S]=NN[S]
    elif ien:
        nf2=n_(P,9,11); hh=np.clip((z-.74)/.30+.35*(nf-.5)+.45*(ng-.5),0,1)[...,None]; q_=(parte>1)[...,None]; col=(lin('#a9a7a2')*(1-hh)+lin('#4f535c')*hh)*(.74+.46*nf[...,None])*(.88+.24*nf2[...,None]); cz=(lin('#cfc4b0')*(.80+.34*nf[...,None])); kz=np.clip((.62-z)/.22,0,1)[...,None]*q_*.85; col=col*(1-kz)+cz*kz
        pa_=((parte==0)&(z<.745+.05*(ng-.5)))|((parte>1)&(ay<.125)&(z<.72)&(z>.1))|((parte==0)&(x>.50)&(z<.98)&(ay<.13)); col[pa_]=(lin('#e9e2d2')*(.80+.30*nf[...,None]))[pa_]
        S=(parte==0)&(ay<.07+.05*nf)&(z>.95)&(x<.80); col[S]=(lin('#34373f')*(.75+.7*nf[...,None]))[S]; S=(parte==1); col[S]=((lin('#8f8e8c')*np.clip((x[...,None]+1.42)/.30,0,1)+lin('#26272c')*(1-np.clip((x[...,None]+1.42)/.30,0,1)))*(.75+.5*nf[...,None]))[S]
    elif smi:
        col=lin('#b08a5e')*(.80+.34*nf[...,None])+(lin('#6b4a30')-lin('#b08a5e'))*np.clip((z-.88)/.28,0,1)[...,None]*.85
        pancia=((z<.725+.10*(ng-.5))&(parte==0)&(x<.5))|((parte==0)&(x>.42)&(z<.82)&(ay<.15))|((parte>1)&(ay<.13)&(z<.72)&(z>.1)); col[pancia]=(lin('#f1e2c6')*(.86+.2*nf[...,None]))[pancia]
        an_=np.arctan2(y,z-.88); D,I=celle(x*1.0,an_*.235,.135,3.); S=(parte==0)&~pancia&(D<.040)&(x<.62); D2,_=celle(z,np.arctan2(ay-.16,x-np.where(x>0,.46,-.60))*.10,.098,8.); S|=(parte>1)&(z>.12)&(D2<.026)&(ay>.12); col[S]=col[S]*.52; S=(parte>1)&(z>.20)&(np.sin(z*40+x*7)>.80)&(ay>.12); col[S]*=.62; S=(parte==0)&(ay<.04)&(z>1.02); col[S]*=.55; S=(parte==1)&(x<-.95); col[S]=lin('#2a1a10')
    else:
        col=lin('#c98a3c')*(.82+.30*nf[...,None])+(lin('#9a6427')-lin('#c98a3c'))*np.clip((z-.95)/.25,0,1)[...,None]*.7; b=np.clip((.76-z)/.12,0,1)[...,None]*(parte==0)[...,None]; b=np.maximum(b,((parte>1)&(ay<.13)&(z<.7))[...,None]*.6); col=col*(1-b)+lin('#ecd09c')*(.88+.2*nf[...,None])*b
        t=(parte==1)&(ell(P,(-1.68,0,.52),(.14,.08,.08))<1.05); col[t]=(lin('#4a2a12')*(.7+.8*nf[...,None]))[t]; 
    for cx in(.545,-.585): # dita
        q=(z<.09)&(abs(x-cx)<.11)&(x>cx+.035)&(abs((ay-(.165 if cx>0 else .155)))%.042<.012)&(parte>1); col[q]*=.45
    k=pelle(on); k2=on&~k; k2=pelle(k2)&(z>.55)&(abs(x-.05)>.22)&(parte!=1); gr=(z>.5)&(abs(x-.05)>.28)&(parte!=1); kk=k|k2; add(P[kk],col[kk],0,VB); L[-1]=(L[-1][0],L[-1][1],parte[kk],np.where(gr[kk],VB*1.16,VB))
    # --- criniera / collare ---
    if tipo=='leone':
        P=griglia((.36,-.46,.56),(1.14,.46,1.66),VB); nf=n_(P,24); ng=n_(P,9,5); x,y,z=P[...,0],P[...,1],P[...,2]
        r1=ell(P,(.86,0,1.15),(.255,.345,.385)); r2=ell(P,(.68,0,.98),(.30,.30,.37)); r3=ell(P,(.60,0,1.12),(.30,.20,.22)); r=np.minimum(np.minimum(r1,r2),r3)-.30*(nf-.5)-.42*(ng-.5); on=(r<1)&~((ell(P,(1.10,0,1.19),(.24,.168,.185))<1))
        c=np.clip((ell(P,(1.06,0,1.18),(.30,.30,.32))-.55)*1.25,0,1)[...,None]; col=lin('#c67a22')*(1-c)+lin('#4a260f')*c; col=col*(.62+.85*nf[...,None]); k=pelle(on); add(P[k],col[k],20,VB)
    # --- cresta di peli dritti sul collo e sulla schiena ---
    G=[];Cg=[]; rr=np.random.default_rng(4); on_=on&(parte==0)
    for ix_ in range(on_.shape[0]):
        x_=float(x[ix_,0,0]); 
        if not -.30<x_<.90: continue
        h_=-9+.0*np.clip((x_+.30)/.75,0,1)*np.clip((.98-x_)/.18,0,1)
        for iy in range(on_.shape[1]):
            y_=float(y[ix_,iy,0]); 
            if abs(y_)>.052: continue
            c_=np.flatnonzero(on_[ix_,iy]); 
            if not len(c_): continue
            zt=float(z[ix_,iy,c_[-1]]); n__=1
            for kk_ in range(1,n__+1): G.append((x_-.35*VB*kk_,y_*(1-.05*kk_),zt+kk_*VB*.8)); Cg.append(lin('#6b4e34')*(.75+.55*kk_/n__)*rr.uniform(.85,1.15))
    add(np.array(G),np.array(Cg),0,VB*.86)
    # --- testa ---
    q=1.08 if tigre else 1.15 if giag else 1.05; P=griglia((.82,-.24,1.0),(1.42,.24,1.50),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,44); ng=n_(P,13,2)
    sk=ell(P,(1.015,0,1.215),(.172*q,.152*q,.150*q)); mu=ell(P,(1.195,0,1.170),(.165,.080,.078)); po=ell(P,(1.17,0,1.215),(.17,.050,.055)); gu=ell(Pa,(1.02,.095,1.135),(.12*q,.085*q,.085*q)); ba=ell(Pa,(1.270,.036,1.145),(.080,.046,.046)); so=ell(Pa,(1.125,.066,1.295),(.045,.045,.022)); ore=ell(Pa,(.965,.104,1.372),(.036,.050,.108)); an=ell(Pa,(1.000,.106,1.368),(.03,.030,.076)); gz=ell(Pa,(.965,.135,1.17),(.085,.085,.14)); na=ell(P,(1.352,0,1.192),(.028,.038,.028))
    F=np.minimum.reduce([sk,mu,po,gu,ba,so,ore,na,gz]); on=(F<=1)&(z>1.108)&~((an<1)&(ore>.55)&(x>.985)); 
    if tigre: ruff=ell(Pa,(.965,.165,1.15),(.07,.075,.13)); on|=(ruff<1)&(z>1.06)
    base=lin('#e8791b' if tigre else '#dc9a3a' if giag else '#8d8e90'); col=base*(.84+.28*nf[...,None]); W=lin('#fff6e6')*(.9+.14*nf[...,None])
    mz=np.clip((x-1.10)/.10,0,1)[...,None]; mz=mz*np.clip((1.30-z)/.05,0,1)[...,None]; col=col*(1-mz)+lin('#b9b0a2')*(.8+.4*nf[...,None])*mz; pz=(po<1.1)&(ay<.030)&(x>1.08); col[pz]=(lin('#5b5a5c')*(.8+.4*nf[...,None]))[pz]; cz=(z>1.27)&(x<1.16); col[cz]=(lin('#6a6c72')*(.7+.6*nf[...,None]))[cz]; W=lin('#f1ebde')*(.84+.28*nf[...,None])
    b=(ba<1.12)|((z<1.15)&(x>1.05))|(ell(Pa,(1.165,.092,1.196),(.05,.03,.020))<1); 
    if tigre: b|=(ell(Pa,(1.13,.080,1.312),(.06,.042,.022))<1)|(ruff<1.05)&(x>.96)|((z<1.17)&(ay>.09))
    elif giag: b|=(ell(Pa,(1.13,.080,1.312),(.05,.036,.016))<1)|((z<1.15)&(ay>.10)&(x>.98))
    else: b|=((z<1.185)&(ay>.085))|(ell(Pa,(1.13,.072,1.305),(.05,.034,.016))<1); col=np.where(((gz<1.02)&(x<.95))[...,None],lin('#75777c')*(.75+.5*nf[...,None]),col)
    col[b]=W[b]
    if tigre:
        S=(z>1.33)&(x<1.15)&(np.sin(z*150+np.cos(ay*22)*3.2)>.35)&(ay<.10)&(ore>1.02); S|=(ay>.105)&(ore>1.05)&(np.sin(z*92+x*42+ng*2)>.45)&(x<1.13)&(z<1.31); S|=(ay<.012)&(z>1.30)&(x<1.15); S|=(abs(ay-.045)<.010)&(z>1.30)&(z<1.36); col[S]=lin('#17110d')
    if giag:
        D,_=celle(np.where(z>1.30,x,z),np.where(z>1.30,y+.0225,x)*1.0,.047,5.); S=(D<.0125)&(ore>1.04)&((z>1.315)&(x<1.15)|(ay>.112)&(x<1.12)); S|=(abs(ay-.150*1.0)<.02)&(abs(z-1.235+(x-1.06)*.6)<.009)&(x<1.12)&(x>.98); S|=(ba<1.15)&(np.hypot((z-1.168)*1.2,(x-1.19)%.030-.015)<.0085)&(ay>.03); col[S]=lin('#1a120c')
    col[(ore<1.05)&(x<.975)]=lin('#3a3b42'); 
    if tigre or giag: col[ell(Pa,(.94,.14,1.355),(.03,.024,.026))<1]=lin('#fff6e6')
    col[(an<1.25)&(ore<1.05)&(x>=.975)]=lin('#c9b6a4')
 
    if smi:
        D,_=celle(np.where(z>1.30,x,z),np.where(z>1.30,y+.02,x),.052,5.); S=(D<.013)&(ore>1.04)&((z>1.315)&(x<1.14)|(ay>.112)&(x<1.10)); col[S]*=.45; S=(abs(ay-(.062+.10*(1.22-z)))<.008)&(z<1.225)&(z>1.16)&(x>1.10)&(x<1.22); col[S]=lin('#4a3020'); q_=(z>1.34)&(ore>1.05)&(x<1.12); col[q_]*=.80
    # occhi: ogni lato, bordo scuro, iride, pupilla, luce
    fr=(x>1.09); ez=1.250; ey=.080; sop=z-ez-(ay-ey)*.42; e=np.hypot(ay-ey,(z-ez)*1.05); col[fr&(e<.043)&(sop<.030)]=lin('#120b07'); col[fr&(e<.029)&(sop<.013)]=lin('#f2b21e'); col[fr&(np.hypot((ay-ey+.004),(z-ez+.002))<.0115)&(sop<.013)]=lin('#030202'); col[fr&(abs(sop-.022)<.0095)&(abs(ay-ey)<.05)]=lin('#120b07'); m_=fr&(sop>=.030)&(sop<.052)&(abs(ay-ey)<.052)&(ore>1.1); col[m_]=(lin('#e9e3d6')*(.9+.2*nf[...,None]))[m_]
    col[(na<1.10)&(x>1.325)]=lin('#0e0a09'); 
    for a_,b_ in((.050,1.150),(.066,1.140),(.056,1.130)): col[(abs(ay-a_)<.008)&(abs(z-b_)<.007)&(x>1.2)]=lin('#3a2115')
    dentro=(z<1.127)&(ell(P,(1.17,0,1.12),(.165,.062,.2))<1)&(x>1.0); col[dentro]=lin('#8e2230'); k=pelle(on); add(P[k],col[k],30,VT)
    # --- mandibola ---
    P=griglia((.9,-.16,.96),(1.40,.16,1.13),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,44); r=np.minimum(ell(P,(1.135,0,1.092),(.185,.074*q,.064)),ell(P,(1.270,0,1.076),(.055,.046,.038))); on=(r<=1)&(z<1.105); col=base*(.84+.28*nf[...,None]); b=(x>1.06); col[b]=(lin('#efe8da')*(.82+.3*nf[...,None]))[b]; t=z>1.105-VT*1.05; col[t&(ell(P,(1.14,0,1.1),(.165,.060,.3))<1)]=lin('#9c2a38'); col[t&(ell(P,(1.16,0,1.1),(.135,.034,.3))<1)]=lin('#e5747f'); col[t&(ell(P,(1.14,0,1.1),(.165,.060,.3))>=1)]=lin('#2a1512'); k=pelle(on); add(P[k],col[k],31,VT)
    # --- denti --- canini lunghi, incisivi
    D=[];M=[]; lu=6
    for sg in(1,-1):
        for h in range(lu): 
            for a_ in range(2 if h<lu*.6 else 1):
                for b_ in range(2 if h<lu*.45 else 1): D.append((1.305-a_*VD+h*.0006,sg*(.038+b_*VD),1.112-h*VD))
        if smi: # sciabole: lunghe, piatte, curve all'indietro
            for h in range(25):
                u=h/24; lx=3 if u<.35 else 2 if u<.78 else 1; ly=2 if u<.62 else 1
                for a_ in range(lx+1):
                    for b_ in range(ly): D.append((1.252+.014*math.sin(u*2.4)-.052*u*u-a_*VD*(1-.25*u),sg*(.050+b_*VD),1.122-h*VD*.86))
        for h in range(max(lu-2,3 if smi else 0)):
            for a_ in range(2 if h<3 else 1): M.append((1.288-a_*VD-.002,sg*(.030+.0*h),1.100+h*VD))
        for j in range(3): D+= [(1.235-j*.036-a_*VD,sg*(.052+j*.005),1.108-h*VD) for h in range(3) for a_ in(0,1)]; M+=[(1.215-j*.036-a_*VD,sg*(.047+j*.005),1.102+h*VD) for h in range(3) for a_ in(0,1)]
    for j in range(5): D.append((1.332,(j-2)*.0125,1.108)); M.append((1.312,(j-2)*.0115,1.106))
    if smi: # guance e gola: seguono a ventaglio la bocca che si apre
        VG=.0145
        for j in range(17):
            f_=j/16; G=[];Cg=[]
            for a_ in range(-1,8):
                for b_ in range(-7,8):
                    w_=.100-.0050*max(0,a_); y_=b_*VG
                    if abs(y_)>w_: continue
                    bo=abs(y_)>w_-VG*1.1
                    if not bo and a_>2: continue
                    G.append((.990+a_*VG,y_,1.108)); Cg.append(lin('#7a2a30') if not bo else lin('#5a2226') if a_>4 else lin('#a07a52'))
            add(np.array(G),np.array(Cg)*(.85+.2*((j)%2)),60+j,VG*1.25)
    for q_,p in((D,30),(M,31)): q_=np.array(q_); add(q_,np.tile(lin('#fffaf0'),(len(q_),1)),p,VD)
    P,c,parte,sz=[np.concatenate(k) for k in zip(*L)]
    # --- pesi delle ossa ---
    h_=parte>=30; P[h_]=(P[h_]-PT)*KT+PT+DT; sz[h_]*=KT; P[~h_]=storta(P[~h_])
    W_=np.zeros((len(P),len(NO)))
    def pesa(m,ossa,s=.030):
        if not m.any(): return
        d=np.stack([seg(P[m],OS[o][1],OS[o][2])[0] for o in ossa],1); w=np.exp(-(d-d.min(1,keepdims=True))/s); w[w<.02]=0; w/=w.sum(1,keepdims=True); W_[np.ix_(m,[IX[o] for o in ossa])]=w
    pesa(parte==0,['bacino','addome','torace','collo'],.05); pesa(parte==1,['bacino','coda1','coda2','coda3','coda4'],.022)
    for s,k in(('s',2),('d',5)):
        for kk,tr,os_ in((k,'torace',('omero','avam','mano')),(k+6,'bacino',('femore','tibia','piede'))):
            m=parte==kk; pesa(m,[o+s for o in os_],.022); h=np.clip((P[:,2]-.70)/.17,0,1); h=(h*h*(3-2*h))*.85; q_=m; W_[q_]*=(1-h[q_])[:,None]; W_[q_,IX[tr]]+=h[q_]
    m=parte==20; k=np.clip((P[:,0]-.62)/.22,0,1)*np.clip((P[:,2]-.80)/.25,0,1); W_[m,IX['testa']]=k[m]*.75; W_[m,IX['collo']]=1-k[m]*.75; z_=np.clip((.70-P[:,0])/.2,0,1)*.7; W_[m,IX['torace']]=(W_[m,IX['collo']]*z_[m]); W_[m,IX['collo']]*=1-z_[m]
    W_[parte==30,IX['testa']]=1; W_[parte==31,IX['mandibola']]=1
    for j in range(17): W_[parte==60+j,IX['testa']]=1-j/16; W_[parte==60+j,IX['mandibola']]=j/16
    return P,c,W_,sz,parte
CH={'naso':('testa',(1.30,0,1.19)),'fronte':('testa',(1.03,0,1.40)),'zanna':('testa',(1.24,.05,1.06)),'bocca':('mandibola',(1.24,0,1.10)),'criniera':('collo',(.78,0,1.50)),'collo':('collo',(.75,0,1.05)),'spalla':('torace',(.45,0,1.14)),'centro':('addome',(0,0,.90)),'groppa':('bacino',(-.62,0,1.10)),'coda':('coda4',(-1.68,0,.52)),'manos':('manos',(.6,.165,.05)),'manod':('manod',(.6,-.165,.05))}
CH['naso']=('testa',(1.38,0,1.185)); CH['bocca']=('mandibola',(1.30,0,1.10)); CH['zanna']=('testa',(1.30,.04,1.06)); CH['fronte']=('testa',(1.03,0,1.42))
for q in CH: CH[q]=(CH[q][0],tuple((np.array(CH[q][1])-PT)*KT+PT+DT)) if CH[q][0] in('testa','mandibola') else (CH[q][0],tuple(storta(CH[q][1])))
# --- posa ---
def ik(a,b,L1,L2,piega):
    d=b-a; r=np.clip(np.hypot(*d),abs(L1-L2)+.01,L1+L2-.002); al=math.atan2(d[1],d[0]); c=math.acos(np.clip((L1*L1+r*r-L2*L2)/(2*L1*r),-1,1)); t=al+piega*c; k=a+L1*np.array([math.cos(t),math.sin(t)]); e=a+d/np.hypot(*d)*r; return k,e
ang=lambda v:math.atan2(v[1],v[0])
def scheletro(p):
    """p: dict di parametri -> R (n,3,3) , t (n,3) che portano la posa di riposo nella posa voluta (nel riferimento dell'animale)"""
    g=p.get; R={};J={}
    R['bacino']=rz(-g('piega',0)*.5)@ry(g('pitch',0))@rx(g('roll',0)); J['bacino']=OS['bacino'][1]+A(g('dx',0),g('dy',0),g('dz',0))
    def fig(n,loc): f=OS[n][0]; R[n]=R[f]@loc; J[n]=J[f]+R[f]@(OS[n][1]-OS[f][1])
    pi=g('piega',0); fig('addome',ry(g('sch1',0))@rz(pi*.5)); fig('torace',ry(g('sch2',0))@rz(pi*.5)); fig('collo',ry(g('collo',0))@rz(g('colloz',0))); fig('testa',ry(g('testa',0))@rz(g('testaz',0))@rx(g('testax',0))); fig('mandibola',ry(-g('bocca',0)))
    t=g('t',0); a=g('coda',.0); w=g('codav',2.2); 
    for i in range(4): fig(f'coda{i+1}',ry(-a*(.6 if i else 1)+.10*math.sin(t*w*.7+i))@rz(g('codaamp',.22)*math.sin(t*w-i*.9)))
    for s,sg in(('s',1),('d',-1)):
        for tipo,o1,o2,o3,tr,pg,sole in(('a','omero','avam','mano','torace',-1,A(.50,0)),('p','femore','tibia','piede','bacino',1,A(-.60,0))):
            z=g(tipo+s) or dict(x=0,z=0,a=0); n1,n2,n3=o1+s,o2+s,o3+s; a0=J[tr]+R[tr]@(OS[n1][1]-OS[tr][1]); v1=(OS[n2][1]-OS[n1][1])[[0,2]]; v2=(OS[n3][1]-OS[n2][1])[[0,2]]
            Rl=None
            if 'fk' in z:
                q=z['fk']; b=z.get('apri',0)*sg; B=R[tr]@rx(b); R[n1]=B@ry(q[0]); J[n1]=a0; J[n2]=a0+R[n1]@(OS[n2][1]-OS[n1][1]); R[n2]=R[n1]@ry(q[1]); J[n3]=J[n2]+R[n2]@(OS[n3][1]-OS[n2][1]); R[n3]=R[n2]@ry(q[2])
            if 'fk' not in z or z.get('mix') is not None:
                suolo=np.array([sole[0]+z.get('x',0),z.get('z',0)]); pol=OS[n3][1][[0,2]]-np.array([sole[0],0]); ca,sa=math.cos(z.get('a',0)),math.sin(z.get('a',0)); pol=np.array([pol[0]*ca-pol[1]*sa,pol[0]*sa+pol[1]*ca]); pu=suolo+pol; h=a0[[0,2]]; k,e=ik(h,pu,np.hypot(*v1),np.hypot(*v2),pg)
                yf=sg*(.165 if tipo=='a' else .155)+z.get('y',0); dy=yf-a0[1]; H=max(.2,h[1]-e[1]); b=math.atan2(dy-(0),H); 
                Ra=rx(0)@ry(ang(k-h)-ang(v1)); Rb=ry(ang(e-k)-ang(v2)); Rc=ry(z.get('a',0)); j1=a0; y=lambda f:a0[1]+dy*f
                T1,T2,T3=a0,A(k[0],y(.5),k[1]),A(e[0],y(1),e[1])
                if 'fk' in z:
                    m=z['mix']; mi=lambda U_,V_:(lambda Q:Q)(ort(U_*(1-m)+V_*m)); R[n1]=mi(Ra,R[n1]); J[n2]=J[n1]+R[n1]@(OS[n2][1]-OS[n1][1]); R[n2]=mi(Rb,R[n2]); J[n3]=J[n2]+R[n2]@(OS[n3][1]-OS[n2][1]); R[n3]=mi(Rc,R[n3])
                else: R[n1],R[n2],R[n3]=Ra,Rb,Rc; J[n1],J[n2],J[n3]=T1,T2,T3
    Rm=np.stack([R[n] for n in NO]); T=np.stack([J[n]-R[n]@OS[n][1] for n in NO]); return Rm,T
def ort(M): u,_,v=np.linalg.svd(M); return u@v
# --- andature: ritorna i quattro piedi + movimento del corpo ---
def andatura(tipo,t,forza=1.):
    """tipo passo|trotto|galoppo ; velocità VEL[tipo] m/s: i piedi a terra restano fermi"""
    T,S,d,fa,alz=dict(passo=(1.15,.60,.62,dict(ps=0,**{'as':.22},pd=.5,ad=.72),.10),galoppo=(.50,.98,.27,dict(ps=.04,pd=.14,**{'as':.52},ad=.63),.24),carica=(.46,1.05,.27,dict(ps=.04,pd=.14,**{'as':.52},ad=.63),.26))[tipo]; o={}; f0=t/T
    for k,f in fa.items():
        p=(f0+f)%1
        if p<d: q=p/d; x=S*(.5-q); z=0; a=-.55*max(0,(q-.75)/.25)**2 if k[0]=='a' else -.75*max(0,(q-.7)/.3)**2
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=S*(-.5+e); z=alz*math.sin(math.pi*q)**1.0*(1. if tipo=='passo' else 1.); a=(-.55 if k[0]=='a' else -.75)*(1-q)**1.5+(-.9 if tipo!='passo' else -.5)*math.sin(math.pi*q)*(1-q)+.25*math.sin(math.pi*q)*q
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza)
    w=2*math.pi*f0
    if tipo=='passo': o.update(dz=-.045+.012*math.sin(2*w),pitch=.012*math.sin(2*w+1),piega=.07*math.sin(w)*forza,collo=-.06+.035*math.sin(2*w+.5),testa=.05-.03*math.sin(2*w+.2),coda=.05)
    else: o.update(dz=-.085+.065*math.sin(w+.6),pitch=.075*math.sin(w-1.0),sch1=.10*math.sin(w+.7),sch2=.08*math.sin(w+.5),collo=-.26-.10*math.sin(w-.6),testa=.16-.06*math.sin(w-.5),coda=.42,codaamp=.14)
    return o
VEL=dict(passo=.60/(.62*1.15),galoppo=.98/(.27*.50),carica=1.05/(.27*.46))
fermo=lambda t:dict(dz=-.035+.006*math.sin(t*2.4),collo=.02*math.sin(t*1.1),testa=.02*math.sin(t*1.4+1),sch2=.008*math.sin(t*2.4))
def vertici(D,p,loc=(0,0,0),yaw=0,sc=1.):
    P,c,W,sz,parte=D; Rm,T=scheletro(p); M=np.einsum('ij,jkl->ikl',W,Rm); t=W@T; v0=np.einsum('ikl,il->ik',M,P)+t; off=np.einsum('ikl,vl->ivk',M,CV)*sz[:,None,None]; G=rz(yaw)*sc
    ve=p.get('vento',0)
    if ve: m=parte==20; q=P[m]; k_=np.clip((1.12-q[:,0])/.4,.1,1)*ve; tt=p.get('t',0); v0[m]+=np.stack([-.03*k_*(1+np.sin(tt*7+q[:,2]*14+q[:,1]*9)),.022*k_*np.sin(tt*6+q[:,0]*16+q[:,2]*8),.018*k_*np.sin(tt*8+q[:,1]*18)],1)
    v=(v0[:,None]+off).reshape(-1,3)@G.T+np.array(loc,float)
    K={n:(Rm[IX[o]]@A(*q)+T[IX[o]])@G.T+np.array(loc,float) for n,(o,q) in CH.items()}; return v,K
