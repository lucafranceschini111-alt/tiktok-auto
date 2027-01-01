import itertools, numpy as np, soundfile as sf, json, subprocess, re
from scipy.signal import butter,sosfilt
hz=48000; J=json.load(open('tempi.json')); D=J[-1]['b']; N=int(D*hz); A={q['n']:q['a'] for q in J}; B={q['n']:q['b'] for q in J}; r=np.random.default_rng(2)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','voce.wav','-af','highpass=f=75,equalizer=f=220:t=q:w=1:g=1.5,equalizer=f=3500:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,loudnorm=I=-15:TP=-2','-ar',str(hz),'-ac','1','voce2.wav'],check=True)
v,_=sf.read('voce2.wav'); v=np.pad(v,(0,max(0,N-len(v))))[:N]
def filt(x,lo=None,hi=None): 
    if lo and hi: s=butter(2,[lo,hi],'band',fs=hz,output='sos')
    else: s=butter(2,lo or hi,'high' if lo else 'low',fs=hz,output='sos')
    return sosfilt(s,x)
def norm(x): return x/np.max(abs(x))
# parole: tempi dai silenzi veri dentro le frasi
vv,h0=sf.read('voce.wav'); W=[]
for q in J:
    for f,a,b in q['frasi']:
        s=abs(vv[int(a*h0):int(b*h0)]); w=int(.02*h0); e=np.array([s[i:i+w].max() for i in range(0,len(s)-w,w)]); q0=e<.035; G=[]; i=0
        while i<len(q0):
            j=i
            while j<len(q0) and q0[j]: j+=1
            if j-i>=3 and i>4 and j<len(q0)-4: G.append((i*.02,j*.02))
            i=max(j,i+1)
        P=f.split(); taglio=[k for k,p in enumerate(P[:-1]) if re.search(r'[,.!?]$',p)]; 
        l0=np.array([len(re.sub(r'\W','',p))+1.6+(2.5 if re.search(r'[,.!?]$',p) else 0) for p in P]); c0=np.cumsum(l0)/l0.sum()*(b-a)
        tutti=taglio; ok=None
        for m_ in range(len(tutti),0,-1):
            best=None
            for ta in itertools.combinations(tutti,m_):
                for co in itertools.combinations(G,m_):
                    z=np.r_[0,[(g[0]+g[1])/2 for g in co],b-a]; at=np.r_[0,c0[list(ta)],b-a]; costo=np.sum(abs(np.log(np.diff(z)/np.diff(at))))/m_-sum(1.5*(g[1]-g[0]) for g in co)/m_
                    if best is None or costo<best[0]: best=(costo,co,ta)
            if best and best[0]<.35: ok=best; break
        if ok: best=ok; G=list(ok[1]); taglio=list(ok[2])
        else: G=[]; taglio=[]
        if taglio: print(round(best[0],2),f[:60],[(round(g[0],2),round(g[1],2)) for g in G])
        ini=[0.]+[g[1] for g in G]; fin=[g[0] for g in G]+[b-a-.05]; k0=0
        for (x0,x1),k1 in zip(zip(ini,fin),taglio+[len(P)-1]):
            Q=P[k0:k1+1]; l=np.array([len(re.sub(r'\W','',p))+1.6 for p in Q]); c=np.r_[0,np.cumsum(l)]/l.sum()*(x1-x0)+x0
            for i,p in enumerate(Q): W.append(dict(p=p,a=round(a+c[i],3),b=round(a+c[i+1],3),f=f,n=q['n']))
            k0=k1+1
