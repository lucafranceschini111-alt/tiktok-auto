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
# capodoglio vero, Hawaii (NOAA / U.S. Navy, progetto SanctSound, doi 10.25921/saca-sp25, dati pubblici); movimenti sott'acqua, tuffo e bolle veri CC0 (Freesound 484187 Tim_Verberne, 67882 gyzhor, 208816 felix.blume)
def leggi(f,lo): y,_=sf.read(f); return sosfilt(butter(4,lo,'high',fs=hz,output='sos'),y)
c1,c2,c3=leggi('capo_1.wav',1100),leggi('capo_2.wav',1100),leggi('capo_3.wav',1000); mo,tu,bo_=leggi('v_mossa.wav',50),leggi('v_tuffo.wav',45),leggi('v_bolle.wav',120)
def ritaglia(y,t0,a=.012,b=.11):
    q=y[int((t0-.03)*hz):int((t0+.05)*hz)]; p=int((t0-.03)*hz)+int(np.argmax(abs(q))); x=y[p-int(a*hz):p+int(b*hz)].copy(); n=np.arange(len(x))/hz; x*=np.clip(n/.004,0,1)*np.exp(-np.maximum(0,n-a-.03)*38); return x/np.max(abs(x))
CLIC=[ritaglia(c1,q) for q in(1.33,2.19,3.03,3.85,4.67)]; CORTO=[ritaglia(c2,q,.006,.05) for q in(.68,.74,.82,.92,1.04,1.14,1.26,1.38)]
def corpo(x,g=.6): # un po' di pancia: la stessa registrazione vera anche un'ottava e due piu' sotto
    n=len(x); a=np.interp(np.arange(2*n)/2,np.arange(n),x); b=np.interp(np.arange(3*n)/3,np.arange(n),x); o=np.zeros(3*n); o[:n]+=x; o[:2*n]+=g*a; o[:3*n]+=g*.7*b; return norm(o)
