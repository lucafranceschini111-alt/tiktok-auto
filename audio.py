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
# registrazioni vere, tutte CC0 (Freesound): soffi di una donnola o lontra (stackpool 23142), ghiaccio (ecfike 177223, timbreknight 342546), ossa e carote
def vera(n,a=0,b=None): x,h=sf.read(f'veri/{n}.wav'); x=x if x.ndim==1 else x.mean(1); return x[int(a*h):int(b*h) if b else None]
def sfuma(x,e=.05,u=.15): t_=np.arange(len(x))/hz; return x*np.clip(np.minimum(t_/e,(t_[-1]-t_)/u),0,1)
DON=vera('donnola'); BU=((4.66,5.36),(7.26,8.05),(9.32,9.95),(11.55,12.35),(13.35,13.97),(16.85,17.52),(17.66,18.35),(21.88,22.15),(23.15,23.72),(26.65,27.68),(28.88,29.42),(47.25,48.02))
def _b(k): a_,b_=BU[k%len(BU)]; return DON[int(a_*hz):int(b_*hz)]
def ringh(k,t,g): metti(t,norm(sfuma(filt(_b(k),500,9000),.02,.14)),g)   # tasso del miele
def lento(x,q): return np.interp(np.arange(0,len(x)-1,1/q),np.arange(len(x)),x)
def soffia(k,t,g): metti(t,norm(sfuma(filt(lento(_b(k+5),1.75),160,5200),.03,.22)),g)   # ghiottone: lo stesso soffio, piu' grave
CA_=vera('carote'); OS_=vera('crack'); CR_=vera('crunch'); G2_=vera('ghiaccio2'); G3_=vera('ghiaccio3')
def colpi_di(x,n=6,d=.30):
    e=np.convolve(abs(x),np.ones(480)/480,'same'); o=[]; e=e.copy()
    for _ in range(n): i=int(e.argmax()); o.append(norm(sfuma(x[max(0,i-900):i+int(d*hz)],.004,.10))); e[max(0,i-int(.3*hz)):i+int(.3*hz)]=0
    return o
SNAP=colpi_di(CA_,5); OSSA=colpi_di(OS_,2,.5); GHI=colpi_di(G2_,2,.5)+colpi_di(G3_,4,.5)
def tonfot(t,g): metti(t,tonfo(),.80*g); metti(t+.01,fruscio(.55,240,2600,.12),.34*g)
def corsat(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q,colpo(104+10*(k%3),.15),g*r.uniform(.8,1.1)); metti(q,fruscio(.13,600,3600,.2),g*.5); q+=T*(.3 if k%2 else .7); k+=1
def fog(t0,t1,T,g):
    q=t0
    while q<t1: metti(q,fruscio(.20,1200,6500,.3),g*r.uniform(.7,1.1)); q+=T
