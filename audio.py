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
cv,_=sf.read('cobra_vero.wav'); pv,_=sf.read('versi_piccoli.wav')
# cobra vero (Freesound 423454, florianreichelt, CC0); per la mangusta versi veri di un piccolo carnivoro (616622, TRP, CC0), alzati del 18%
SOFFI=dict(scatto=(1.02,2.18),sale=(5.35,7.08),largo=(9.45,11.55),pieno=(13.90,16.02),fine=(6.35,7.08),corto=(10.75,11.55),breve=(15.25,16.02))
GRIDA={k:(a/1.18,b/1.18) for k,(a,b) in dict(tre=(.66,1.86),uno=(.66,.98),ringhia=(5.22,6.05),sale=(7.08,8.28),secco=(15.38,15.80),quattro=(35.46,37.42),due=(43.0,43.62),tris=(43.0,43.98),doppio=(48.14,49.02),lungo=(26.90,27.50)).items()}
def aria(y,g=1.):
    o=np.zeros(len(y)+int(.6*hz)); o[:len(y)]=y
    for r_,g_ in((.047,.14),(.093,.10),(.161,.07),(.26,.04)): k=int(r_*hz); o[k:k+len(y)]+=filt(y,hi=3000)*g_*g
    return o
def vero(V_,S_,n,sf_=.10,dr=.5):
    a,b=S_[n]; y=V_[int(a*hz):int(b*hz)].copy(); x=np.arange(len(y))/hz; y*=np.clip(np.minimum(x/.008,(x[-1]-x)/sf_),0,1); e=np.sort(abs(y))[-len(y)//4:]; y=y/np.sqrt(np.mean(e**2)); return aria(np.tanh(y*dr)/dr)*.24
soffia=lambda n:vero(cv,SOFFI,n,.16)
grida=lambda n:vero(pv,GRIDA,n,.05)
Q=quando
for s_ in A: vento(A[s_],B[s_],.018); grilli(A[s_]+.2,B[s_]-.3,.010 if s_ in LAVA else .007)
def zampette(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q,colpo(150+20*(k%3),.10),g*r.uniform(.8,1.1)); metti(q,fruscio(.09,700,3800,.2),g*.45); q+=T*(.42 if k%2 else .58); k+=1
def strisciata(t0,t1,g): x=tt(max(.3,t1-t0)); y=norm(filt(r.normal(0,1,len(x)),500,3200)*(.45+.55*np.sin(2*np.pi*.85*x)**2)); metti(t0,y*np.clip(np.minimum(x/.2,(x[-1]-x)/.2),0,1),g)
frusta=lambda:fruscio(.26,500,5200,.35)
metti(A['chi']+.02,soffia('pieno'),.42); metti(A['chi']+1.95,grida('uno'),.34)
u=A['cob']; strisciata(u,B['cob'],.13); metti(u+.9,soffia('corto'),.22); metti(u+Q('cob','eighteen')-.05,ping(880,.5),.045); uccello(u+2.2,.03)
u=A['occhi']; tl=Q('occhi','lift')-.1; tk=Q('occhi','look')-.1; strisciata(u+tl,u+tl+1.3,.18); metti(u+tl+.75,fruscio(.5,300,2200,.4),.18); metti(u+Q('occhi','third')-.1,ping(700,.5),.045); metti(u+tk+.35,soffia('largo'),.30)
u=A['ven']; te=Q('ven','elephant')-.1; tw=Q('ven','twenty')-.05; metti(u+.15,soffia('scatto'),.50); [metti(u+tw+k*.035,ping(520+k*28,.10),.022) for k in range(20)]; [metti(u+q,bolla(900,.10),.05) for q in np.arange(1.1,te,.62)]; metti(u+te,colpo(48,1.),.45); metti(u+te+.35,soffia('corto'),.26)
u=A['man']; tc=Q('man','insanely')-.12; zampette(u+.05,u+tc,.26,.10); metti(u+.35,grida('ringhia'),.24); metti(u+Q('man','less')-.05,ping(880,.5),.045); metti(u+tc-.02,frusta(),.20); zampette(u+tc,B['man']-.1,.135,.17); metti(u+tc+.85,grida('due'),.28)
u=A['scudo']; tv=Q('scudo','cobra')-.1; ti=Q('scudo','immune')-.15; th=Q('scudo','hard')-.1; metti(u+.2,fruscio(.4,400,2600,.4),.12); [metti(u+tv+.55+j*.17,ping((1320,1480,1760,1175)[j%4],.18),.022) for j in range(22) if tv+.55+j*.17<B['scudo']-u-.4]; metti(u+ti,ping(330,.8),.06); metti(u+th,ping(660,.5),.05); metti(u+th+.10,ping(990,.7),.05); metti(u+th+.30,grida('secco'),.34)
u=A['scontro']; ts=Q('scontro','strikes')+.12; zampette(u+.05,u+ts-.3,.17,.12); metti(u+.10,soffia('sale'),.34); metti(u+.95,grida('ringhia'),.24); metti(u+ts-.16,frusta(),.42); metti(u+ts-.14,soffia('scatto'),.62); metti(u+ts,colpo(70,.6),.60); metti(u+ts,schiaffo(),.36); metti(u+ts+.03,fruscio(.6,250,2200,.2),.26); metti(u+ts+.37,colpo(120,.2),.26); metti(u+ts+.50,grida('tris'),.44); zampette(u+ts+.5,B['scontro']-.15,.17,.12); metti(u+ts+1.45,soffia('fine'),.30)
u=A['lotta']; t1=Q('lotta','again')+.10; t2=Q('lotta','hit')+.12; tb=Q('lotta','bites')+.05; tj=Q('lotta','jumps')-.05; metti(u+t1-.16,frusta(),.42); metti(u+t1-.14,soffia('scatto'),.54); metti(u+t1,colpo(74,.5),.52); metti(u+t1,schiaffo(),.28); zampette(u+t1+.35,u+t2-.2,.15,.13); metti(u+t2-.16,frusta(),.46); metti(u+t2-.10,soffia('corto'),.44); metti(u+t2,colpo(88,.6),.72); metti(u+t2,schiaffo(),.55); metti(u+t2+.02,fruscio(.5,600,4200,.15),.34); metti(u+t2+.06,grida('lungo'),.46); zampette(u+t2+.45,u+tb-.3,.14,.14); metti(u+tb-.32,frusta(),.36); metti(u+tb-.05,grida('due'),.52); metti(u+tb,colpo(80,.6),.66); metti(u+tb,scatto(),.42); metti(u+tb+.12,soffia('scatto'),.46); [metti(u+tb+.18+k*.18,fruscio(.16,400,2600,.4),.22) for k in range(3)]; metti(u+tj,frusta(),.36); metti(u+tj+.63,colpo(115,.25),.34); metti(u+tj+.70,grida('doppio'),.36); metti(u+tj+.45,soffia('fine'),.30)
u=A['attacco']; ts=Q('attacco','strike')+.10; tg=Q('attacco','grabs')+.02; metti(u+.15,soffia('breve'),.20); zampette(u+.1,u+ts-.3,.18,.12); metti(u+ts-.95,grida('ringhia'),.24); metti(u+ts-.16,frusta(),.38); metti(u+ts-.12,soffia('corto'),.42); metti(u+ts,colpo(76,.5),.50); metti(u+ts,schiaffo(),.26); metti(u+tg-.30,frusta(),.40); metti(u+tg-.08,grida('due'),.50); metti(u+tg,colpo(58,1.0),.92); metti(u+tg,schiaffo(),.55); metti(u+tg,scatto(),.45); metti(u+tg+.06,soffia('scatto'),.56); [metti(u+tg+.24*k,fruscio(.24,300,2400,.35),.30*(1-.07*k)) for k in range(1,9)]; [metti(u+tg+.24*k,colpo(84,.3),.30*(1-.09*k)) for k in range(1,8)]; metti(u+tg+.85,grida('sale'),.46); metti(u+tg+1.35,soffia('fine'),.30)
u=A['vince']; tr=Q('vince','mongoose')-.02; strisciata(u+.1,u+tr+1,.10); metti(u+tr,colpo(48,1.4),.50); [metti(u+tr+.06*k,ping(f_,.6),.045) for k,f_ in enumerate((660,880,1320))]; metti(u+tr+.62,grida('quattro'),.52)
u=A['vero']; tn=Q('vero','scientific')-.12; tm=Q('vero','eater')-.45; te=Q('vero','because')-.10; tk=Q('vero','even',1)-.05; metti(u+.02,ping(330,1.2),.06); metti(u+.9,soffia('sale'),.22); metti(u+Q('vero',"isn't")-.05,colpo(50,.9),.32); metti(u+tn,fruscio(.4),.10); metti(u+tm,soffia('scatto'),.36); strisciata(u+te,u+tk,.12); metti(u+te+.25,soffia('fine'),.22); metti(u+tk+.12,frusta(),.30); metti(u+tk+.38,soffia('pieno'),.44); metti(u+tk+.30,colpo(52,.9),.36)
metti(A['fine']+.15,soffia('corto'),.20); metti(A['fine']+1.88,soffia('scatto'),.40)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
