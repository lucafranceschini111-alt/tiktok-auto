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
# animali estinti: nessun verso inventato. Solo movimenti sott'acqua, tuffo e bolle veri CC0 (Freesound 484187 Tim_Verberne, 67882 gyzhor, 208816 felix.blume)
def leggi(f,lo): y,_=sf.read(f); return sosfilt(butter(4,lo,'high',fs=hz,output='sos'),y)
mo,tu,bo_=leggi('v_mossa.wav',50),leggi('v_tuffo.wav',45),leggi('v_bolle.wav',120)
def mossa(t,g,i=0): a=int(3*(i%15)*hz); x=mo[a:a+int(1.05*hz)].copy(); n=np.arange(len(x))/hz; metti(t-.12,norm(x*np.clip(np.minimum(n/.03,(1.05-n)/.2),0,1)),g)
def botto(t,g,b=1.9): x=tu[:int(b*hz)].copy(); metti(t-.02,norm(x*np.clip((b-np.arange(len(x))/hz)/.8,0,1)),g)
def gorgoglio(t,d,g,i=9.4): x=bo_[int(i*hz):int((i+d)*hz)].copy(); n=np.arange(len(x))/hz; metti(t,norm(x*np.clip(np.minimum(n/.12,(d-n)/.25),0,1)),g)
def tonfo(): return colpo(46,1.2)
Q=quando
for s_ in A: rombo(A[s_],B[s_],.13)
[sciame(q,5,.6,.022) for q in np.arange(1.5,D-2,2.7)]
def morso(t,g): metti(t-.10,fruscio(.16,300,2600,.9),.30*g); metti(t,scatto(),.62*g); metti(t+.02,colpo(58,.7),.60*g)
def botta(t,g): botto(t,.85*g,1.6); metti(t,colpo(46,1.3),.95*g); metti(t+.02,schiaffo(),.45*g)
u=A['chi']; botta(u+.20,.95); mossa(u+.35,.42,11); gorgoglio(u+.3,1.2,.24,9.4); mossa(u+.93,.50,5); morso(u+1.37,1.); botto(u+1.37,.60,.9); mossa(u+1.6,.36,8); metti(u+1.93,colpo(42,1.3),.50); mossa(u+2.6,.22,2)
u=A['squadra']; d_=B['squadra']-u; a_=Q('squadra','shark')-.10; b_=Q('squadra','lizard')-.10; e_=max(b_+.02+.55,d_-1.56); metti(u,colpo(50,.8),.35); morso(u+a_+.16,.55); mossa(u+a_-.1,.35,3); morso(u+b_+.16,.55); mossa(u+b_-.1,.35,6); [metti(u+e_+.52*k,ping(f_,.30),.16) for k,f_ in enumerate((660,660,880))]; [metti(u+e_+.52*k,colpo(70,.3),.30) for k in range(3)]
u=A['mega']; mossa(u+.2,.30,0); metti(u+.2,colpo(38,1.6),.45); gorgoglio(u+.9,1.4,.12); mossa(u+1.4,.30,2); metti(u+Q('mega','twenty')-.1,ping(880,.5),.06); mossa(u+3.6,.24,4)
u=A['denti']; ts=Q('denti','still')-.45; metti(u+.05,scatto(),.30); [metti(u+.05+j*.05,bolla(420+80*j,.08),.09) for j in range(6)]; mossa(u+ts,.26,7); metti(u+ts,colpo(40,1.4),.35); gorgoglio(u+ts+.3,1.6,.10,17.); [metti(u+Q('denti','bite')-.05+.09*j,scatto(),.12) for j in range(3)]
u=A['mosa']; tb=Q('mosa','long')-.30; mossa(u+.2,.34,5); metti(u+.2,colpo(44,1.3),.38); gorgoglio(u+1.0,1.2,.12); mossa(u+2.0,.26,9); botto(u+tb+.08,.50,1.6); metti(u+tb+.45,colpo(52,.9),.50); gorgoglio(u+tb+.2,1.4,.22,10.); metti(u+tb+.75,ping(880,.5),.05)
u=A['palato']; ts=Q('palato','second')-.20; metti(u+.1,ping(300,1.2),.06); mossa(u+ts-.4,.36,3); metti(u+ts-.35,fruscio(.7,120,1100,.7),.34); metti(u+ts+.10,colpo(40,1.6),.48); [metti(u+ts+.30+j*.10,ping(900+110*j,.3),.045) for j in range(5)]; gorgoglio(u+ts+.6,1.6,.13,25.8)
u=A['scontro']; ts=Q('scontro','strikes')-.10; tb=Q('scontro','bites')+.05; metti(u+.1,colpo(36,2.0),.45); mossa(u+.6,.22,1); mossa(u+ts-.05,.55,9); metti(u+ts,fruscio(tb-ts,110,1500,.88),.42); botta(u+tb,.90); morso(u+tb,1.); [mossa(u+tb+.40+j*.45,.46,11+j) for j in range(6)]; [metti(u+tb+.42+j*.41,colpo(66,.4),.34) for j in range(6)]; gorgoglio(u+tb+.25,2.2,.26,9.4); sciame(u+tb+.2,14,2.2,.05)
u=A['lotta']; tl=Q('lotta','breaks')+.12; tr=Q('lotta','rams')-.05; ti=Q('lotta','ribs')-.02; tc=Q('lotta','swings')-.10; th=Q('lotta','face')+.02; mossa(u+.05,.44,2); metti(u+.2,colpo(66,.4),.34); mossa(u+.5,.44,4); morso(u+tl-.02,.6); botto(u+tl,.55,1.2); mossa(u+tl+.1,.55,5); metti(u+tl,fruscio(.7,120,1500,.4),.36); mossa(u+tr-.2,.55,12); metti(u+tr-.2,fruscio(ti-tr+.2,100,1600,.9),.46); botta(u+ti,1.1); gorgoglio(u+ti+.15,1.9,.30,9.6); mossa(u+ti+.55,.40,7); mossa(u+tc-.3,.40,13); mossa(u+tc+.6,.34,0); metti(u+th-.62,fruscio(.62,140,2100,.92),.52); mossa(u+th-.4,.5,10); botta(u+th,1.15); metti(u+th+.03,schiaffo(),.35); gorgoglio(u+th+.15,2.0,.30,2.0); mossa(u+th+.6,.40,6); mossa(u+th+1.3,.30,8)
u=A['carica']; tj=Q('carica','open')-.05; tc=Q('carica','charge')-.10; d_=B['carica']-u; metti(u+.05,colpo(36,1.8),.45); mossa(u+.1,.36,1); mossa(u+tj,.42,3); metti(u+tj,fruscio(.7,120,1100,.6),.30); mossa(u+tc,.60,12); mossa(u+tc+.4,.5,9); metti(u+tc,fruscio(d_-tc,90,1700,.93),.55); rombo(u+tc,u+d_,.32); [metti(u+tc+.05+j*.24,colpo(60,.3),.26+.05*j) for j in range(5)]
u=A['vero']; ts=Q('vero','mosasaurus')-.25; te=Q('vero','megalodon')-.35; tw=Q('vero','before')-1.35; metti(u+.02,ping(330,1.2),.07); metti(u+Q('vero','never')-.1,colpo(48,1.),.45); mossa(u+ts,.26,8); gorgoglio(u+ts+.4,1.8,.14,17.); n_=int((te+.25-tw)/.115); [metti(u+tw+j*.115,ping(520+12*j,.07),.05) for j in range(n_)]; mossa(u+te,.40,5); metti(u+te+.25,colpo(42,1.5),.55)
u=A['vince']; tb=Q('vince','megalodon')-.04; metti(u,fruscio(tb,70,700,.95),.30); rombo(u,u+tb,.30); [metti(u+.05+j*.42,colpo(44,.4),.42) for j in range(3)]; botta(u+tb,1.2); morso(u+tb,1.2); [mossa(u+tb+.28+j*.37,.50-.05*j,j+2) for j in range(5)]; [metti(u+tb+.32+j*.37,colpo(64,.4),.40-.06*j) for j in range(5)]; gorgoglio(u+tb+.15,2.1,.30,9.6); [metti(u+tb+.10+.06*k,ping(f_,.6),.05) for k,f_ in enumerate((660,880,1320))]
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
