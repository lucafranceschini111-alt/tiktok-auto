"""Mustelidi a cubetti (tasso del miele, ghiottone, donnola) con scheletro. Muso verso +x, terra a z=0."""
import numpy as np, math
from animali import rumore, lin, CV, CF
TIPO='donnola'
G_=dict(tasso=dict(H=.50,r=(.215,.225,.215),sy=1.02,hz=-.545,kt=1.16,kx=.90,ga=.86,ya=.175,yp=.170),ghio=dict(H=.64,r=(.285,.285,.290),sy=.86,hz=-.340,kt=1.24,kx=.80,ga=1.12,ya=.190,yp=.185),donnola=dict(H=.44,r=(.135,.125,.135),sy=.95,hz=-.50,kt=.94,kx=.72,ga=.62,ya=.105,yp=.105))[TIPO]; H=G_['H']; GA=G_['ga']; YA,YP=G_['ya'],G_['yp']; LZ=dict(tasso=.84,ghio=1.,donnola=.72)[TIPO]
VB,VT,VD=.031,.0165,.011   # cubetto del corpo, della testa, dei denti
A=lambda *a:np.array(a,float)
def ry(t): c,s=math.cos(t),math.sin(t); return np.array([[c,0,-s],[0,1,0],[s,0,c]])   # + alza il muso
def rz(t): c,s=math.cos(t),math.sin(t); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def rx(t): c,s=math.cos(t),math.sin(t); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
# ossa: nome -> (padre, giunto, fine)
OS={'bacino':(None,A(-.62,0,H),A(-.30,0,H)),'addome':('bacino',A(-.30,0,H),A(.10,0,H)),'torace':('addome',A(.10,0,H),A(.58,0,H+.03)),'collo':('torace',A(.56,0,H+.05),A(.93,0,1.17+G_['hz']-.02)),'testa':('collo',A(.93,0,1.17),A(1.25,0,1.17)),'mandibola':('testa',A(.985,0,1.115),A(1.22,0,1.08))}
CO_=dict(tasso=((-.80,.56),(-.95,.60),(-1.08,.63),(-1.20,.65),(-1.32,.66)),ghio=((-.84,.72),(-1.02,.62),(-1.18,.52),(-1.32,.45),(-1.46,.41)),donnola=((-.78,.46),(-.90,.42),(-1.01,.38),(-1.11,.35),(-1.22,.33)))[TIPO]
for i_ in range(4): OS[f'coda{i_+1}']=(f'coda{i_}' if i_ else 'bacino',A(CO_[i_][0],0,CO_[i_][1]),A(CO_[i_+1][0],0,CO_[i_+1][1]))
for s,sg in(('s',1),('d',-1)):
    OS['omero'+s]=('torace',A(.47,sg*YA*.92,.53*LZ),A(.31,sg*YA,.35*LZ)); OS['avam'+s]=('omero'+s,A(.31,sg*YA,.35*LZ),A(.44,sg*YA,.13*LZ)); OS['mano'+s]=('avam'+s,A(.44,sg*YA,.13*LZ),A(.54,sg*YA,.04))
    OS['femore'+s]=('bacino',A(-.60,sg*YP*.90,.55*LZ),A(-.43,sg*YP,.34*LZ)); OS['tibia'+s]=('femore'+s,A(-.43,sg*YP,.34*LZ),A(-.70,sg*YP,.18*LZ)); OS['piede'+s]=('tibia'+s,A(-.70,sg*YP,.18*LZ),A(-.58,sg*YP,.04))