def eco_mare(x,k=6,rit=.13,q=.52): return eco(x,k,rit,q)
def clik(t,g,i=0,riv=5): metti(t,eco_mare(corpo(CLIC[i%5]),riv),g)
def coda(t,g): [metti(t+q,eco_mare(corpo(CORTO[i],.4),4,.10,.45),g) for i,q in enumerate((0,.06,.14,.24,.36,.46,.58,.70))]
def ronzio(t,g,d=1.15,inizio=2.10): x=c3[int(inizio*hz):int((inizio+d)*hz)].copy(); n=np.arange(len(x))/hz; x*=np.clip(np.minimum(n/.05,(d-n)/.08),0,1); metti(t,eco_mare(norm(np.sign(x)*np.maximum(0,abs(x)-.018)),3,.09,.35),g)
def mossa(t,g,i=0): a=int(3*(i%15)*hz); x=mo[a:a+int(1.05*hz)].copy(); n=np.arange(len(x))/hz; metti(t-.12,norm(x*np.clip(np.minimum(n/.03,(1.05-n)/.2),0,1)),g)
def botto(t,g,b=1.9): x=tu[:int(b*hz)].copy(); metti(t-.02,norm(x*np.clip((b-np.arange(len(x))/hz)/.8,0,1)),g)
def gorgoglio(t,d,g,i=9.4): x=bo_[int(i*hz):int((i+d)*hz)].copy(); n=np.arange(len(x))/hz; metti(t,norm(x*np.clip(np.minimum(n/.12,(d-n)/.25),0,1)),g)
def tonfo(): return colpo(46,1.2)
Q=quando
for s_ in A: rombo(A[s_],B[s_],.13)
[sciame(q,5,.6,.022) for q in np.arange(1.5,D-2,2.7)]
u=A['chi']; botto(u+.17,.85,1.2); metti(u+.17,colpo(48,1.1),.95); metti(u+.20,schiaffo(),.45); mossa(u+.35,.42,11); gorgoglio(u+.3,1.3,.24,9.4); mossa(u+.93,.55,5); metti(u+.93,fruscio(.5,120,1500,.6),.38); botto(u+1.43,.70,1.0); metti(u+1.43,colpo(44,1.2),.85); metti(u+1.93,colpo(42,1.3),.45); coda(u+2.05,.34); clik(u+3.0,.24,1)
u=A['balena']; mossa(u+.3,.22,0); metti(u+.2,colpo(40,1.2),.32); clik(u+1.35,.22,0); clik(u+2.05,.22,2); metti(u+Q('balena','eighteen')-.1,ping(880,.5),.05); mossa(u+3.9,.20,2)
u=A['sonar']; tb=Q('sonar','total')-.08; [clik(u+.12+j*.30,.50-.02*j,j,4) for j in range(6)]; metti(u+tb,ping(220,1.3),.07); [clik(u+tb+.10+j*.38,.40,j,7) for j in range(6)]; [metti(u+tb+1.55+j*.38,filt(corpo(CLIC[j%5]),hi=2600),.16) for j in range(4)]
u=A['calamaro']; mossa(u+.2,.34,4); gorgoglio(u+.9,1.3,.12); mossa(u+1.5,.30,5); metti(u+Q('calamaro','twelve')-.1,ping(880,.5),.05); [metti(u+Q('calamaro','eight')-.05+j*.05,bolla(420+70*j,.08),.08) for j in range(8)]; mossa(u+Q('calamaro','two')-.05,.42,6); mossa(u+4.5,.22,7)
u=A['occhio']; metti(u+.1,ping(300,1.2),.07); metti(u+Q('occhio','big')-.1,ping(660,.5),.05); gorgoglio(u+.3,1.4,.07,17.); tw=Q('occhio','see')-.35; metti(u+tw,colpo(38,1.6),.42); [clik(u+tw+.1+j*(.42-.05*j),.18+.05*j,j,5) for j in range(6)]; mossa(u+tw+1.1,.26,8)
u=A['ventose']; [metti(u+.25+j*.33,bolla(300+60*(j%4),.12),.13) for j in range(11)]; gorgoglio(u+.4,2.2,.10,25.8); metti(u+Q('ventose','ring')-.1,scatto(),.20); metti(u+Q('ventose','teeth')-.05,ping(1320,.5),.04)
u=A['scontro']; ta=Q('scontro','charges')-.05; tg=Q('scontro','grabs')-.02; [clik(u+.15+j*.38,.24,j,5) for j in range(4)]; ronzio(u+tg-1.15,.42); mossa(u+ta,.50,9); metti(u+ta,colpo(36,1.8),.42); mossa(u+tg-.35,.46,10); botto(u+tg,.85); metti(u+tg,colpo(48,1.3),.95); metti(u+tg+.03,schiaffo(),.45); [mossa(u+tg+.45+j*.48,.44,11+j) for j in range(4)]; gorgoglio(u+tg+.3,1.8,.26,9.4); [metti(u+tg+.25+j*.17,bolla(260+40*(j%5),.10),.14) for j in range(9)]; coda(u+tg+.75,.34)
u=A['lotta']; ts=Q('lotta','shakes')-.02; tl=ts+.50; ti=Q('lotta','vanishes')+.12; [mossa(u+.05+j*.42,.40,j) for j in range(4)]; [metti(u+.12+j*.42,colpo(70,.35),.34) for j in range(4)]; [metti(u+.10+j*.21,scatto(),.13) for j in range(8)]; coda(u+.55,.36); gorgoglio(u,ts,.20,2.0); mossa(u+ts-.05,.60,5); metti(u+ts-.05,fruscio(.6,120,1500,.6),.42); botto(u+tl,.80); metti(u+tl,colpo(44,1.3),.90); mossa(u+tl+.25,.44,7); ronzio(u+tl+.45,.26,.7,2.3); metti(u+ti,fruscio(1.4,90,1100,.12),.60); metti(u+ti,colpo(52,1.),.44); gorgoglio(u+ti+.1,2.0,.30,10.0); mossa(u+ti+1.0,.24,3)
u=A['attacco']; tq=Q('attacco','hear')-.25; to=Q('attacco','opens')-.10; tb=Q('attacco','bites')-.02; [clik(u+tq+j*.20,.46,j,4) for j in range(5)]; ronzio(u+tb-1.12,.55); mossa(u+to,.55,12); metti(u+to,fruscio(tb-to,100,1700,.85),.45); botto(u+tb,1.0); metti(u+tb,colpo(42,1.6),1.1); metti(u+tb,scatto(),.62); metti(u+tb+.02,schiaffo(),.45); [mossa(u+tb+.30+j*.40,.50-.05*j,j+2) for j in range(4)]; [metti(u+tb+.35+j*.40,colpo(64,.4),.42-.06*j) for j in range(4)]; gorgoglio(u+tb+.15,2.0,.32,9.6); coda(u+tb+1.15,.42)
u=A['vince']; tr=Q('vince','sperm')-.02; mossa(u+.2,.28,6); metti(u+tr,colpo(48,1.4),.50); [metti(u+tr+.06*k,ping(f_,.6),.045) for k,f_ in enumerate((660,880,1320))]; coda(u+tr+1.0,.42); clik(u+tr+1.95,.34,3)
u=A['vero']; ts=Q('vero','only')-.18; q=Q('vero','scars')-.12; metti(u+.02,ping(330,1.2),.06); x=tt(ts); metti(u,filt(np.sin(2*np.pi*58*x)+.5*np.sin(2*np.pi*116*x+.4)+.3*np.sin(2*np.pi*174*x),hi=400)*(.75+.25*np.sin(2*np.pi*9*x))*np.clip(np.minimum(x/.3,(ts-x)/.25),0,1),.05); [metti(u+.7+j*1.15,eco(ping(1180,.6),4,.21,.45),.055) for j in range(2)]; clik(u+1.9,.14,1); mossa(u+ts,.28,8); [metti(u+q+j*.16,ping(700+90*j,.4),.05) for j in range(5)]; coda(u+ts+.55,.26)
u=A['fine']; mossa(u+.1,.24,9); coda(u+1.95,.36); metti(u+1.9,colpo(42,1.2),.30)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