json.dump(W,open('parole.json','w')); print(len(W),D)
for w in W[:0]: print(w)
M=np.zeros(N+hz*6); 
def metti(t,x,g): i=int(t*hz); M[i:i+len(x)]+=x*g if len(M[i:i+len(x)])==len(x) else 0
tt=lambda d:np.arange(int(d*hz))/hz
# mare: rombo profondo che respira + bollicine
n=r.normal(0,1,N); t=np.arange(N)/hz; mare=.55*norm(filt(n,hi=220))*(.7+.3*np.sin(2*np.pi*t/6))+.30*norm(filt(r.normal(0,1,N),400,1500))*(.5+.5*np.sin(2*np.pi*t/4.3+1))**2
f=np.clip(np.minimum(t/.05,(D-t)/.05),0,1); mare*=f
def bolla(f0,d=.07): x=tt(d); return np.sin(2*np.pi*(f0*x+f0*2.2*x*x))*np.exp(-x*38)*np.clip(x*900,0,1)
def sciame(t0,n,d,g): [metti(t0+d*r.random()**1.8,bolla(r.uniform(250,1100),r.uniform(.05,.12)),g*r.uniform(.4,1)) for _ in range(n)]
def fruscio(d,lo=250,hi=1400,picco=.5): x=tt(d); u=x/d; e=np.where(u<picco,u/picco,(1-u)/(1-picco))**2; return norm(filt(r.normal(0,1,len(x)),lo,hi)*e)
def colpo(f0=85,d=.9): x=tt(d); return norm(np.sin(2*np.pi*(f0*x*np.exp(-x*2.2)+28*x))*np.exp(-x*5)+.5*filt(r.normal(0,1,len(x)),hi=420)*np.exp(-x*16))
def clic(f=2600,d=.03): x=tt(d); return np.sin(2*np.pi*f*x)*np.exp(-x*160)
def eco(x,k=5,rit=.09,q=.5): o=np.zeros(len(x)+int(k*rit*hz)); [o.__setitem__(slice(int(j*rit*hz),int(j*rit*hz)+len(x)),o[int(j*rit*hz):int(j*rit*hz)+len(x)]+x*q**j) for j in range(k)]; return o
def ping(f,d=.35): x=tt(d); return np.sin(2*np.pi*f*x)*np.exp(-x*12)*np.clip(x*400,0,1)
for s in list(A)[1:]: metti(A[s]-.16,fruscio(.42),.085)
def ruggito(d=1.6,f0=72,forte=1.):
    """voce di felino: corde vocali ruvide dentro una gola grande"""
    x=tt(d); u=x/d; f=f0*(1+.55*np.sin(np.pi*np.clip(u*1.15,0,1))**1.2)*(1+.035*filt(r.normal(0,1,len(x)),hi=30)/.02*.02); ph=2*np.pi*np.cumsum(f)/hz; g=np.zeros(len(x))
    for k in range(1,26): g+=np.sin(k*ph+r.uniform(0,6))/k**.75
    g*=1+.75*np.sin(2*np.pi*np.cumsum(23+9*np.sin(2*np.pi*1.3*x))/hz); g=g/np.max(abs(g))+.55*norm(filt(r.normal(0,1,len(x)),200,2600)); y=np.zeros(len(x))
    for c,b,a_ in((310,120,1.),(640,170,.8),(1150,260,.42),(2300,500,.16)): y+=a_*filt(g,c-b/2-40,c+b/2+40)
    y=np.tanh(norm(y)*2.4); e=np.minimum(np.clip(u/.10,0,1),np.clip((1-u)/.45,0,1))**1.1; return norm(y*e+.25*norm(filt(r.normal(0,1,len(x)),60,240))*e)
def ringhio(d=.7,f0=48): return ruggito(d,f0)
def zampa(g=1.): return colpo(95,.22)*g
def schiaffo(): x=tt(.35); return norm(np.sin(2*np.pi*(120*x*np.exp(-x*6)+40*x))*np.exp(-x*13)+.8*filt(r.normal(0,1,len(x)),300,3800)*np.exp(-x*30))
def passi(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q+(k%2)*.02,norm(filt(r.normal(0,1,int(.09*hz)),120,900)*np.exp(-tt(.09)*45)),g); q+=T; k+=1
def grilli(t0,t1,g):
    q=t0
    while q<t1: x=tt(.22); metti(q,np.sin(2*np.pi*4300*x)*(np.sin(2*np.pi*32*x)>0)*np.sin(np.pi*x/.22),g*r.uniform(.5,1)); q+=r.uniform(.45,.9)