KT,KX=G_['kt'],G_['kx']; PT0=PT=A(.93,0,1.17); DT=A(.02,0,G_['hz']); XK=1.06
def capo(P): P=np.array(P,float); x=P[...,0]; P[...,0]=np.where(x>XK,XK+(x-XK)*KX,x); return (P-PT0)*KT+PT0+DT
OS0=dict(OS); OS['testa']=('collo',PT0+DT,capo(A(1.25,0,1.17))); OS['mandibola']=('testa',capo(A(.985,0,1.115)),capo(A(1.22,0,1.08)))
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
    L=[]; add=lambda P,c,parte,V:L.append((P,np.clip(c,0,1),np.full(len(P),parte) if np.ndim(parte)==0 else parte,np.full(len(P),V)))
    n_=lambda P,f,o=0:rumore(P[...,0]*f+o+20,P[...,1]*f+o+20,P[...,2]*f+o+20)
    ta,gh,dn=TIPO=='tasso',TIPO=='ghio',TIPO=='donnola'; r0,r1,r2=G_['r']; sy=G_['sy']; hz_=1.17+G_['hz']
    P=griglia((-1.66,-.42,-.0),(1.06,.42,1.16),VB); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(f,p):
        nonlocal F
        q=f<F; parte[q&(f<1.02)]=p; F=np.minimum(F,f)
    c0=lambda a,b,ra,rb,sy=1.: (lambda D:D[0]/(ra+(rb-ra)*D[1]))(seg(P*[1,1/sy,1],a*[1,1/sy,1],b*[1,1/sy,1]))
    arco=.05 if gh else .02 if ta else .05
    metti(c0(A(-.62,0,H),A(-.15,0,H+arco),r0,r1,sy),0); metti(c0(A(-.15,0,H+arco),A(.44,0,H),r1,r2,sy),0); metti(c0(A(.40,0,H+.01),A(.90,0,hz_+.01),r2*.98,.172*GA,.94),0)
    for s,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS0[n+s]
        metti(c0(o('omero')[1],o('omero')[2],.155*GA,.110*GA,.82),k); metti(c0(o('avam')[1],o('avam')[2],.108*GA,.084*GA),k); metti(ell(P,(.535,sg*YA,.055),(.135*GA,.105*GA,.066)),k)
        metti(c0(A(-.62,sg*YP*.85,.56*LZ),o('femore')[2],.190*GA,.118*GA,.78),k+6); metti(c0(o('tibia')[1],o('tibia')[2],.112*GA,.078*GA,.9),k+6); metti(c0(A(-.70,sg*YP,.18*LZ),A(-.62,sg*YP,.06),.074*GA,.074*GA),k+6); metti(ell(P,(-.575,sg*YP,.052),(.145*GA,.098*GA,.062)),k+6)
    cr=dict(tasso=(.050,.060,.070,.062,.030),ghio=(.085,.120,.140,.125,.060),donnola=(.040,.038,.036,.032,.020))[TIPO]
    for i in range(4): metti(c0(A(CO_[i][0]+(.06 if not i else 0),0,CO_[i][1]),A(CO_[i+1][0],0,CO_[i+1][1]),cr[i],cr[i+1]),1)
    on=(F<=1)&(z>0); nf=n_(P,28)[...,None]; ng=n_(P,5,3); n2=n_(P,11,7)[...,None]; tr=parte==0; pelo_=(.70+.44*nf)*(.84+.32*n2)
    if ta:
        N=lin('#1b1a1f')*(.70+.9*nf); col=N.copy(); lim=H+.055+.05*(ng-.5)*2-.0*x+.10*np.clip((x-.62)/.3,0,1)*(hz_-H+.06)/.16; su_=tr&(z>lim)|((parte==1)&(x>-1.13)&(z>np.interp(-x,(.8,1.32),(.55,.66))-.010)); bo=tr&(z>lim)&(z<lim+.062)
        g_=lin('#a9a8a5')*(1-np.clip((z-H-.05)/.2,0,1))[...,None]+lin('#cfcdc8')*np.clip((z-H-.05)/.2,0,1)[...,None]; col[su_]=(g_*(.74+.42*nf)*(.9+.2*n2))[su_]; col[bo]=(lin('#f8f6f0')*(.90+.16*nf))[bo]
    elif gh:
        sc_=lin('#4a2d1b'); nr=lin('#21150f'); h=np.clip((z-.30)/.40,0,1)[...,None]; col=(nr*(1-h)+sc_*h)*pelo_; zc=H+.085+.05*np.sin((x+.9)*2.2)+.05*(ng-.5); la=.060+.070*np.clip((-.25-x)/.45,0,1); fa=tr&(abs(z-zc)<la)&(x<.50)&(x>-.95)&(ay>.07); fa|=tr&(x<-.66)&(z>H+.02); fa|=(parte==1)&(x>-1.02)&(z>.60); col[fa]=(lin('#c89a5c')*(.72+.44*nf)*(.86+.28*n2))[fa]
        bo=tr&(abs(abs(z-zc)-la)<.022)&(x<.50)&(x>-.66)&(ay>.07); col[bo]=(lin('#8a6138')*pelo_)[bo]; go=tr&(x>.52)&(z<H-.06)&(ay<.13)&(n2[...,0]>.40); col[go]=(lin('#d8aa68')*(.8+.3*nf))[go]; z_=parte>1; col[z_]=((nr*(1-h*.6)+sc_*h*.6)*pelo_)[z_]; q=(parte==1)&~fa; col[q]=(lin('#2a1a11')*(.70+.9*nf))[q]
    else:
        col=lin('#a8673a')*(.80+.34*nf); pa=(tr&(z<H-.03+.03*(ng-.5)))|((parte>1)&(z<.07))|((parte>1)&(ay<YA-.01)); col[pa]=(lin('#fbf4e8')*(.90+.14*nf))[pa]
    k=pelle(on); k2=on&~k; k2=pelle(k2)&(parte!=1)&(z>.25); kk=k|k2; gr=(z>.25)&(abs(x-.0)>.25)&(parte!=1); add(P[kk],col[kk],0,VB); L[-1]=(L[-1][0],L[-1][1],parte[kk],np.where(gr[kk],VB*1.16,VB))
    # ciuffi: pelo lungo che esce dalla sagoma, a ciocche
    if not dn:
        rr=np.random.default_rng(6); sup=np.argwhere(k&((tr&(z>H-.16))|(parte==1))); sup=sup[rr.random(len(sup))<(.30 if gh else .14)]; ii=tuple(sup.T); Pz=P[ii]; c_=col[ii]; dv=np.where((parte[ii]==1)[:,None],np.c_[np.full(len(Pz),-.35),Pz[:,1]*6,(Pz[:,2]-.5)*4],np.c_[np.full(len(Pz),-.55),Pz[:,1]/(r1*sy),(Pz[:,2]-H)/r1]); dv/=np.linalg.norm(dv,axis=1)[:,None]+1e-9; add(Pz+dv*VB*.8,c_*rr.uniform(.85,1.18,(len(c_),1)),parte[ii],VB*.9)
    # unghie
    if not dn:
        for s_,sg,kz in(('s',1,2),('d',-1,5)):
            for x0,y0,pz,lu in((.535+.105*GA,YA,kz,8 if ta else 6),(-.575+.115*GA,YP,kz+6,4)):
                Q=[(x0+h*.0135,sg*y0+(j-1.5)*.046*GA,.060-.0016*h*h*(8/lu)**1.2*.55) for j in range(4) for h in range(lu)]; add(np.array(Q),np.tile(lin('#e9dcc0' if ta else '#efe6d2'),(len(Q),1))*np.linspace(.75,1.05,lu).repeat(1)[np.tile(np.arange(lu),4)][:,None],pz,.0195)
    # --- testa ---
    q=1.05; P=griglia((.80,-.25,.98),(1.42,.25,1.50),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,44)[...,None]; n2=n_(P,15,2)[...,None]; W=lin('#f6f1e6')*(.88+.2*nf)
    if ta: sk=ell(P,(1.00,0,1.190),(.200,.158,.122)); mu=ell(P,(1.19,0,1.160),(.165,.090,.072)); po=ell(P,(1.15,0,1.205),(.18,.070,.052)); gu=ell(Pa,(1.01,.095,1.135),(.13,.090,.085)); so=ell(Pa,(1.115,.072,1.252),(.05,.045,.020)); ore=ell(Pa,(.955,.142,1.200),(.030,.026,.036)); gz=ell(Pa,(.93,.115,1.15),(.10,.095,.13)); ez=1.222; ey=.082; es=.80
    elif gh: sk=ell(P,(1.00,0,1.215),(.190,.178,.155)); mu=ell(P,(1.19,0,1.165),(.165,.096,.082)); po=ell(P,(1.15,0,1.215),(.17,.070,.060)); gu=ell(Pa,(1.01,.105,1.145),(.13,.100,.095)); so=ell(Pa,(1.120,.072,1.288),(.05,.048,.022)); ore=ell(Pa,(.955,.142,1.335),(.032,.052,.055)); gz=ell(Pa,(.93,.130,1.18),(.095,.100,.16)); ez=1.246; ey=.084; es=.90
    else: sk=ell(P,(1.01,0,1.205),(.180,.140,.128)); mu=ell(P,(1.18,0,1.160),(.150,.078,.066)); po=ell(P,(1.15,0,1.200),(.15,.050,.050)); gu=ell(Pa,(1.02,.085,1.140),(.12,.080,.080)); so=sk; ore=ell(Pa,(.965,.118,1.320),(.028,.050,.052)); gz=ell(Pa,(.94,.08,1.15),(.09,.075,.12)); ez=1.222; ey=.078; es=1.15
    ba=ell(Pa,(1.270,.036,1.142),(.080,.050,.046)); na=ell(P,(1.352,0,1.190),(.030,.046,.032)); an=ell(Pa,(.985,.140,1.332) if gh else (.99,.116,1.318),(.03,.032,.034)); F=np.minimum.reduce([sk,mu,po,gu,ba,so,ore,na,gz]); on=(F<=1)&(z>1.108)&~((an<1)&(ore>.5)&(x>.975)&(not ta))
    if ta:
        base=lin('#1f1e23'); col=base*(.70+.9*nf); lim=1.222+.10*np.clip((x-1.02)/.14,0,1)+.012*(n2[...,0]-.5); su_=(z>lim)&(x<1.17); col[su_]=(lin('#cfcdc8')*(.76+.40*nf))[su_]; bo=su_&(z<lim+.024); col[bo]=(lin('#f8f6f0')*(.9+.16*nf))[bo]; mz=(mu<1.1)&(x>1.16); col[mz]=(lin('#3a373c')*(.75+.5*nf))[mz]; col[(ore<1.05)]=lin('#0d0c10'); iride='#ffb52e'
    elif gh:
        base=lin('#3a2417'); col=base*(.68+.62*nf)*(.85+.3*n2); f_=(z>1.285)&(x<1.11)&(x>.90)&(ore>1.05); f_|=(ell(Pa,(1.015,.155,1.235),(.085,.05,.060))<1.0)&(ore>1.05); col[f_]=(lin('#a98355')*(.70+.55*nf))[f_]; c_=f_&(ay<.030); col[c_]=(lin('#5a3a24')*(.7+.6*nf))[c_]; mz=(mu<1.1)&(x>1.13)&(z<1.225); col[mz]=(lin('#241712')*(.75+.6*nf))[mz]; oe=ore<1.05; col[oe]=(lin('#3a2417')*(.8+.5*nf))[oe]; oo=(oe&(z>1.362)); col[oo]=(lin('#c9a473')*(.8+.3*nf))[oo]; iride='#f0a01e'
    else:
        base=lin('#a8673a'); col=base*(.80+.34*nf); b=(z<1.150)|((ba<1.1)&(z<1.165)); col[b]=W[b]; iride='#1a0f0a'
    col[(an<1.25)&(ore<1.05)&(x>=.970)]=lin('#c9a694') if not ta else lin('#0d0c10')
    fr=(x>1.07); inc=.42 if not dn else -.05; sop=(z-ez-(ay-ey)*inc)/es; e=np.hypot(ay-ey,(z-ez)*1.05)/es; RB=lin('#08060a') if not ta else lin('#08060a')
    if ta: al_=fr&(e<.060)&(sop<.050); col[al_]=(lin('#55515a')*(.8+.4*nf))[al_]   # alone chiaro: l'occhio si legge sul nero
    col[fr&(e<.043)&(sop<.030)]=RB; col[fr&(e<.030)&(sop<.015)]=lin(iride); col[fr&(np.hypot((ay-ey+.004),(z-ez+.002))/es<.0125)&(sop<.013)]=lin('#030202'); lu_=fr&(np.hypot(ay-ey-.010,z-ez-.010)<.0095)&(sop<.02); col[lu_]=lin('#ffffff')
    if not dn: col[fr&(abs(sop-.022)<.0095)&(abs(ay-ey)<.05)]=RB
    col[(na<1.10)&(x>1.322)]=lin('#0e0a09') if not dn else lin('#b4605a')
    for a_,b_ in((.050,1.150),(.066,1.140),(.056,1.130)): col[(abs(ay-a_)<.008)&(abs(z-b_)<.007)&(x>1.2)]=lin('#5a5048')
    dentro=(z<1.127)&(ell(P,(1.17,0,1.12),(.165,.062,.2))<1)&(x>1.0); col[dentro]=lin('#8e2230'); k=pelle(on); add(P[k],col[k],30,VT)
    # --- mandibola ---
    P=griglia((.9,-.16,.96),(1.40,.16,1.13),VT); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,44); smi=False; r=np.minimum(ell(P,(1.135,0,1.092),(.185,.074*q,.064)),ell(P,(1.270,0,1.076),(.055,.046,.038))); on=(r<=1)&(z<1.105); col=base*(.84+.28*nf[...,None]); b=(x>1.06); col[b]=(lin('#2a272c' if ta else '#33211a' if gh else '#fbf4e8')*(.82+.4*nf[...,None]))[b]; t=z>1.105-VT*1.05; col[t&(ell(P,(1.14,0,1.1),(.165,.060,.3))<1)]=lin('#9c2a38'); col[t&(ell(P,(1.16,0,1.1),(.135,.034,.3))<1)]=lin('#e5747f'); col[t&(ell(P,(1.14,0,1.1),(.165,.060,.3))>=1)]=lin('#2a1512'); k=pelle(on); add(P[k],col[k],31,VT)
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
    h_=parte>=30; P[h_]=capo(P[h_]); sz[h_]*=KT
    W_=np.zeros((len(P),len(NO)))
    def pesa(m,ossa,s=.030):
        if not m.any(): return
        d=np.stack([seg(P[m],OS[o][1],OS[o][2])[0] for o in ossa],1); w=np.exp(-(d-d.min(1,keepdims=True))/s); w[w<.02]=0; w/=w.sum(1,keepdims=True); W_[np.ix_(m,[IX[o] for o in ossa])]=w
    pesa(parte==0,['bacino','addome','torace','collo'],.05); pesa(parte==1,['bacino','coda1','coda2','coda3','coda4'],.022)
    for s,k in(('s',2),('d',5)):
        for kk,tr,os_ in((k,'torace',('omero','avam','mano')),(k+6,'bacino',('femore','tibia','piede'))):
            m=parte==kk; pesa(m,[o+s for o in os_],.022); h=np.clip((P[:,2]-.42*LZ)/.14,0,1); h=(h*h*(3-2*h))*.85; q_=m; W_[q_]*=(1-h[q_])[:,None]; W_[q_,IX[tr]]+=h[q_]
    W_[parte==30,IX['testa']]=1; W_[parte==31,IX['mandibola']]=1
    for j in range(17): W_[parte==60+j,IX['testa']]=1-j/16; W_[parte==60+j,IX['mandibola']]=j/16
    return P,c,W_,sz,parte
