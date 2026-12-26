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
GIU=[('gorilla',3),('petto',1),('denti',4)]
for s,m_ in GIU:
    for q in range(m_): uccello(A[s]+.3+q*1.15,.024)
    grilli(A[s],B[s]-.2,.011)
metti(A['chi']+.0,ringhio(1.1,50),.17); metti(A['chi']+.7,urlo(.9,120),.10)
passi(A['gorilla']+.05,B['gorilla'],.2875,.09); metti(A['gorilla']+.05,ringhio(.8,84),.14)
u=A['petto']; metti(u+.25,urlo(1.3,138),.20)
k=0
while .6+k/5.2<B['petto']-A['petto']-.05: metti(u+.6+k/5.2,eco(pugno(),4,.16,.42),.34 if k<11 or .6+k/5.2>3.0 else .30); k+=1
u=A['denti']; metti(u+.05,urlo(.95,132),.30)
for q in np.arange(1.5,4.8,.42): metti(u+q,norm(filt(r.normal(0,1,int(.14*hz)),900,5200)*np.exp(-tt(.14)*26)),.085)
passi(A['orso']+.05,B['orso'],.2875,.11); metti(A['orso']+.05,ringhio(1.2,46),.24); uccello(A['orso']+2.2,.018)
u=A['artigli']; metti(u+.54,zampa(),.50); metti(u+.56,clic(2400,.05),.16); metti(u+.7,ringhio(1.2,50),.20); metti(u+2.0,fruscio(.35),.12); uccello(u+3.2,.022)
u=A['corsa']
for q in np.arange(.05,B['corsa']-u,.25): metti(u+q,zampa(),.22); metti(u+q+.07,zampa(.7),.19)
for q in np.arange(.02,B['corsa']-u,.23): metti(u+q,norm(filt(r.normal(0,1,int(.06*hz)),300,1800)*np.exp(-tt(.06)*70)),.09)
metti(u+1.4,fruscio(1.2,200,1800),.16)
u=A['lotta']; x=tt(B['lotta']-u); metti(u,norm(filt(r.normal(0,1,len(x)),300,2600))*np.clip(np.minimum(x/.15,(x[-1]-x)/.15),0,1),.055)
for q in(.35,1.40,1.65,2.70,2.85,3.90): metti(u+q,acqua(.7),.20)
metti(u+.15,ruggito(1.1,70),.22)
for q in(.85,1.25,1.60,2.0,2.35,2.75,3.10,3.5): metti(u+q+.23,schiaffo(),.16)
metti(u+1.9,ruggito(1.0,82),.15); metti(u+3.1,ruggito(.9,68),.15)
u=A['scontro']; metti(u+.1,ringhio(1.1,48),.20); c=u+1.35; metti(c-.35,urlo(1.6,142),.34); metti(c+1.1,urlo(1.2,150),.28)
for q in np.arange(0,B['scontro']-c,.23): metti(c+q,zampa(),.30); metti(c+q+.065,zampa(.7),.26)
metti(B['scontro']-1.0,norm(filt(r.normal(0,1,hz),90,900))*(tt(1.)**3),.28)
u=A['zampe']; metti(u+.1,ruggito(1.2,66),.32); metti(u+.8,urlo(.6,146),.18)
for q in(1.55,2.22): metti(u+q-.16,fruscio(.24,400,3000,.7),.30); metti(u+q,schiaffo(),.75); metti(u+q,colpo(66,.9),.62)
metti(u+1.68,urlo(.5,128),.15)
u=A['vince']; passi(u+.05,u+1.7,.2875,.08); metti(u+2.05,eco(ruggito(1.6,74),6,.2,.5),.50); metti(u+2.0,colpo(48,1.6),.42)
u=A['vero']; metti(u+.0,fruscio(2.2,150,900),.10); metti(u+1.2,ping(1500,.5),.045); metti(u+1.35,ping(1900,.5),.045); metti(u+2.38,fruscio(.35),.16); metti(u+3.86,fruscio(.35),.16); [metti(u+2.5+k/5.2,pugno(),.20) for k in range(7)]; metti(u+4.05,ruggito(1.0,78),.20)
metti(A['fine'],ringhio(1.1,48),.14); metti(A['fine']+1.9,urlo(.7,126),.10)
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