def uccello(t0,g): x=tt(.5); f=1900+700*np.sin(2*np.pi*3*x)+300*np.sin(2*np.pi*11*x); metti(t0,eco(np.sin(2*np.pi*np.cumsum(f)/hz)*np.sin(np.pi*x/.5)**2,3,.13,.35),g)
def pugno(): x=tt(.16); return norm(np.sin(2*np.pi*(185*x-260*x*x))*np.exp(-x*32)+.55*np.sin(2*np.pi*410*x)*np.exp(-x*55)+.35*filt(r.normal(0,1,len(x)),500,2200)*np.exp(-x*90))
def acqua(d=.8): x=tt(d); return norm(filt(r.normal(0,1,len(x)),350,5200)*np.exp(-x*5.5)*np.clip(x/.02,0,1)+.5*filt(r.normal(0,1,len(x)),90,500)*np.exp(-x*9))
def urlo(d=1.2,f=150): return norm(ruggito(d,f)+.45*ruggito(d,f*1.52))
def sciabordio(t0,t1,g):
    x=tt(max(.3,t1-t0)); y=norm(filt(r.normal(0,1,len(x)),250,1900)*(.55+.45*np.sin(2*np.pi*.8*x+r.uniform(0,6)))); metti(t0,y*np.clip(np.minimum(x/.15,(x[-1]-x)/.15),0,1),g)
def scatto(): x=tt(.22); return norm(filt(r.normal(0,1,len(x)),900,6500)*np.exp(-x*70)+.9*np.sin(2*np.pi*(260*x*np.exp(-x*9)+60*x))*np.exp(-x*22))
def legno(): x=tt(.55); y=filt(r.normal(0,1,len(x)),500,5200)*np.exp(-x*26); [y.__setitem__(slice(int(q*hz),None),y[int(q*hz):]+.7*filt(r.normal(0,1,len(x)-int(q*hz)),700,4200)*np.exp(-x[:len(x)-int(q*hz)]*48)) for q in(.05,.09,.15,.21)]; return norm(y+.8*np.sin(2*np.pi*150*x*np.exp(-x*5))*np.exp(-x*15))
def scricchio(d): x=tt(d); y=np.zeros(len(x)); [y.__setitem__(slice(k,k+900),y[k:k+900]+r.normal(0,1,min(900,len(x)-k))*np.exp(-np.arange(min(900,len(x)-k))/160)) for k in np.sort(r.integers(0,len(x)-10,int(d*26)))]; return norm(filt(y,600,3600)*(.3+.7*x/d))
def soffio(d=1.1): x=tt(d); u=x/d; return norm(filt(r.normal(0,1,len(x)),700,5200)*np.sin(np.pi*u)**.8+.6*ruggito(d,38)[:len(x)]*np.sin(np.pi*u))
def vento(t0,t1,g):
    x=tt(max(.3,t1-t0)); y=norm(filt(r.normal(0,1,len(x)),260,900)*(.5+.5*np.sin(2*np.pi*.33*x+r.uniform(0,6)))+.5*filt(r.normal(0,1,len(x)),900,1700)*(.5+.5*np.sin(2*np.pi*.51*x+1))**2); metti(t0,y*np.clip(np.minimum(x/.2,(x[-1]-x)/.2),0,1),g)
def neve(t0,t1,T,g):
    q=t0
    while q<t1: x=tt(.17); metti(q,norm(filt(r.normal(0,1,len(x)),900,4200)*np.exp(-x*26)*(.6+.4*np.sin(2*np.pi*70*x))+.4*filt(r.normal(0,1,len(x)),90,400)*np.exp(-x*32)),g*r.uniform(.8,1.1)); q+=T
def verso(d=1.3,f=44): x=tt(d); y=ruggito(d,f); return norm(y*(.62+.38*np.sin(2*np.pi*13*x))+.35*ruggito(d,f*1.5))   # tricheco: muggito gutturale
def ghiaccio(): x=tt(.6); y=sum(np.sin(2*np.pi*f*x+p)*np.exp(-x*k) for f,p,k in((2350,0,26),(3180,1,34),(4420,2,40),(1480,.5,22))); z=filt(r.normal(0,1,len(x)),1800,8000)*np.exp(-x*18); [z.__setitem__(slice(int(q*hz),None),z[int(q*hz):]+.6*filt(r.normal(0,1,len(x)-int(q*hz)),2500,9000)*np.exp(-x[:len(x)-int(q*hz)]*60)) for q in(.06,.11,.17,.26)]; return norm(.5*norm(y)+norm(z))
def rombo(t0,t1,g): x=tt(max(.3,t1-t0)); y=norm(filt(r.normal(0,1,len(x)),28,110)*(.7+.3*np.sin(2*np.pi*.7*x))); metti(t0,y*np.clip(np.minimum(x/.2,(x[-1]-x)/.2),0,1),g)
def rex_(d=1.8,f=40): x=tt(d); y=ruggito(d,f)+.7*ruggito(d,f*.5)+.35*ruggito(d,f*2.02); return norm(y*(.8+.2*np.sin(2*np.pi*9*x)))
def corno_(d=1.3,f=88):
    """verso del triceratopo: muggito profondo, come un corno"""
    x=tt(d); u=x/d; ph=2*np.pi*np.cumsum(f*(1+.10*np.sin(np.pi*u)-.12*u))/hz; y=sum(np.sin(k*ph)/k**1.1 for k in range(1,12)); return norm((filt(y,70,900)+.35*ruggito(d,f*.6))*np.minimum(np.clip(u/.12,0,1),np.clip((1-u)/.35,0,1)))
