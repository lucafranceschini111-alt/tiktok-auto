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
CA_=vera('carote'); OS_=vera('crack'); CR_=vera('crunch'); 
def colpi_di(x,n=6,d=.30):
    e=np.convolve(abs(x),np.ones(480)/480,'same'); o=[]; e=e.copy()
    for _ in range(n): i=int(e.argmax()); o.append(norm(sfuma(x[max(0,i-900):i+int(d*hz)],.004,.10))); e[max(0,i-int(.3*hz)):i+int(.3*hz)]=0
    return o
SNAP=colpi_di(CA_,5); OSSA=colpi_di(OS_,2,.5); 
def tonfot(t,g): metti(t,tonfo(),.80*g); metti(t+.01,fruscio(.55,240,2600,.12),.34*g)
def corsat(t0,t1,T,g):
    q=t0; k=0
    while q<t1: metti(q,colpo(104+10*(k%3),.15),g*r.uniform(.8,1.1)); metti(q,fruscio(.13,600,3600,.2),g*.5); q+=T*(.3 if k%2 else .7); k+=1
def fog(t0,t1,T,g):
    q=t0
    while q<t1: metti(q,fruscio(.20,1200,6500,.3),g*r.uniform(.7,1.1)); q+=T
# registrazioni vere CC0 (Freesound): tuffi 469608 436792, esplosione 483276, albero che cade 486263, foresta pluviale 501741, ruscello 507154, sott'acqua 67882
def picco(n,d,pre=.05,da=0.):
    x=vera(n); e=np.convolve(abs(x[int(da*hz):]),np.ones(960)/960,'same'); i=int(e.argmax())+int(da*hz); k=i
    while k>0 and i-k<int(.5*hz) and abs(x[max(0,k-960):k]).max()>.12*abs(x[i-900:i+900]).max(): k-=480
    return norm(sfuma(x[max(0,k-int(pre*hz)):k+int(d*hz)],.006,min(.5,d*.4)))
TU1=picco('tuffo1',1.8); TU2=picco('tuffo2',1.6); ESP=picco('esplode',2.9,.01); ALBE=picco('albero1',1.9,.02,20.5); FOR=vera('foresta'); RUS=vera('ruscello'); SOT=vera('sotto')
def letto(x,t0,t1,g,o=0.,u=.25): n=int((t1-t0)*hz); k=int(o*hz)%max(1,len(x)-n-1); y=x[k:k+n]; y=np.resize(y,n); metti(t0,sfuma(y/np.sqrt(np.mean(y*y)+1e-9)*.10,u,u),g)
def orma(t,g=1.): metti(t,colpo(40,.75),.62*g); metti(t,colpo(74,.35),.34*g); metti(t+.01,fruscio(.28,160,1500,.12),.26*g); metti(t+.02,SNAP[int(t*7)%5][:int(.16*hz)],.05*g)
def mandibola(t,g=1.): metti(t-.16,frusta(.18),.34*g); metti(t,scatto(),.50*g); metti(t,colpo(62,.7),.70*g); metti(t+.01,OSSA[int(t*3)%len(OSSA)],.42*g); metti(t+.02,schiaffo(),.34*g)
def alito(t,d,g): x=tt(d); u=x/d; metti(t,norm(filt(r.normal(0,1,len(x)),70,620)*np.sin(np.pi*u)**.7*(1+.35*np.sin(2*np.pi*17*x))),g)   # soffio d'aria profondo, non un verso
def crollo(t,g): metti(t,ALBE,.62*g); metti(t,colpo(34,1.5),.95*g); metti(t,tonfo(),.60*g); metti(t+.02,fruscio(.9,140,1800,.1),.34*g)
for s_ in A:
    if s_ in('fiume','vero'): continue
    letto(FOR,A[s_],B[s_],.050 if s_ in('giga','spino','denti') else .032,A[s_]*1.3)
    letto(RUS,A[s_],B[s_],.030 if s_!='vince' else .05,A[s_])