CH={'naso':('testa',(1.38,0,1.185)),'fronte':('testa',(1.03,0,1.36)),'zanna':('testa',(1.30,.04,1.06)),'bocca':('mandibola',(1.30,0,1.10)),'criniera':('collo',(.72,0,H+.28)),'collo':('collo',(.74,0,(H+1.17+G_['hz'])/2)),'spalla':('torace',(.42,0,H+.22)),'centro':('addome',(0,0,H)),'groppa':('bacino',(-.62,0,H+.20)),'coda':('coda4',(CO_[4][0],0,CO_[4][1])),'manos':('manos',(.6,YA,.05)),'manod':('manod',(.6,-YA,.05))}
for q in CH: CH[q]=(CH[q][0],tuple(capo(CH[q][1])) if CH[q][0] in('testa','mandibola') else CH[q][1])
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
                yf=sg*(YA if tipo=='a' else YP)+z.get('y',0); dy=yf-a0[1]; H_=max(.2,h[1]-e[1]); b=math.atan2(dy-(0),H_); 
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
    T,S,d,fa,alz=dict(passo=(.92,.46,.62,dict(ps=0,**{'as':.22},pd=.5,ad=.72),.085),galoppo=(.44,.72,.30,dict(ps=.04,pd=.14,**{'as':.52},ad=.63),.17),carica=(.40,.76,.30,dict(ps=.04,pd=.14,**{'as':.52},ad=.63),.18))[tipo]; o={}; f0=t/T
    for k,f in fa.items():
        p=(f0+f)%1
        if p<d: q=p/d; x=S*(.5-q); z=0; a=-.55*max(0,(q-.75)/.25)**2 if k[0]=='a' else -.75*max(0,(q-.7)/.3)**2
        else: q=(p-d)/(1-d); e=q*q*(3-2*q); x=S*(-.5+e); z=alz*math.sin(math.pi*q)**1.0*(1. if tipo=='passo' else 1.); a=(-.55 if k[0]=='a' else -.75)*(1-q)**1.5+(-.9 if tipo!='passo' else -.5)*math.sin(math.pi*q)*(1-q)+.25*math.sin(math.pi*q)*q
        o[k]=dict(x=x*forza,z=z*forza,a=a*forza)
    w=2*math.pi*f0
    if tipo=='passo': o.update(dz=-.040+.012*math.sin(2*w),pitch=.012*math.sin(2*w+1),piega=.07*math.sin(w)*forza,collo=-.06+.035*math.sin(2*w+.5),testa=.05-.03*math.sin(2*w+.2),coda=.05)
    else: o.update(dz=-.070+.075*math.sin(w+.6),pitch=.10*math.sin(w-1.0),sch1=.10*math.sin(w+.7),sch2=.08*math.sin(w+.5),collo=-.26-.10*math.sin(w-.6),testa=.16-.06*math.sin(w-.5),coda=-.15,codaamp=.14)
    return o