from scene_tempi import *
IV=.98/(.27*.50)
def tonfo(): return norm(colpo(52,1.1)+.35*np.pad(schiaffo(),(0,int(1.1*hz)-int(.35*hz))))
def striscia(t0,t1,g): x=tt(max(.3,t1-t0)); y=norm(filt(r.normal(0,1,len(x)),380,2600)*(.45+.55*np.sin(2*np.pi*.7*x)**2)); metti(t0,y*np.clip(np.minimum(x/.2,(x[-1]-x)/.2),0,1),g)
def zampe(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q,colpo(95+12*(k%3),.16),g*r.uniform(.8,1.1)); metti(q,fruscio(.12,500,3000,.2),g*.45); q+=T*(.45 if k%2 else .55); k+=1
frusta=lambda d=.30:fruscio(d,350,4600,.75)
def morso(t,g): metti(t-.16,frusta(.18),.34*g); metti(t,scatto(),.60*g); metti(t,colpo(70,.6),.60*g); metti(t+.02,schiaffo(),.36*g)
def botta(t,g): metti(t,tonfo(),.95*g); metti(t,schiaffo(),.55*g); metti(t+.03,fruscio(.6,250,2400,.15),.26*g)
Q=quando
# registrazioni vere, tutte CC0 (Freesound): lupi di Yellowstone (Nivatius 519592), ululato (Kingcornz 378334), lupo che ringhia (JoseAgudelo 472401), grosso felino che soffia (craigsmith 437978)
def vera(n,a=0,b=None): x,h=sf.read(f'veri/{n}.wav'); x=x if x.ndim==1 else x.mean(1); return x[int(a*h):int(b*h) if b else None]
def sfuma(x,e=.05,u=.15): t_=np.arange(len(x))/hz; return x*np.clip(np.minimum(t_/e,(t_[-1]-t_)/u),0,1)
UL1=norm(sfuma(filt(vera('howling',3.9,6.4),300,3000),.10,.5)); UL2=norm(sfuma(filt(vera('yellow',4.4,6.3),220,2600),.15,.5)); UL3=norm(sfuma(filt(vera('yellow',28.3,32.8),220,2600),.3,.8)); BRANCO=norm(sfuma(filt(vera('yellow',22.4,26.8),220,3000),.2,.8))
def ringh(k,t,g): a_,b_=((0.,1.5),(.9,2.3),(1.6,3.0),(5.8,7.0))[k%4]; metti(t,norm(sfuma(filt(vera('lobo',a_,b_),70,1800),.08,.30)),g)
def soffia(k,t,g): a_,b_=((1.1,2.35),(4.85,5.9),(6.35,7.35),(13.35,14.35),(16.85,17.9),(20.8,21.5),(46.4,47.9))[k%7]; metti(t,norm(sfuma(filt(vera('hiss',a_,b_),130,5200),.04,.22)),g)
CA_=vera('carote'); OS_=vera('crack'); CR_=vera('crunch')
def colpi_di(x,n=6,d=.30):
    e=np.convolve(abs(x),np.ones(480)/480,'same'); o=[]; e=e.copy()
    for _ in range(n): i=int(e.argmax()); o.append(norm(sfuma(x[max(0,i-900):i+int(d*hz)],.004,.10))); e[max(0,i-int(.3*hz)):i+int(.3*hz)]=0
    return o
SNAP=colpi_di(CA_,5)
def tosse(t,g): metti(t,LE_,g)
def tonfot(t,g): metti(t,tonfo(),.80*g); metti(t+.01,fruscio(.55,240,2600,.12),.34*g)
def corsat(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q,colpo(88+10*(k%3),.18),g*r.uniform(.8,1.1)); metti(q,fruscio(.13,500,3200,.2),g*.42); q+=T*(.3 if k%2 else .7); k+=1
def erba_(t0,t1,T,g):
    q=t0
    while q<t1: metti(q,fruscio(.24,900,5200,.35),g*r.uniform(.7,1.1)); metti(q,colpo(80,.14),g*.7); q+=T
