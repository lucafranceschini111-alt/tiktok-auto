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
bv,_=sf.read('barriti.wav')
VERI=dict(lungo=(7.27,8.95),largo=(10.66,12.10),pieno=(14.62,15.72),acuto=(16.33,16.98),doppio=(18.28,19.05),secco=(19.52,20.25),forte=(20.38,21.22),netto=(22.66,23.42),alto=(24.08,25.20),deciso=(27.48,28.42),grande=(30.33,31.45),breve=(34.15,34.92))
def barrito(n):
    """barrito vero (archivio USC, CC0, Freesound 437973): solo pulito, con un filo di aria aperta"""
    a,b=VERI[n]; y=bv[int(a*hz):int(b*hz)].copy(); x=np.arange(len(y))/hz; y=y*np.clip(np.minimum(x/.012,(x[-1]-x)/.12),0,1); y=y+.35*filt(y,180,900); y=y/np.sqrt(np.mean(y**2)); y=np.tanh(y*.42)/.42; o=np.zeros(len(y)+int(.7*hz)); o[:len(y)]=y
    for r_,g_ in((.061,.16),(.113,.11),(.187,.075),(.29,.045),(.41,.025)): k=int(r_*hz); o[k:k+len(y)]+=filt(y,hi=2600)*g_
    return o*.30
def brontolio(d=1.4,f=26): x=tt(d); u=x/d; ph=2*np.pi*np.cumsum(f*(1+.15*np.sin(np.pi*u))*np.ones(len(x)))/hz; return norm(filt(sum(np.sin(k*ph)/k**.8 for k in range(1,14)),45,420)*np.sin(np.pi*u)**.7)
def sbuffo(d=.55): x=tt(d); u=x/d; return norm(filt(r.normal(0,1,len(x)),350,3600)*(np.exp(-((u-.18)/.10)**2)+.7*np.exp(-((u-.55)/.16)**2))+.4*ruggito(d,58)*np.sin(np.pi*u))
passo=lambda t0,g=.42: (metti(t0,colpo(46,.5),g),metti(t0,fruscio(.2,200,1300,.2),g*.25))
Q=quando
for s_ in A: vento(A[s_],B[s_],.020); grilli(A[s_]+.2,B[s_]-.3,.010 if s_ in LAVA else .006)
def galoppo(t0,t1,T,g):
    q=t0
    while q<t1: [metti(q+k*T,colpo(70+8*j,.22),g*(1-.12*j)) for j,k in enumerate((0,.14,.5,.64))]; metti(q,fruscio(.18,300,1500,.2),g*.3); q+=T