VEL=dict(passo=.46/(.62*.92),galoppo=.72/(.30*.44),carica=.76/(.30*.40))
fermo=lambda t:dict(dz=-.030+.006*math.sin(t*2.4),collo=.02*math.sin(t*1.1),testa=.02*math.sin(t*1.4+1),sch2=.008*math.sin(t*2.4))
def vertici(D,p,loc=(0,0,0),yaw=0,sc=1.):
    P,c,W,sz,parte=D; pl_=p.get('pelle',0)
    if pl_: P=P.copy(); m=parte==0; w_=pl_*np.exp(-((P[m,0]+.02)/.40)**4); cy,cz=P[m,1].copy(),P[m,2]-H; P[m,1]=cy*np.cos(w_)-cz*np.sin(w_); P[m,2]=H+cy*np.sin(w_)+cz*np.cos(w_)
    Rm,T=scheletro(p); M=np.einsum('ij,jkl->ikl',W,Rm); t=W@T; v0=np.einsum('ikl,il->ik',M,P)+t; off=np.einsum('ikl,vl->ivk',M,CV)*sz[:,None,None]; G=rz(yaw)*sc
    v=(v0[:,None]+off).reshape(-1,3)@G.T+np.array(loc,float)
    K={n:(Rm[IX[o]]@A(*q)+T[IX[o]])@G.T+np.array(loc,float) for n,(o,q) in CH.items()}; return v,K
