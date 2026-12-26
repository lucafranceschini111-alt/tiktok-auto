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
n=r.normal(0,1,N); t=np.arange(N)/hz; mare=norm(filt(n,hi=170))*(.75+.25*np.sin(2*np.pi*t/7))+.18*norm(filt(r.normal(0,1,N),350,1100))*(.5+.5*np.sin(2*np.pi*t/5+1)); 
f=np.clip(np.minimum(t/.05,(D-t)/.05),0,1); mare*=f
def bolla(f0,d=.07): x=tt(d); return np.sin(2*np.pi*(f0*x+f0*2.2*x*x))*np.exp(-x*38)*np.clip(x*900,0,1)
for q in np.cumsum(r.exponential(1.6,60)):
    if q<D-.5:
        for k in range(r.integers(2,5)): metti(q+k*r.uniform(.05,.12),bolla(r.uniform(350,900)),.035)
def sciame(t0,n,d,g): [metti(t0+d*r.random()**1.8,bolla(r.uniform(250,1100),r.uniform(.05,.12)),g*r.uniform(.4,1)) for _ in range(n)]
def fruscio(d,lo=250,hi=1400,picco=.5): x=tt(d); u=x/d; e=np.where(u<picco,u/picco,(1-u)/(1-picco))**2; return norm(filt(r.normal(0,1,len(x)),lo,hi)*e)
def colpo(f0=85,d=.9): x=tt(d); return norm(np.sin(2*np.pi*(f0*x*np.exp(-x*2.2)+28*x))*np.exp(-x*5)+.5*filt(r.normal(0,1,len(x)),hi=420)*np.exp(-x*16))
def clic(f=2600,d=.03): x=tt(d); return np.sin(2*np.pi*f*x)*np.exp(-x*160)
def eco(x,k=5,rit=.09,q=.5): o=np.zeros(len(x)+int(k*rit*hz)); [o.__setitem__(slice(int(j*rit*hz),int(j*rit*hz)+len(x)),o[int(j*rit*hz):int(j*rit*hz)+len(x)]+x*q**j) for j in range(k)]; return o
def ping(f,d=.35): x=tt(d); return np.sin(2*np.pi*f*x)*np.exp(-x*12)*np.clip(x*400,0,1)
for s in list(A)[1:]: metti(A[s]-.16,fruscio(.42),.085)
metti(A['squalo']+.6,fruscio(1.5,120,700),.16); metti(A['morso']+2.60,colpo(120,.35),.42); metti(A['morso']+2.63,clic(1300,.05),.30); sciame(A['morso']+2.64,16,.6,.10); metti(A['morso']+2.95,fruscio(1.0,150,900),.16)
for j in range(5): 
    b=A['senso']+.15+j*.62; metti(b,colpo(62,.22),.33); metti(b+.17,colpo(52,.22),.22); metti(b,norm(filt(np.sign(np.sin(2*np.pi*95*tt(.12)))*r.random(len(tt(.12))),900,5000))*np.exp(-tt(.12)*30),.035)
metti(A['orca']-.1,fruscio(1.1,90,500,.7),.28); 
def canto(): x=tt(1.0); f=900+500*np.sin(np.pi*x/1.0)+60*np.sin(2*np.pi*6*x); return np.sin(2*np.pi*np.cumsum(f)/hz)*np.sin(np.pi*x)**1.5
metti(A['orca']+.05,eco(canto(),5,.17,.45),.07)
for j in range(5): metti(A['sonar']+1.15+j*.4,eco(clic(3000,.03)+.5*ping(1500,.2)[:len(clic(3000,.03))],6,.07,.5),.20); metti(A['sonar']+1.15+j*.4,ping(1450),.07); metti(A['sonar']+2.75+j*.4,eco(ping(980,.3),4,.1,.45),.06)
metti(A['gruppo']+.2,eco(canto(),5,.19,.45),.075); c=canto(); metti(A['gruppo']+1.6,eco(np.interp(np.arange(0,len(c),1.3),np.arange(len(c)),c),4,.15,.45),.055); metti(A['gruppo']+3.0,eco(np.interp(np.arange(0,len(c),.85),np.arange(len(c)),c),4,.2,.45),.05)
u=A['sotto']+3.2; x=tt(1.6); metti(u-1.6,norm(filt(r.normal(0,1,len(x)),90,800))*(x/1.6)**3,.34); metti(u,colpo(75,1.2),.85); metti(u,fruscio(.7,200,2500,.05),.3); sciame(u,60,1.4,.13)
metti(A['gira']+.5,fruscio(2.1,110,800),.30); sciame(A['gira']+.3,20,1.6,.09); metti(A['fermo']+1.45,colpo(45,1.4),.30); sciame(A['fermo']+.6,9,1.0,.08)
metti(A['vince']+.8,colpo(55,1.4),.45); metti(A['vince']+.95,eco(canto(),6,.2,.5),.085); 
for j in range(5): metti(A['vero']+.3+j*1.1,fruscio(.9,130,700),.12)
for j in range(4): metti(A['fuga']+.1+j*.65,fruscio(.8,130,700),.12)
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