metti(A['chi']+.08,barrito('lungo'),.42); metti(A['chi']+1.75,sbuffo(.6),.20)
u=A['ele']; [passo(u+q,.36) for q in np.arange(-.05,B['ele']-u-.2,.3625) if q>0]; metti(u+Q('ele','seven')-.05,ping(880,.5),.045); metti(u+Q('ele','seven')-.05,colpo(48,.8),.35); uccello(u+1.6,.03)
u=A['tro']; tl=Q('tro','lift'); th=Q('tro','forty'); [metti(u+th+k*.07,ping(600+k*55,.12),.025) for k in range(14)]; metti(u+.1,soffio(.9),.10); metti(u+tl-.40,legno(),.16); metti(u+tl-.02,scricchio(.9),.16); metti(u+Q('tro','two')-.05,ping(980,.5),.045); metti(u+Q('tro','kilos')+.15,barrito('pieno'),.42)
u=A['zanne']; tn=Q('zanne','never'); [metti(u+Q('zanne','giant')+k*.21,ping(520+k*45,.25),.030) for k in range(12)]; metti(u+tn,ping(1250,.8),.045)
u=A['rin']; tc=Q('rin','charges')-.10; [passo(u+q,.18) for q in np.arange(.05,tc,.25)]; metti(u+.1,sbuffo(.6),.24); metti(u+Q('rin','two')-.05,ping(880,.5),.045); metti(u+tc-.05,sbuffo(.5),.30); galoppo(u+tc,B['rin']-.1,.42,.34)
u=A['corno']; metti(u+.2,sbuffo(.6),.18); metti(u+Q('corno','one')-.1,ping(1050,.6),.05); metti(u+Q('corno','keratin')-.05,ping(700,.6),.05); metti(u+Q('corno','keratin')-.05,legno(),.12); metti(u+Q('corno','nails')-.05,ping(1320,.6),.05); metti(u+3.6,sbuffo(.5),.10)
u=A['scontro']; tc=Q('scontro','rhino')-.06; tg=Q('scontro','but')-.02; ta=tg+.62; metti(u+.35,sbuffo(.6),.26); [metti(u+q,fruscio(.22,250,1500,.3),.12) for q in(.3,.75)]; metti(u+tc,sbuffo(.5),.34); galoppo(u+tc,u+ta-.15,.42,.42); metti(u+tg+.05,barrito('grande'),.68); metti(u+tg+1.22,barrito('netto'),.50); metti(u+ta-.25,fruscio(.7,250,2200,.3),.34); metti(u+ta+.55,sbuffo(.6),.26)
u=A['lotta']; tb=Q('lotta','swings')+.30; tk=Q('lotta','tusks')-.02; tp=Q('lotta','push')-.02; metti(u+.02,sbuffo(.5),.34); galoppo(u+.02,u+tb-.2,.42,.42); metti(u+tb-.1,fruscio(.5,250,2200,.3),.34); metti(u+tb+.05,sbuffo(.5),.34); metti(u+tk,colpo(58,.9),.80); metti(u+tk,legno(),.60); metti(u+tk+.06,scricchio(.75),.22); metti(u+tk+.05,barrito('forte'),.52); metti(u+tp,colpo(46,1.0),.70); metti(u+tp,fruscio(1.1,250,2000,.25),.38); [passo(u+tp+k*.22,.42) for k in range(4)]; metti(u+tp+.30,sbuffo(.6),.36)
u=A['attacco']; tl=Q('attacco','lowers')-.05; tp=Q('attacco','pushes')+.02; [metti(u+q,ping(f_,.4),.045) for q,f_ in((.15,700),(.55,980))]; [passo(u+tp-.72+k*.185,.46) for k in range(4)]; metti(u+tp-.6,barrito('secco'),.44); metti(u+tp,colpo(42,1.3),.95); metti(u+tp,schiaffo(),.5); metti(u+tp+.05,sbuffo(.6),.40); metti(u+tp+.10,fruscio(1.0,250,2000,.25),.34); metti(u+tp+.78,colpo(52,1.0),.75); metti(u+tp+1.15,barrito('deciso'),.60)
u=A['vince']; tr=Q('vince','elephant')-.02; galoppo(u+.05,u+tr,.42,.10); metti(u+tr,colpo(44,1.6),.50); metti(u+tr+.30,barrito('lungo'),.90)
u=A['vero']; ty=Q('vero','young')-.05; tk=Q('vero','killed')-.03; tr=Q('vero','rangers')-.10; ts=Q('vero','attacks')-.12; metti(u+.02,ping(330,1.2),.06); [passo(u+q,.16) for q in np.arange(.1,ty,.28)]; metti(u+ty,barrito('acuto'),.42); galoppo(u+ty,u+tr-.1,.42,.24); metti(u+tk,barrito('doppio'),.40); metti(u+tk,colpo(50,1.),.30); [passo(u+tr+q,.40) for q in np.arange(.02,ts-tr,.24)]; metti(u+tr+.05,barrito('breve'),.40); metti(u+ts,ping(660,.6),.05); metti(u+ts+.12,ping(990,.8),.05); uccello(u+ts+.3,.035)
metti(A['fine']+.1,sbuffo(.6),.12); metti(A['fine']+1.8,barrito('largo'),.55)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
