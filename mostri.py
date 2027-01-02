"""Giganotosauro, Spinosauro e lo scheletro di Spinosauro a cubetti. Muso verso +x, terra a z=0. 1 unita' = 3 metri veri."""
from dino import *
XT=A(1.06,0,1.72); KX=A(1.17,.96,.95)
def giga():
    f=Dino(); f.bipede=True; f.sole=(0,.05)
    OS={'bacino':(None,A(-.10,0,1.22),A(.15,0,1.25)),'addome':('bacino',A(.15,0,1.25),A(.45,0,1.27)),'torace':('addome',A(.45,0,1.27),A(.80,0,1.34)),'collo':('torace',A(.80,0,1.40),A(1.06,0,1.68)),'testa':('collo',A(1.06,0,1.72),A(1.74,0,1.74)),'mandibola':('testa',A(1.16,0,1.60),A(1.70,0,1.53)),
     'coda1':('bacino',A(-.26,0,1.24),A(-.76,0,1.25)),'coda2':('coda1',A(-.76,0,1.25),A(-1.24,0,1.26)),'coda3':('coda2',A(-1.24,0,1.26),A(-1.70,0,1.27)),'coda4':('coda3',A(-1.70,0,1.27),A(-2.24,0,1.29))}
    for l,sg in(('s',1),('d',-1)):
        m=lambda a,b,c:A(a,sg*b,c); OS['omero'+l]=('torace',m(.76,.20,1.13),m(.69,.240,.955)); OS['avam'+l]=('omero'+l,m(.69,.240,.955),m(.84,.240,.89)); OS['mano'+l]=('avam'+l,m(.84,.240,.89),m(.94,.230,.85))
        OS['femore'+l]=('bacino',m(-.02,.19,1.14),m(.24,.25,.76)); OS['tibia'+l]=('femore'+l,m(.24,.25,.76),m(-.13,.24,.37)); OS['piede'+l]=('tibia'+l,m(-.13,.24,.37),m(.05,.24,.055)); OS['dita'+l]=('piede'+l,m(.05,.24,.055),m(.34,.24,.03))
    C_=lambda a,b,c:tuple((A(a,b,c)-XT)*KX+XT); f.CH={'naso':('testa',C_(1.80,0,1.80)),'fronte':('testa',C_(1.28,0,1.95)),'morso':('testa',C_(1.52,0,1.585)),'bocca':('mandibola',C_(1.72,0,1.58)),'dente':('testa',C_(1.60,-.10,1.62)),'petto':('torace',(.82,0,1.12)),'centro':('addome',(.25,0,1.2)),'groppa':('bacino',(-.10,0,1.52)),'coda':('coda4',(-2.24,0,1.29)),'pieded':('ditad',(.2,-.24,.03)),'piedes':('ditas',(.2,.24,.03))}
    P=griglia((-2.32,-.46,0),(1.22,.46,1.98),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    metti(cono(P,A(-.20,0,1.22),A(.18,0,1.20),.285,.315,.80),0); metti(cono(P,A(.18,0,1.20),A(.62,0,1.24),.315,.315,.84),0); metti(cono(P,A(.62,0,1.26),A(.86,0,1.42),.300,.215,.82),0); metti(cono(P,A(.82,0,1.40),A(1.04,0,1.64),.225,.190,.82),0); metti(cono(P,A(1.02,0,1.62),A(1.18,0,1.74),.190,.165,.86),0); metti(ell(P,(-.02,0,1.40),(.30,.13,.16)),0)
    for a,b,ra,rb in((A(-.24,0,1.24),OS['coda1'][2],.275,.180),(*OS['coda2'][1:],.180,.118),(*OS['coda3'][1:],.118,.072),(*OS['coda4'][1:],.072,.026)): metti(cono(P,a,b,ra,rb,.80),1)
    for l,sg in(('s',1),('d',-1)):
        k=2 if sg>0 else 5; o=lambda n:OS[n+l]
        metti(cono(P,A(-.04,sg*.175,1.14),A(.14,sg*.225,.90),.265,.200,.66),k+6); metti(cono(P,A(.14,sg*.225,.90),o('femore')[2],.200,.135,.72),k+6); metti(cono(P,o('tibia')[1],A(.06,sg*.245,.57),.140,.115,.85),k+6); metti(cono(P,A(.06,sg*.245,.57),o('tibia')[2],.115,.068,.9),k+6); metti(cono(P,o('piede')[1],A(.03,sg*.24,.09),.070,.068),k+6)
        metti(ell(P,(.06,sg*.24,.055),(.105,.095,.060)),k+6)
        for j in(-1,0,1): metti(cono(P,A(.08,sg*.24+j*.055,.052),A(.33-abs(j)*.05,sg*.24+j*.125,.040),.052,.040),k+6)
        metti(cono(P,A(-.02,sg*.20,.10),A(-.10,sg*.17,.05),.035,.028),k+6)
        metti(cono(P,o('omero')[1],o('omero')[2],.080,.055),k); metti(cono(P,o('avam')[1],o('avam')[2],.050,.038),k); metti(cono(P,o('mano')[1],o('mano')[2],.036,.030),k)
    on=(F<=1)&(z>0); nf=n_(P,28); ng=n_(P,5,3); nm=n_(P,11,6)
    sc_=lin('#27324a'); fi=lin('#6f86a3'); pa=lin('#e6dcc2'); h=np.clip((z-1.02+.05*(ng-.5)*3+.10*np.clip(-x-.4,0,1.6))/.42,0,1)[...,None]; col=fi*(1-h)+sc_*h; p_=(z<1.07+.16*np.clip(x-.5,0,.5)+.06*np.clip(-x-.6,0,2))&(ay<.17)&(parte<=1)|(parte==0)&(x>.72)&(z<1.24+(x-.72)*.95)&(ay<.16); col[p_]=pa
    st=np.sin(x*17+3.4*nm+np.sin(z*7)*.8)>.42; S=st&(parte<=1)&(z>1.12)&~p_; S|=(parte>1)&(z>.55)&(np.sin(z*30+x*9+3*nm)>.62)&(ay>.2); col[S]=lin('#141a2b'); g=(parte>1)&(z<.42); col[g]=(lin('#47566e'))[None]; col=col*(.68+.62*nf[...,None])
    q=(z<.10)&(parte>7)&(x>.27); col[q]*=.6
    k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.4)[k],VC*1.10,VC*1.03))
    # placche sul dorso e bitorzoli
    r=np.random.default_rng(5); C=np.argwhere(k&(parte<=1)&(z>1.05)); C=C[r.random(len(C))<.13]; p=P[tuple(C.T)]; pr=parte[tuple(C.T)]; d=np.c_[0*p[:,0],p[:,1],p[:,2]-1.2]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.020,col[tuple(C.T)]*1.30,pr,VC*.85)
    Q=[(a,0,b) for a,b in((-.9+i*.062,0) for i in range(27))]; q=[]
    for a,_,_ in Q:
        m=k&(abs(x-a)<VC*.6)&(ay<VC); zz=z[m]
        if len(zz): q+=[(a,0,zz.max()+VC*.8),(a,0,zz.max()+VC*1.5)]
    q=np.array(q); f.add(q,np.tile(lin('#e0661f'),(len(q),1)),np.where(q[:,0]<-.26,1,0),VC*.85)
    # artigli
    for sg,kk,pm in((1,42,40),(-1,43,41)):
        D=[]; 
        for j in(-1,0,1): D+=[(.345-abs(j)*.05+h*.011,sg*.24+j*(.130+h*.004)+b*.006,.050-h*.0042) for h in range(9) for b in((-1,1) if h<6 else(0,))]
        f.add(np.array(D),np.tile(lin('#1a1412'),(len(D),1)),kk,.0165)
        D=[(.94+h*.011,sg*(.215+j*.030),.845-h*.008) for j in(-.6,.4,1.4) for h in range(9)]; f.add(np.array(D),np.tile(lin('#1a1412'),(len(D),1)),pm,.013)
    # testa
    V=.0185; P0=griglia((1.00,-.24,1.54),(2.00,.24,2.04),V); P=(P0-XT)/KX+XT; x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,42); ng=n_(P,10,2)
    def scat(c,rr,e=3.2): return ((np.abs((P-np.array(c))/np.array(rr))**e).sum(-1))**(1/e)
    u=np.clip((x-1.22)/.58,0,1); hw=.150-.062*u; top=1.900-.075*u-.10*np.clip(u-.80,0,1)*2; sn=np.where((x>1.18)&(x<1.80),np.maximum(ay/hw,abs(z-(top+1.60)/2)/((top-1.60)/2)),9.); ro=np.clip((ay/hw)**3+(np.clip(z-1.74,0,1)/(top-1.74))**3,0,9)**(1/3); sn=np.where(sn<9,np.maximum(sn,ro),9.); punta=scat((1.760,0,1.695),(.068,.088,.112),2.6)
    sk=scat((1.20,0,1.755),(.170,.180,.170),2.7); br=ell(Pa,(1.345,.115,1.915),(.075,.040,.030)); lac=ell(Pa,(1.43,.085,1.895),(.09,.030,.028)); gu=ell(Pa,(1.20,.115,1.66),(.12,.075,.10)); nas=ell(P,(1.60,0,1.850),(.20,.060,.040)); F=np.minimum.reduce([sk,sn,punta,br,lac,gu,nas]); on=(F<=1)&(z>1.590)
    # finestra davanti all'occhio, incavata
    efin=lambda a,b,c:np.sqrt(((x-1.505)/a)**2+((ay-hw)/b)**2+((z-1.775)/c)**2); fin=(efin(.075,.035,.052)<1); on&=~fin
    h=np.clip((z-1.70)/.20,0,1)[...,None]; col=lin('#7088a6')*(1-h)+lin('#2b3750')*h; col=np.where(((np.sin(x*24+4*ng+z*6)>.55)&(z>1.73))[...,None],lin('#141a2b'),col); ll=(z<1.655)&(x>1.24); col[ll]=lin('#d9cfb4'); col=col*(.70+.60*nf[...,None]); m=(br<1.08)|(lac<1.06)|((nas<1.06)&(z>1.835)); col[m]=(lin('#f0641a')*(.75+.5*nf[...,None]))[m]; col[efin(.095,.06,.070)<1]*=.62
    e=np.hypot(x-1.335,(z-1.848)*1.08); la=ay>.110; col[la&(e<.048)]=lin('#120806'); col[la&(e<.034)]=lin('#ffb21e'); col[la&(abs(x-1.338)<.0085)&(e<.034)]=lin('#050302'); col[la&(np.hypot(x-1.350,z-1.862)<.0115)]=lin('#ffffff'); col[(np.hypot(x-1.765,z-1.755)<.019)&(ay>.045)]=lin('#0a0504')
    dentro=(z<1.590+V*1.2)&(ay<hw-.030)&(x>1.24)&(x<1.79); col[dentro]=lin('#8e2230'); k=pelle(on); f.add(P0[k],col[k],30,V)
    P0=griglia((1.08,-.20,1.36),(1.94,.20,1.60),V); P=(P0-XT)/KX+XT; x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,42); u=np.clip((x-1.16)/.58,0,1); hw=.128-.052*u; zt=1.585; zb=1.455+.030*np.sin(u*3)+.02*u; on=(ay<hw)&(z<zt)&(z>zb+.25*np.clip(ay-hw*.45,0,1))&(x>1.12)&(x<1.725-.9*np.clip(ay-.03,0,1)); col=lin('#d9cfb4')*(.70+.58*nf[...,None]); a=(z>1.52); col[a]=(lin('#5d7390')*(.72+.55*nf[...,None]))[a]; t=z>zt-V*1.1; col[t&(ay<hw-.030)&(x>1.2)]=lin('#8e2230'); col[t&(ay<.042)&(x>1.24)&(x<1.64)]=lin('#e27a86'); k=pelle(on); f.add(P0[k],col[k],31,V)
    # denti a banana
    Vd=.0125; S=[];I=[]
    for sg in(1,-1):
        for j in range(11): xx=1.735-j*.043; uu=(xx-1.22)/.58; yy=.142-.062*uu; dente(S,xx,sg*(yy-.004),1.600,(.078+.046*math.sin((j+1.5)*.62))*(1 if j%2 else .70)*(1 if j<9 else .6),.0195,Vd,1)
        for j in range(10): xx=1.690-j*.045; uu=(xx-1.16)/.58; yy=.116-.052*uu; dente(I,xx,sg*(yy-.006),1.580,(.048 if j%2 else .036)*(1 if j<8 else .7),.014,Vd,-1)
    for j in range(5): q=(j-2)*.030; dente(S,1.798-abs(j-2)*.008,q,1.600,.046 if j%2 else .036,.013,Vd,1,.1); 
    for j in range(4): q=(j-1.5)*.028; dente(I,1.700,q,1.580,.032,.012,Vd,-1,.1)
    for Q,p in((S,30),(I,31)): Q=np.array(Q); Q[:,:3]=(Q[:,:3]-XT)*KX+XT; f.add(Q[:,:3],lin('#d9c08c')*(1-np.clip(Q[:,3:]*2.2+.15,0,1))+lin('#fff3d2')*np.clip(Q[:,3:]*2.2+.15,0,1),p,Vd*1.04)
    f.chiudi(OS,((1.02,1.16),(.96,1.26))); return f