for s_ in A: vento(A[s_],B[s_],.046)
def nev(t0,t1,T,g): neve(t0,t1,T,g)
u=A['chi']; metti(u+.02,frusta(.36),.50); soffia(5,u+.02,.30); botta(u+12/30,1.15); morso(u+12/30,.6); tonfot(u+12/30+.24,.55); metti(u+29/30+.10,frusta(.30),.50); metti(u+(29+12)/30+.03,schiaffo(),.95); metti(u+(29+12)/30+.03,colpo(70,.6),.80); metti(u+1.93,colpo(42,1.2),.48); metti(u+1.93,frusta(.35),.22); ringh(0,u+2.05,.26)
u=A['squadra']; d_=B['squadra']-u; a_=Q('squadra','cougar')-.08; b_=Q('squadra','wolf')-.08; e_=max(a_+.55,d_-1.56); metti(u,colpo(50,.8),.35); metti(u+a_,colpo(56,.8),.50); soffia(1,u+a_+.05,.26); metti(u+b_,colpo(48,.8),.50); ringh(1,u+b_+.05,.26); [metti(u+e_+.52*k,ping(f_,.30),.16) for k,f_ in enumerate((660,660,880))]; [metti(u+e_+.52*k,colpo(70,.3),.30) for k in range(3)]
u=A['lupo']; nev(u+.05,B['lupo']-.15,.50/.74/2,.11); corsat(u+.05,B['lupo']-.15,.50/.74/2,.10); metti(u+Q('lupo','marathon')-.1,ping(740,.5),.035); metti(u+Q('lupo','thirty')-.1,colpo(50,.8),.40); [metti(u+Q('lupo','thirty')-.05+.11*k,ping(620+50*k,.10),.030) for k in range(8)]; metti(u+Q('lupo','thirty')+.85,ping(1320,.8),.05)
u=A['ulula']; metti(u+.22,UL1,.20); metti(u+2.35,UL2,.10); metti(u+3.05,UL3[:int(2.2*hz)]*np.linspace(1,0,int(2.2*hz))**.6,.30); metti(u+Q('ulula','six')-.1,ping(1180,.7),.045)
u=A['puma']; nev(u+.1,B['puma']-.2,.29,.10); soffia(0,u+.05,.20); metti(u+Q('puma','biggest')-.45,frusta(.5),.16); metti(u+Q('puma','biggest')-.05,colpo(56,.7),.40); metti(u+Q('puma','biggest')-.05,ping(1180,.6),.045)
u=A['salto']; tl=Q('salto','straight')-.30; ta=tl+1.25; metti(u+tl-.55,scricchio(.5),.06); metti(u+tl,colpo(70,.6),.70); metti(u+tl,fruscio(.5,400,3600,.12),.40); metti(u+tl+.05,frusta(.95),.42); [metti(u+tl+.15+.11*k,ping(520+70*k,.10),.028) for k in range(8)]; tonfot(u+ta,.80); metti(u+ta+.01,fruscio(.5,900,4200,.1),.30); metti(u+ta+.05,ping(1320,.9),.055)
u=A['scontro']; tl=Q('scontro','leaps')-.46; tb=Q('scontro','lands')+.12; tc=Q('scontro','charges')-.30; metti(u+.1,colpo(38,1.8),.42); ringh(2,u+.15,.28); ringh(1,u+tc,.34); tp=tb-2.75/(IV*.86); corsat(u+tp,u+tb-.06,.20,.42); nev(u+tp,u+tb-.06,.15,.14); soffia(2,u+tl-.55,.28); metti(u+tl,fruscio(.35,500,3600,.15),.34); metti(u+tl+.05,frusta(tb-tl),.55); botta(u+tb,1.2); morso(u+tb,.7); tonfot(u+tb+.24,.95); metti(u+tb+.15,frusta(.5),.32); tonfot(u+tb+.72,.55); striscia(u+tb+.3,u+tb+1.0,.12); ringh(3,u+tb+1.0,.26)
u=A['lotta']; tu=Q('lotta','gets'); tm=Q('lotta','back')+.03; h1=Q('lotta','left')+.03; h2=Q('lotta','right')+.27; h3=Q('lotta','right')+1.02; metti(u+tu-.40,fruscio(.5,300,2600,.5),.32); corsat(u+tm-.45,u+tm-.05,.24,.30); morso(u+tm,1.25); ringh(0,u+tm+.05,.40); [metti(u+tm+.20*k,fruscio(.20,350,3000,.4),.26) for k in range(1,5)]; soffia(5,u+tm+.15,.30); metti(u+tm+.92,frusta(.40),.40); tonfot(u+tm+1.34,.50); nev(u+h1-1.0,u+h1-.35,.18,.12); soffia(3,u+h1-.70,.32); [(metti(u+h-.17,frusta(.20),.44),metti(u+h,schiaffo(),1.0*g),metti(u+h,colpo(66,.7),.80*g),metti(u+h+.01,scatto(),.30*g)) for h,g in((h1,1.),(h2,1.05))]; metti(u+h3-.25,frusta(.28),.55); botta(u+h3,1.35); metti(u+h3,schiaffo(),.6); tonfot(u+h3+.24,1.0); striscia(u+h3+.3,u+h3+.8,.14); nev(u+h3+.9,B['lotta']-.1,.26,.10)
u=A['attacco']; tg=Q('attacco','other')+.02; ringh(1,u+.05,.30); corsat(u+tg-.58,u+tg-.05,.17,.40); corsat(u+tg-.52,u+tg-.05,.19,.34); nev(u+tg-.58,u+tg-.05,.13,.14); metti(u+tg-.45,frusta(.45),.50); botta(u+tg,1.5); metti(u+tg,scatto(),.44); [metti(u+tg+.52+.34*j,schiaffo(),.50+.10*(j%2)) for j in range(7) if u+tg+.52+.34*j<B['attacco']-.05]; [metti(u+tg+.40+.34*j,frusta(.16),.24) for j in range(7) if u+tg+.40+.34*j<B['attacco']-.1]; [metti(u+tg+.52+.68*j,colpo(60,.5),.46) for j in range(4) if u+tg+.52+.68*j<B['attacco']-.1]; soffia(4,u+tg+.35,.28); ringh(2,u+tg+1.1,.32)
u=A['vero']; NN_=[Q('vero',w)-.08 for w in('cougar','puma','mountain')]; tu=Q('vero','same')-.05; tw=Q('vero','world')-.1; tf=Q('vero','forty')-.1; metti(u+.02,ping(330,1.2),.07); [(metti(u+q,colpo(58+6*k,.5),.42),metti(u+q,ping(660+110*k,.35),.05)) for k,q in enumerate(NN_)]; metti(u+tu,frusta(.42),.45); botta(u+tu+.42,.55); metti(u+tu+.42,ping(1320,.8),.05); [metti(u+tf+.09*k,ping(560+45*k,.10),.030) for k in range(9)]; [metti(u+tw+.08*k,ping(f_,.7),.05) for k,f_ in enumerate((660,880,1100,1320))]; metti(u+tw,colpo(50,.8),.40); soffia(6,u+tw+.75,.12)
u=A['vince']; tb=Q('vince','cougar')-.04; tp=Q('vince','pack')-.55; tr=Q('vince','run')-.12; [metti(u+.10+j*.34,schiaffo(),.46) for j in range(3)]; [metti(u+.10+j*.34,colpo(56,.4),.36) for j in range(3)]; ringh(1,u+.1,.24); metti(u+tb-.26,frusta(.28),.50); botta(u+tb,1.5); metti(u+tb,schiaffo(),.7); metti(u+tb+.06,frusta(.70),.46); tonfot(u+tb+.80,1.05); [metti(u+tb+.10+.06*k,ping(f_,.6),.05) for k,f_ in enumerate((660,880,1320))]; corsat(u+tp+.05,u+tp+.75,.15,.34); nev(u+tp+.05,u+tp+.75,.12,.12); ringh(0,u+tp+.45,.34); ringh(3,u+tp+.75,.28); soffia(1,u+tp+.55,.24); corsat(u+tr,u+tr+1.2,.17,.36); nev(u+tr,u+tr+1.3,.14,.14); z_=max(.5,B['vince']-u-tr-.95); metti(u+tr+.95,sfuma(BRANCO[:int(z_*hz)],.15,.25),.26)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
