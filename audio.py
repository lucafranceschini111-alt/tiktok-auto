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
def rane(t0,t1,g):
    q=t0+.2
    while q<t1: x=tt(.16); metti(q,np.sin(2*np.pi*(620+90*np.sin(2*np.pi*30*x))*x)*np.sin(np.pi*x/.16)**2,g*r.uniform(.5,1)); q+=r.uniform(.35,.95)
for s_,m_ in(('giag',3),('morso',4)):
    for q in range(m_): uccello(A[s_]+.3+q*1.15,.022)
    grilli(A[s_],B[s_]-.2,.010)
for s_ in('nuota','caim','denti','corazza','occhi','vero'): rane(A[s_],B[s_]-.15,.016); uccello(A[s_]+1.4,.016)
for s_ in('chi','scontro','attacco','vince','fine'): grilli(A[s_],B[s_]-.2,.012)
metti(A['chi'],ringhio(1.2,58),.18); metti(A['chi']+1.1,soffio(1.2),.10); sciabordio(A['chi'],B['chi'],.03)
passi(A['giag']+.05,B['giag'],.2875,.09); metti(A['giag']+.05,ringhio(1.1,56),.22)
u=A['nuota']; sciabordio(u,B['nuota'],.075)
for q in np.arange(.1,B['nuota']-u-.3,.38): metti(u+q,acqua(.45),.09)
metti(u+2.30,acqua(.8),.24); metti(u+2.66,ringhio(.6,70),.24); metti(u+2.82,scatto(),.30); metti(u+3.30,acqua(.9),.30)
u=A['morso']; metti(u+.10,ruggito(1.0,64),.26); metti(u+1.24,scatto(),.62); metti(u+1.24,colpo(80,.5),.35); metti(u+1.56,fruscio(.3),.10); metti(u+1.9,scricchio(1.34),.16); metti(u+1.9,ringhio(1.3,46),.20); metti(u+3.24,legno(),.62); metti(u+3.24,colpo(70,.7),.45); metti(u+3.65,ruggito(.9,70),.22); [metti(u+q,zampa(.6),.16) for q in(3.78,3.86)]
u=A['caim']; metti(u+.05,soffio(1.3),.20); sciabordio(u,B['caim'],.022); passi(u+.05,B['caim'],.525,.07)
u=A['denti']; metti(u+.08,soffio(1.5),.24); metti(u+.05,fruscio(.3),.08); metti(u+3.05,clic(1900,.06),.22); metti(u+3.05,scatto(),.16); [metti(u+3.45+k*.09,ping(900+k*170,.25),.05) for k in range(6)]
u=A['corazza']; x=tt(1.2); metti(u+.25,norm(filt(r.normal(0,1,len(x)),1800,7000))*np.sin(np.pi*x/1.2)**2,.05); [metti(u+.28+k*.075,clic(1500+k*60,.05),.10) for k in range(15)]; metti(u+1.5,colpo(58,.7),.30); metti(u+1.55,ping(1250,.5),.05); metti(u+1.9,soffio(1.),.10)
u=A['occhi']; sciabordio(u,B['occhi'],.045); sciame(u+.4,16,2.0,.05); metti(u+2.0,ringhio(.8,34),.16); metti(u+2.70,acqua(1.0),.62); metti(u+2.76,soffio(.8),.50); metti(u+2.76,colpo(60,.8),.50)
u=A['scontro']; sciabordio(u,B['scontro'],.035); metti(u+.15,ringhio(1.2,50),.18); [metti(u+q,zampa(.6),.10) for q in(1.5,1.95)]; metti(u+2.88,ruggito(1.2,72),.40); metti(u+2.92,fruscio(1.1,300,2600,.6),.26); metti(u+4.18,acqua(1.1),.75); metti(u+4.18,colpo(54,1.),.60)
u=A['attacco']; sciabordio(u,B['attacco'],.08); metti(u+.34,scatto(),.60); metti(u+.34,colpo(66,.9),.55); metti(u+.4,ringhio(1.5,54),.28); metti(u+.6,soffio(1.),.16); [metti(u+.45+j*.24,acqua(.7),.30-.028*j) for j in range(8)]; metti(u+2.3,ringhio(1.1,48),.20)
u=A['vince']; sciabordio(u,B['vince'],.03); metti(u+1.0,eco(ruggito(1.6,70),6,.2,.5),.50); metti(u+1.0,colpo(48,1.6),.40)
u=A['vero']; metti(u,fruscio(1.4,150,900),.10); metti(u+.8,ping(1500,.5),.045); metti(u+1.35,ruggito(.7,76),.20); metti(u+2.10,fruscio(.35),.14); sciabordio(u+2.2,B['vero'],.025)
for q in np.arange(2.3,B['vero']-u-.3,.46): metti(u+q,norm(filt(r.normal(0,1,int(.40*hz)),180,1500)*np.sin(np.pi*tt(.40)/.40)),.08)
metti(u+2.6,ringhio(1.2,46),.16); [metti(u+3.35+k*.16,ping(760+k*150,.3),.055) for k in range(4)]
metti(A['fine'],ringhio(1.1,56),.14); metti(A['fine']+1.8,soffio(1.),.12)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9+mare*.10)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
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