for s_ in('chi','scontro','lotta','attacco','vince'): rombo(A[s_],B[s_],.045)
c1,c2=12/30,(29+12)/30
u=A['chi']; metti(u+.02,frusta(.36),.50); orma(u+.12,.8); botta(u+c1-.02,1.2); mandibola(u+c1,.6); metti(u+c1+.05,ALBE[:int(.5*hz)],.20); metti(u+c1+.30,frusta(.34),.34); metti(u+29/30+.02,frusta(.42),.62); metti(u+c2,schiaffo(),1.0); botta(u+c2,1.05); metti(u+1.93,colpo(42,1.2),.52); metti(u+1.93,frusta(.35),.22); alito(u+2.05,1.0,.16)
u=A['squadra']; d_=B['squadra']-u; a_=Q('squadra','giga')-.08; b_=Q('squadra','spino')-.08; e_=max(a_+.5,d_-1.56); metti(u,colpo(50,.8),.35); orma(u+b_,1.0); alito(u+b_+.05,.7,.14); orma(u+a_,1.1); alito(u+a_+.05,.8,.16); [metti(u+e_+.52*k,ping(f_,.30),.16) for k,f_ in enumerate((660,660,880))]; [metti(u+e_+.52*k,colpo(70,.3),.30) for k in range(3)]
u=A['giga']; tc=Q('giga','maybe')-.15; [orma(u+q,.85) for q in np.arange(.15,tc,.625)]; [orma(u+tc+.2+.33*k,1.0) for k in range(9) if tc+.2+.33*k<B['giga']-u-.1]; alito(u+.15,1.0,.15); metti(u+tc-.1,frusta(.5),.34); letto(r.normal(0,1,hz*6)*0+filt(r.normal(0,1,hz*6),300,1500),u+tc,B['giga'],.05); metti(u+Q('giga','forty')+.1,ping(740,.5),.04); metti(u+Q('giga','thirty'),ping(980,.5),.04)
u=A['denti']; ts=Q('denti','slice')+.08; tb=Q('denti','blades'); alito(u+.05,.7,.16); metti(u+tb,ping(1180,.6),.05); metti(u+tb+.05,ping(1560,.6),.035); metti(u+ts-.9,frusta(.5),.26); mandibola(u+ts,1.2); metti(u+ts+.02,picco('crunch',.6),.40); metti(u+ts-.02,norm(filt(r.normal(0,1,int(.16*hz)),3000,9000)*np.exp(-tt(.16)*26)),.26); orma(u+ts+.85,.5); alito(u+ts+.5,.8,.15)
u=A['spino']; tl=Q('spino','sail')-.15; [orma(u+q,.75) for q in np.arange(.2,B['spino']-u-.1,.575)]; alito(u+.25,.8,.14); metti(u+Q('spino','even')+.05,ping(740,.5),.04); metti(u+tl-.1,frusta(.6),.30); [metti(u+Q('spino','grown')+.07*k,ping(f_,.5),.035) for k,f_ in enumerate((880,1100,1320))]
u=A['fiume']; ts=Q('fiume','fish')+.06; td=Q('fiume','tail')-.25; letto(filt(SOT,hi=900),u,B['fiume'],.16,2.); x_=tt(B['fiume']-u); metti(u,norm(filt(r.normal(0,1,len(x_)),hi=240)*(.7+.3*np.sin(2*np.pi*x_/3)))*np.clip(np.minimum(x_/.2,(x_[-1]-x_)/.2),0,1),.15); metti(u,filt(TU2,hi=1400)/max(abs(filt(TU2,hi=1400))),.30); sciame(u+.2,10,1.2,.05); metti(u+ts-.30,filt(frusta(.34),hi=900)/max(abs(filt(frusta(.34),hi=900))),.34); metti(u+ts,colpo(58,.8),.62); metti(u+ts,filt(OSSA[0],hi=2400)/max(abs(filt(OSSA[0],hi=2400))),.34); sciame(u+ts,16,.9,.07); [(metti(u+td+.1+.60*k,norm(filt(fruscio(.55,90,700,.5),hi=800)),.34),metti(u+td+.1+.60*k,colpo(46,.5),.20),sciame(u+td+.1+.6*k,6,.5,.05)) for k in range(4) if td+.1+.6*k<B['fiume']-u-.3]
u=A['scontro']; h1=Q('scontro','slashes')+.16; h2=Q('scontro','claws')-.10; tb=Q('scontro','slams')+.14; tr=Q('scontro','giganoto')-.05; metti(u+.05,colpo(38,1.8),.42); alito(u+.55,.8,.18); [orma(u+h1-1.0+.3*k,.6) for k in range(4)]
for h,g in((h1,1.),(h2,1.1)): metti(u+h-.20,frusta(.24),.52); metti(u+h,schiaffo(),.95*g); metti(u+h,colpo(66,.7),.80*g); metti(u+h+.01,scatto(),.34*g); metti(u+h+.02,SNAP[1],.16)
[orma(u+h2+.45+.33*k,.7) for k in range(4)]; alito(u+tr,.9,.22); [orma(u+tb-.74+.24*k,1.0) for k in range(3)]; metti(u+tb-.5,frusta(.5),.40); botta(u+tb,1.5); metti(u+tb+.01,ALBE[:int(1.1*hz)],.34); metti(u+tb,colpo(36,1.3),.60); [orma(u+tb+.32+.30*k,.75) for k in range(4)]; alito(u+tb+1.0,.9,.18)
u=A['lotta']; tm=Q('lotta','grabs')+.06; tf=Q('lotta','free')-.05; b1=Q('lotta','once')+.06; b2=Q('lotta','twice')+.22; alito(u+.15,.7,.15); metti(u+tm-.34,frusta(.34),.48); mandibola(u+tm,1.35); [metti(u+tm+.24*k,fruscio(.22,220,2000,.4),.26) for k in range(1,9) if tm+.24*k<tf-.1]; [metti(u+tm+.12+.48*k,scricchio(.3),.10) for k in range(4)]; [orma(u+tm+.3+.5*k,.5) for k in range(4) if tm+.3+.5*k<tf]; metti(u+tf-.02,frusta(.35),.46); orma(u+tf+.25,.8); mandibola(u+b1,1.3); mandibola(u+b2,1.5); botta(u+b2,.7); [orma(u+b2+.30+.33*k,.7) for k in range(3)]; alito(u+b2+.75,.8,.20)
u=A['attacco']; tg=Q('attacco','spins')-.05; tw=Q('attacco','tail')+.02; td=Q('attacco','down')+.06; alito(u+.05,.6,.14); [orma(u+tg+.05+.26*k,.6) for k in range(4)]; [orma(u+tg+1.1+.55*k,.6) for k in range(2)]; metti(u+tw-.52,frusta(.56),.75); metti(u+tw-.34,fruscio(.36,120,900,.8),.44); botta(u+tw,1.7); metti(u+tw,schiaffo(),1.0); metti(u+tw,scatto(),.40); alito(u+tw+.1,.6,.18); metti(u+tw+.25,ALBE[:int(.5*hz)]*.5,.20); crollo(u+td,1.35); alito(u+td+.5,.9,.20)
u=A['vero']; tr=Q('vero','destroyed')-.35; tb=Q('vero','bombs')+.10; metti(u+.02,ping(330,1.2),.07); metti(u+.02,colpo(50,1.),.18); metti(u+Q('vero','first')-.1,ping(740,.6),.045); metti(u+tr,filt(ESP,hi=260)/max(abs(filt(ESP,hi=260)))*.8,.24); [metti(u+tr+.16*k,SNAP[k%5][:int(.1*hz)],.05) for k in range(7)]; x_=tt(.95); f_=1750-900*(x_/.95)**1.4; metti(u+tb-.95,np.sin(2*np.pi*np.cumsum(f_)/hz)*np.clip(x_/.15,0,1)*(.35+.65*x_/.95),.075); metti(u+tb,ESP,1.05); metti(u+tb,colpo(30,1.8),.95); [metti(u+tb+.55+.14*k,SNAP[k%5],.13*.86**k) for k in range(9)]; metti(u+tb+1.2,ping(440,1.2),.03)
u=A['vince']; tb=Q('vince','giganoto')+.02; tp=Q('vince','legs')+.02; tz=Q('vince','bite')+.02; tr=Q('vince','spino')-.02; sp=tb+.82; [metti(u+.12+j*.36,schiaffo(),.42) for j in range(4)]; [metti(u+.12+j*.36,colpo(56,.4),.36) for j in range(4)]; [metti(u+.30+j*.5,scatto(),.22) for j in range(3)]; metti(u+tb-.28,frusta(.30),.55); botta(u+tb,1.7); metti(u+tb,colpo(36,1.3),.55); metti(u+tb+.08,frusta(.70),.46); metti(u+sp-.03,TU1,1.05); metti(u+sp,TU2,.55); metti(u+sp,colpo(44,1.1),.70); [metti(u+tb+.12+.06*k,ping(f_,.6),.05) for k,f_ in enumerate((660,880,1320))]; orma(u+tb+.95,.7); orma(u+tp,1.6); mandibola(u+tz,1.1); alito(u+tz+.12,1.0,.22); metti(u+tr-.12,TU2,.80); metti(u+tr-.05,colpo(50,.8),.34); alito(u+tr,1.1,.20); [metti(u+tr+.08*k,ping(f_,.6),.045) for k,f_ in enumerate((660,880,1100))]
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