for s_ in A: vento(A[s_],B[s_],.046)
for s_ in('tasso','vero'): grilli(A[s_]+.1,B[s_]-.1,.012)
for s_ in('chi','scontro','vince'): uccello(A[s_]+(2.1 if s_=='chi' else .35 if s_=='scontro' else 3.0),.030)
u=A['chi']; metti(u+.02,frusta(.36),.50); soffia(0,u+.02,.26); botta(u+12/30,1.15); morso(u+12/30,.6); tonfot(u+12/30+.24,.55); metti(u+29/30+.10,frusta(.30),.50); metti(u+(29+12)/30,schiaffo(),.95); metti(u+(29+12)/30,colpo(70,.6),.80); metti(u+1.93,colpo(42,1.2),.48); metti(u+1.93,frusta(.35),.22); ringh(1,u+2.20,.20)
u=A['squadra']; d_=B['squadra']-u; a_=Q('squadra','wolverine')-.08; b_=Q('squadra','badger')-.35; e_=max(a_+.55,d_-1.56); metti(u,colpo(50,.8),.35); metti(u+a_,colpo(50,.8),.50); soffia(3,u+a_+.05,.24); metti(u+b_,colpo(58,.8),.50); ringh(3,u+b_+.05,.20); [metti(u+e_+.52*k,ping(f_,.30),.16) for k,f_ in enumerate((660,660,880))]; [metti(u+e_+.52*k,colpo(70,.3),.30) for k in range(3)]
u=A['tasso']; tf=Q('tasso','fearless')-.08; fog(u+.05,u+tf-.2,.24,.10); metti(u+Q('tasso','guinness')-.1,ping(740,.5),.04); metti(u+tf-.25,frusta(.3),.30); metti(u+tf,colpo(54,.8),.50); ringh(9,u+tf+.02,.30); [metti(u+tf+.08*k,ping(f_,.7),.05) for k,f_ in enumerate((660,880,1100,1320))]; ringh(4,u+tf+1.10,.18)
u=A['pelle']; tn=Q('pelle','neck')-.05; ts=Q('pelle','spins')-.10; tb=Q('pelle','bites')-.06; metti(u+tn-.12,frusta(.25),.40); metti(u+tn+.05,schiaffo(),.45); ringh(5,u+tn+.12,.24); [(metti(u+ts+.24*k,frusta(.24),.32),metti(u+ts+.24*k+.1,fruscio(.22,300,2600,.4),.26)) for k in range(9) if ts+.24*k<tb-.3]; ringh(6,u+ts+.5,.18); ringh(8,u+ts+1.35,.18); metti(u+tb-.24,frusta(.30),.50); morso(u+tb,1.0); ringh(1,u+tb+.10,.34); [metti(u+tb+.34*k,SNAP[k%5],.24) for k in(1,2)]
u=A['ghio']; ts=Q('ghio','smell')-.20; tb=Q('ghio','buried')-.35; neve(u+.05,u+ts+.2,.27,.11); metti(u+.02,colpo(50,.7),.35); [metti(u+ts+.15+.17*k,norm(filt(r.normal(0,1,int(.11*hz)),900,4200)*np.hanning(int(.11*hz))),.085) for k in range(5)]; metti(u+tb,frusta(1.0),.36); metti(u+tb+1.05,colpo(44,1.0),.42); [metti(u+tb+.55+.22*k,ping(520+60*(k%8),.16),.034) for k in range(11) if tb+.55+.22*k<B['ghio']-u-.1]
u=A['morso']; tc=Q('morso','frozen')-.02; tb=Q('morso','bone')+.06; metti(u+tc-.45,frusta(.4),.34); soffia(7,u+.1,.14); metti(u+tc,GHI[0],.62); metti(u+tc+.02,GHI[2],.50); metti(u+tc,ghiaccio(),.45); metti(u+tc,colpo(64,.8),.70); [metti(u+tc+.18+.13*k,GHI[2+k%4][:int(.3*hz)],.16*.8**k) for k in range(4)]; [metti(u+tc+.55+.20*k,fruscio(.18,350,3000,.4),.18) for k in range(5) if tc+.55+.2*k<tb-.3]; metti(u+tb-.20,frusta(.2),.28); metti(u+tb,OSSA[0],.80); metti(u+tb+.01,legno(),.55); metti(u+tb,colpo(70,.6),.60); [metti(u+tb+.42+.12*k,colpo(90,.25),.26) for k in(0,1)]; metti(u+tb+.5,CR_[:int(.5*hz)]/max(abs(CR_[:int(.5*hz)])),.14)
u=A['scontro']; tl=Q('scontro','leaps')-.30; tb=Q('scontro','lands')+.10; tc=Q('scontro','charges')-.30; metti(u+.1,colpo(38,1.8),.42); soffia(4,u+.25,.20); ringh(9,u+tc,.28); ringh(2,u+tc+1.0,.20); tp=tb-.58; corsat(u+tp,u+tb-.06,.20,.42); soffia(1,u+tl-.55,.24); metti(u+tl,fruscio(.35,500,3600,.15),.34); metti(u+tl+.05,frusta(tb-tl),.55); botta(u+tb,1.2); morso(u+tb,.7); ringh(7,u+tb+.02,.30); tonfot(u+tb+.24,.95); metti(u+tb+.15,frusta(.5),.32); tonfot(u+tb+.66,.60); striscia(u+tb+.3,u+tb+1.0,.12); soffia(6,u+tb+1.0,.24)
u=A['lotta']; tu=Q('lotta','twists'); tm=Q('lotta','back')+.03; h1=Q('lotta','left')+.03; h2=Q('lotta','right')+.27; h3=Q('lotta','right')+1.02; soffia(2,u+.15,.18); metti(u+tu-.12,frusta(.45),.40); metti(u+tu,fruscio(.5,300,2600,.5),.30); corsat(u+tm-.40,u+tm-.05,.18,.28); morso(u+tm,1.25); ringh(3,u+tm+.05,.36); [metti(u+tm+.20*k,fruscio(.20,350,3000,.4),.26) for k in range(1,5)]; soffia(5,u+tm+.20,.26); metti(u+tm+.92,frusta(.40),.40); tonfot(u+tm+1.34,.55); fog(u+h1-1.0,u+h1-.35,.18,.14); soffia(3,u+h1-.70,.28); [(metti(u+h-.17,frusta(.20),.44),metti(u+h,schiaffo(),1.0*g),metti(u+h,colpo(66,.7),.80*g),metti(u+h+.01,scatto(),.30*g)) for h,g in((h1,1.),(h2,1.05))]; ringh(7,u+h1+.06,.22); ringh(8,u+h2+.06,.22); metti(u+h3-.25,frusta(.28),.55); botta(u+h3,1.35); metti(u+h3,schiaffo(),.6); tonfot(u+h3+.26,1.0); tonfot(u+h3+.62,.6); ringh(0,u+h3+.95,.24)
u=A['attacco']; tg=Q('attacco','each')+.10; tr=Q('attacco','roll')-.10; ringh(1,u+.02,.26); corsat(u+tg-.58,u+tg-.05,.17,.40); corsat(u+tg-.52,u+tg-.05,.19,.34); metti(u+tg-.45,frusta(.45),.50); botta(u+tg,1.5); metti(u+tg,scatto(),.44); soffia(4,u+tg+.15,.26); metti(u+tg+.42,schiaffo(),.50); metti(u+tr,frusta(.4),.44)
q=tr+.35; k=0
while u+q<B['attacco']-.12: metti(u+q,tonfo(),.50); metti(u+q,schiaffo(),.38); metti(u+q+.06,fruscio(.34,350,3600,.35),.34); (ringh if k%2 else soffia)(k+2,u+q+.08,.24); q+=.42; k+=1
striscia(u+tr+.2,B['attacco']-.05,.14)
u=A['vero']; N_=[Q('vero','monsters')-.10,Q('vero','same')-.10,Q('vero','tiny')-.15]; tw=Q('vero','weasel')-.10; metti(u+.02,ping(330,1.2),.07); metti(u+N_[0],colpo(50,.7),.50); ringh(3,u+N_[0]+.03,.18); soffia(0,u+N_[0]+.05,.20); metti(u+N_[1],ping(880,.6),.06); [metti(u+N_[2]-1.2+.11*k,norm(filt(r.normal(0,1,int(.05*hz)),900,5000)*np.exp(-tt(.05)*70)),.10) for k in range(10)]; metti(u+N_[2],ping(1180,.5),.05); [metti(u+tw+.08*k,ping(f_,.7),.05) for k,f_ in enumerate((880,1100,1320,1760))]; metti(u+tw,colpo(60,.5),.30)
u=A['vince']; tb=Q('vince','wolverine')-.04; tu=Q('vince','gets')-.20; td=Q('vince','did')-.10; [metti(u+.10+j*.34,schiaffo(),.46) for j in range(3)]; [metti(u+.10+j*.34,colpo(56,.4),.36) for j in range(3)]; ringh(1,u+.1,.20); metti(u+tb-.26,frusta(.28),.50); botta(u+tb,1.5); metti(u+tb,schiaffo(),.7); metti(u+tb+.06,frusta(.70),.46); tonfot(u+tb+.80,1.05); [metti(u+tb+.10+.06*k,ping(f_,.6),.05) for k,f_ in enumerate((660,880,1320))]; soffia(4,u+tb+1.0,.30); metti(u+tu-.02,frusta(.3),.36); metti(u+tu+.30,colpo(80,.3),.40); [metti(u+tu+.36+.12*k,fruscio(.14,500,4200,.4),.24) for k in range(5)]; soffia(2,u+tu+.24,.14); ringh(9,u+tu+.98,.34); fog(u+tu+1.05,u+td+.4,.20,.12); ringh(3,min(u+td+.35,B['vince']-.85),.30)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