def spino(ossa=False):
    f=Dino(); f.bipede=True; f.sole=(0,.05)
    OS={'bacino':(None,A(-.10,0,1.02),A(.20,0,1.06)),'addome':('bacino',A(.20,0,1.06),A(.55,0,1.08)),'torace':('addome',A(.55,0,1.08),A(.92,0,1.14)),'collo':('torace',A(.92,0,1.18),A(1.22,0,1.46)),'testa':('collo',A(1.22,0,1.52),A(2.20,0,1.46)),'mandibola':('testa',A(1.30,0,1.425),A(2.15,0,1.37)),
     'coda1':('bacino',A(-.28,0,1.04),A(-.82,0,1.05)),'coda2':('coda1',A(-.82,0,1.05),A(-1.36,0,1.06)),'coda3':('coda2',A(-1.36,0,1.06),A(-1.90,0,1.07)),'coda4':('coda3',A(-1.90,0,1.07),A(-2.50,0,1.09))}
    for l,sg in(('s',1),('d',-1)):
        m=lambda a,b,c:A(a,sg*b,c); OS['omero'+l]=('torace',m(.84,.21,.99),m(.75,.27,.74)); OS['avam'+l]=('omero'+l,m(.75,.27,.74),m(.97,.27,.61)); OS['mano'+l]=('avam'+l,m(.97,.27,.61),m(1.10,.26,.54))
        OS['femore'+l]=('bacino',m(-.02,.19,.96),m(.22,.25,.66)); OS['tibia'+l]=('femore'+l,m(.22,.25,.66),m(-.12,.24,.33)); OS['piede'+l]=('tibia'+l,m(-.12,.24,.33),m(.05,.24,.055)); OS['dita'+l]=('piede'+l,m(.05,.24,.055),m(.34,.24,.03))
    f.CH={'naso':('testa',(2.22,0,1.49)),'fronte':('testa',(1.40,0,1.68)),'morso':('testa',(1.95,0,1.42)),'bocca':('mandibola',(2.08,0,1.40)),'petto':('torace',(.95,0,.95)),'centro':('addome',(.25,0,1.05)),'groppa':('bacino',(-.10,0,1.30)),'velag':('addome',(.28,0,1.36)),'vela':('addome',(.28,0,1.98)),'coda':('coda4',(-2.50,0,1.09)),'codam':('coda3',(-1.70,0,1.07)),'manos':('manos',(1.16,.26,.50)),'manod':('manod',(1.16,-.26,.50))}
    prof=lambda a:.66*np.clip(1-np.abs((a-.24)/.80)**2.4,0,1)**.62*(1-.07*np.cos((a-.24)*8.5))   # altezza della vela
    dorso=lambda a:1.27+.055*np.sin(np.clip((a+.3)/1.1,0,1)*math.pi)
    pin=lambda a:np.interp(a,[-2.56,-2.45,-2.1,-1.6,-1.1,-.7,-.4],[.03,.13,.25,.27,.20,.12,.06]); ven=lambda a:np.interp(a,[-2.56,-2.45,-2.1,-1.6,-1.1,-.7],[.02,.09,.16,.16,.10,.03])
    P=griglia((-2.60,-.46,0),(1.36,.46,1.66),VC); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); F=np.full(x.shape,9.); parte=np.zeros(x.shape,int); nf=n_(P,28); ng=n_(P,5,3); nm=n_(P,11,6)
    def metti(q,p):
        nonlocal F
        parte[(q<F)&(q<1.02)]=p; F=np.minimum(F,q)
    TR=[(A(-.22,0,1.03),A(.20,0,1.02),.245,.285,.80),(A(.20,0,1.02),A(.66,0,1.05),.285,.280,.84),(A(.66,0,1.06),A(.96,0,1.17),.270,.190,.82),(A(.92,0,1.16),A(1.10,0,1.36),.195,.145,.84),(A(1.08,0,1.34),A(1.28,0,1.50),.145,.120,.88)]
    CO=[(A(-.26,0,1.04),OS['coda1'][2],.235,.150),(*OS['coda2'][1:],.150,.100),(*OS['coda3'][1:],.100,.062),(*OS['coda4'][1:],.062,.026)]
    if not ossa:
        for a,b,ra,rb,s_ in TR: metti(cono(P,a,b,ra,rb,s_),0)
        for a,b,ra,rb in CO: metti(cono(P,a,b,ra,rb,.74),1)
        for l,sg in(('s',1),('d',-1)):
            k=2 if sg>0 else 5; o=lambda n:OS[n+l]
            metti(cono(P,A(-.04,sg*.175,.96),A(.12,sg*.215,.78),.225,.165,.66),k+6); metti(cono(P,A(.12,sg*.215,.78),o('femore')[2],.165,.110,.72),k+6); metti(cono(P,o('tibia')[1],A(.06,sg*.245,.50),.115,.092,.85),k+6); metti(cono(P,A(.06,sg*.245,.50),o('tibia')[2],.092,.058,.9),k+6); metti(cono(P,o('piede')[1],A(.03,sg*.24,.09),.060,.060),k+6); metti(ell(P,(.06,sg*.24,.055),(.100,.090,.058)),k+6)
            for j in(-1,0,1): metti(cono(P,A(.08,sg*.24+j*.055,.050),A(.33-abs(j)*.05,sg*.24+j*.135,.038),.048,.038),k+6)
            metti(cono(P,A(-.02,sg*.20,.10),A(-.12,sg*.17,.05),.035,.028),k+6)
            metti(cono(P,A(.84,sg*.19,1.00),o('omero')[2],.125,.080),k); metti(cono(P,o('avam')[1],o('avam')[2],.082,.056),k); metti(cono(P,o('mano')[1],o('mano')[2],.058,.050),k)
        on=(F<=1)&(z>0)
        sc_=lin('#5d5a26'); fi=lin('#b39a4c'); pa=lin('#f0e0b0'); h=np.clip((z-.86+.05*(ng-.5)*3+.10*np.clip(-x-.4,0,1.6))/.36,0,1)[...,None]; col=fi*(1-h)+sc_*h; p_=(z<.90+.14*np.clip(x-.5,0,.5)+.06*np.clip(-x-.6,0,2))&(ay<.17)&(parte<=1)|(parte==0)&(x>.84)&(z<1.00+(x-.84)*1.0)&(ay<.16); col[p_]=pa
        st=np.sin(x*15+3.2*nm+np.sin(z*7)*.8)>.50; S=st&(parte<=1)&(z>1.0)&~p_; S|=(parte>1)&(z>.45)&(np.sin(z*30+x*9+3*nm)>.66)&(ay>.2); col[S]=lin('#3a2c14'); g=(parte>1)&(z<.36); col[g]=lin('#7a6a34'); col=col*(.70+.60*nf[...,None]); q=(z<.10)&(parte>7)&(x>.27); col[q]*=.6
        k=pelle(on); f.add(P[k],col[k],parte[k],np.where((z>.4)[k],VC*1.10,VC*1.03))
        r=np.random.default_rng(5); C=np.argwhere(k&(parte<=1)&(z>.9)); C=C[r.random(len(C))<.12]; p=P[tuple(C.T)]; pr=parte[tuple(C.T)]; d=np.c_[0*p[:,0],p[:,1],p[:,2]-1.03]; d/=np.linalg.norm(d,axis=1)[:,None]+1e-6; f.add(p+d*.020,col[tuple(C.T)]*1.28,pr,VC*.85)
    bo=lambda n,s_=1.:lin('#dcc69a')*np.random.default_rng(n).uniform(.70,1.06,n)[:,None]*s_
    # vela: spine ogni pochi cubetti, pelle rossa e gialla in mezzo
    V=.030; Q=[];C=[]
    for i,a in enumerate(np.arange(-.55,1.03,V)):
        h=float(prof(a)); base=float(dorso(a)); sp=i%3==0
        if ossa and not sp: continue
        for j in range(-2,int(h/V)+(3 if sp else 1)):
            u=j*V/max(h,.05); zz=base+j*V; e_=math.hypot((a-.24)/.30,(u-.50)/.27); w=(a-.24)/.80; c=lin('#ffc933') if e_<.52 else lin('#7a1414') if e_<.74 else lin('#d9341c') if u<.80+.05*math.sin(i*1.3) else lin('#f08a1e')
            if abs((abs(w)-.66))<.075 and u<.86: c=lin('#7a1414')
            if u<.07: c=lin('#5d5a26')
            c=c*(.80 if sp else 1.)*(.86+.22*((math.sin(i*97+j*53)*43.7)%1))
            for b in((-.5,.5) if not sp or ossa else(-1,0,1)): Q.append((a,b*V,zz)); C.append(c)
    Q=np.array(Q); f.add(Q,bo(len(Q)) if ossa else np.array(C),0,V*(1.02 if ossa else 1.06))
    # coda a pagaia
    Q=[];C=[]
    for i,a in enumerate(np.arange(-2.56,-.40,V)):
        zc=1.04+.05*(-a-.28)/2.2; r0=float(np.interp(a,[-2.5,-1.9,-1.36,-.82,-.26],[.02,.05,.09,.14,.22])); sp=i%3==0
        if ossa and not sp: continue
        for j in range(int((r0+ven(a))/V)+1 if True else 0):
            pass
        for zz in np.arange(-(r0+float(ven(a))),r0+float(pin(a)),V):
            if abs(zz)<r0-V and not ossa: continue
            u=zz/(r0+float(pin(a))) if zz>0 else -zz/(r0+float(ven(a))); c=lin('#f08a1e') if u>.86 else lin('#c8331f') if (i//9)%2==0 else lin('#e2b13c'); c=c*(.82 if sp else 1.)*(.86+.22*((math.sin(i*91+zz*700)*43.7)%1))
            for b in(-.5,.5): Q.append((a,b*V,zc+zz)); C.append(c)
    Q=np.array(Q); f.add(Q,bo(len(Q)) if ossa else np.array(C),1,V*1.04)
    if ossa:
        D=[]; pt=[]
        def tubo(a,b,ra,rb,p):
            n=int(np.linalg.norm(b-a)/VC)+1
            for i in range(n+1):
                u=i/n; c=a+(b-a)*u; r_=ra+(rb-ra)*u; k=int(r_/VC+.5)
                for q in range(-k,k+1):
                    for w in range(-k,k+1):
                        if q*q+w*w<=k*k+.3: D.append(c+A(0,q*VC,w*VC)+(A(0,0,0))); pt.append(p)
        tubo(A(-.26,0,1.20),A(.92,0,1.26),.040,.045,0); tubo(A(.92,0,1.26),A(1.10,0,1.42),.045,.040,0); tubo(A(1.10,0,1.42),A(1.26,0,1.52),.040,.040,0); tubo(A(-.24,0,1.12),A(-2.5,0,1.09),.045,.012,1)
        for i in range(13):   # costole
            a=-.02+i*.078; ra=float(np.interp(a,[-.1,.2,.66,.95],[.20,.285,.28,.18]))
            for th in np.linspace(.25,2.75 if a>.3 else 2.2,26):
                for sg in(1,-1): D.append((a-.10*th/2.7,sg*ra*.84*math.sin(th),1.03+.03*(a>.6)+ra*math.cos(th))); pt.append(0)
        for l,sg in(('s',1),('d',-1)):
            k=2 if sg>0 else 5; o=lambda n:OS[n+l]
            tubo(A(-.20,sg*.10,1.18),A(.14,sg*.12,1.10),.055,.045,0); tubo(A(-.02,sg*.12,1.1),A(-.16,sg*.11,.80),.030,.045,0)
            tubo(o('femore')[1],o('femore')[2],.055,.050,k+6); tubo(o('tibia')[1],o('tibia')[2],.050,.036,k+6); tubo(o('piede')[1],o('piede')[2],.034,.034,k+6)
            for j in(-1,0,1): tubo(A(.06,sg*.24+j*.045,.045),A(.33-abs(j)*.05,sg*.24+j*.135,.034),.030,.020,k+6)
            tubo(o('omero')[1],o('omero')[2],.040,.040,k); tubo(o('avam')[1],o('avam')[2],.034,.030,k); tubo(o('mano')[1],o('mano')[2],.030,.030,k)
        D=np.array(D); _,ii=np.unique(np.round(D/VC*1.4),axis=0,return_index=True); f.add(D[ii],bo(len(ii)),np.array(pt)[ii],VC*1.02)
    un=lin('#171310') if not ossa else lin('#b89a68')
    for sg,kk,pm in((1,42,40),(-1,43,41)):
        D=[]
        for j in(-1,0,1): D+=[(.345-abs(j)*.05+h*.011,sg*.24+j*(.140+h*.004)+b*.006,.048-h*.0042) for h in range(9) for b in((-1,1) if h<6 else(0,))]
        f.add(np.array(D),np.tile(un,(len(D),1)),kk,.0165)
        D=[]   # artigli a uncino: il pollice e' enorme
        for j,L_ in((-1,11),(0,13),(1,20)):
            for h in range(L_):
                u=h/(L_-1); n_r=2 if u<.45 else 1
                for b in range(n_r): D.append((1.09+h*.0115-.02*(j==1),sg*(.255-j*.040+(-.03*u if j==1 else 0))+b*.011,.545-.055*(j==0)*0-h*.0075-.10*u*u*L_/20+b*.004))
        f.add(np.array(D),np.tile(un,(len(D),1)),pm,.0165)
    # testa lunga e stretta, da coccodrillo
    V=.0180; P=griglia((1.10,-.19,1.36),(2.28,.19,1.80),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); Pa=np.stack([x,ay,z],-1); nf=n_(P,42); ng=n_(P,10,2)
    u=np.clip((x-1.42)/.80,0,1); hw=np.interp(u,[0,.25,.62,.78,.90,1.],[.105,.070,.052,.046,.066,.050]); top=np.interp(u,[0,.18,.45,.80,.92,1.],[1.660,1.605,1.560,1.528,1.535,1.500]); bot=np.interp(u,[0,.55,.76,.90,1.],[1.425,1.425,1.452,1.425,1.440])
    sn=np.where((x>1.36)&(x<2.215),np.clip((ay/hw)**2.6+(np.clip(z-1.47,0,1)/(top-1.47))**2.6,0,9)**(1/2.6),9.); sn=np.where(z<bot,9.,sn); pu=ell(P,(2.195,0,1.478),(.045,.052,.052)); sk=ell(P,(1.34,0,1.535),(.175,.125,.130)); gu=ell(Pa,(1.33,.075,1.46),(.11,.055,.065)); br=ell(Pa,(1.475,.070,1.655),(.060,.030,.026)); cr=ell(P,(1.60,0,1.625),(.115,.018,.050)); F=np.minimum.reduce([sn,pu,sk,gu,br,cr]); on=(F<=1)&(z>1.420)
    efin=np.sqrt(((x-1.60)/.075)**2+((ay-hw)/.030)**2+((z-1.515)/.030)**2); on&=~(efin<1)
    if ossa: on&=~((np.hypot(x-1.468,(z-1.610))<.040)&(ay>.05)); on&=~((np.hypot((x-1.33)/1.3,z-1.56)<.045)&(ay>.06))
    h=np.clip((z-1.47)/.13,0,1)[...,None]; col=lin('#b8a052')*(1-h)+lin('#66602a')*h; col[((np.sin(x*26+4*ng+z*6)>.62)&(z>1.49))]=lin('#3a2c14'); ll=(z<1.452)&(x>1.40); col[ll]=lin('#e6d3a0'); col=col*(.72+.55*nf[...,None]); m=(cr<1.06)&(z>1.585); col[m]=(lin('#e03a1c')*(.8+.4*nf[...,None]))[m]; m=br<1.08; col[m]=(lin('#f0911e')*(.75+.5*nf[...,None]))[m]; col[efin<1.4]*=.62
    e=np.hypot(x-1.468,(z-1.612)*1.08); la=ay>.070; col[la&(e<.040)]=lin('#120806'); col[la&(e<.029)]=lin('#ffd21e'); col[la&(abs(x-1.470)<.0080)&(e<.029)]=lin('#050302'); col[la&(np.hypot(x-1.480,z-1.624)<.0105)]=lin('#ffffff'); col[(np.hypot((x-1.80)/1.6,z-1.535)<.014)&(ay>.03)]=lin('#0a0504'); dentro=(z<bot+V*1.2)&(ay<hw-.022)&(x>1.40)&(x<2.19); col[dentro]=lin('#8e2230')
    if ossa: col=lin('#dcc69a')*(.66+.60*nf[...,None]); col[efin<1.5]*=.5
    k=pelle(on); f.add(P[k],col[k],30,V)
    P=griglia((1.20,-.16,1.26),(2.24,.16,1.44),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,42); u=np.clip((x-1.30)/.88,0,1); hw=np.interp(u,[0,.3,.65,.9,1.],[.088,.058,.042,.054,.040]); zt=1.413; zb=np.interp(u,[0,.25,.7,.92,1.],[1.300,1.322,1.352,1.338,1.370]); on=(ay<hw)&(z<zt)&(z>zb+.35*np.clip(ay-hw*.45,0,1))&(x>1.26)&(x<2.185-.9*np.clip(ay-.025,0,1)); col=lin('#e6d3a0')*(.72+.54*nf[...,None]); t=z>zt-V*1.1; col[t&(ay<hw-.020)&(x>1.34)]=lin('#8e2230'); col[t&(ay<.026)&(x>1.36)&(x<2.0)]=lin('#e27a86')
    if ossa: col=lin('#dcc69a')*(.66+.60*nf[...,None])
    k=pelle(on); f.add(P[k],col[k],31,V)
    Vd=.0110; S=[];I=[]
    for sg in(1,-1):
        for j in range(17): xx=2.175-j*.043; uu=(xx-1.42)/.80; yy=float(np.interp(uu,[0,.25,.62,.78,.90,1.],[.105,.070,.052,.046,.066,.050])); dente(S,xx,sg*(yy-.006),float(np.interp(uu,[0,.55,.76,.90,1.],[1.425,1.425,1.452,1.425,1.440]))+.006,(.066 if j in(1,2,3) else .050 if j%2 else .036)*(1 if j<13 else .7),.0125,Vd,1,.08,0,sg*.006)
        for j in range(16): xx=2.155-j*.045; uu=(xx-1.30)/.88; yy=float(np.interp(uu,[0,.3,.65,.9,1.],[.088,.058,.042,.054,.040])); dente(I,xx,sg*(yy-.006),1.408,(.060 if j in(0,1,2) else .042 if j%2 else .030)*(1 if j<12 else .7),.0115,Vd,-1,.08,0,sg*.006)
    for Q,p in((S,30),(I,31)): Q=np.array(Q); f.add(Q[:,:3],lin('#c9a468')*(1-np.clip(Q[:,3:]*2.2+.2,0,1))+lin('#fff3d2')*np.clip(Q[:,3:]*2.2+.2,0,1),p,Vd*1.04)
    f.chiudi(OS,((.84,1.02),(.80,1.06)),.07); return f
RPs=dict(T=1.15,S=.76,d=.62,alz=.10); RCs=dict(T=.60,S=.90,d=.46,alz=.16); VRPs=RPs['S']/(RPs['d']*RPs['T']); VRCs=RCs['S']/(RCs['d']*RCs['T'])
if __name__=='__main__':
    for q in(giga(),spino(),spino(True)): print(len(q.P),q.P.min(0).round(2),q.P.max(0).round(2),np.abs(q.W.sum(1)-1).max())
