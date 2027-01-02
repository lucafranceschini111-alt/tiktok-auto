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
# mare ad anello: la fine si riattacca all'inizio senza stacco
def anello_(f,X=1.2):
    n=N+int(X*hz); x=f(n); m=n-N; a=np.linspace(0,1,m); y=x[:N].copy(); y[:m]=x[:m]*np.sqrt(a)+x[N:]*np.sqrt(1-a); return y
t=np.arange(N)/hz; P6=D/round(D/6); P4=D/round(D/4.3); mare=.55*norm(anello_(lambda n:filt(r.normal(0,1,n),hi=220)))*(.7+.3*np.sin(2*np.pi*t/P6))+.30*norm(anello_(lambda n:filt(r.normal(0,1,n),400,1500)))*(.5+.5*np.sin(2*np.pi*t/P4+1))**2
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
def vera(n,a=0,b=None): x,h=sf.read(f'veri/{n}.wav'); x=x if x.ndim==1 else x.mean(1); x=np.interp(np.arange(0,len(x)/h,1/hz),np.arange(len(x))/h,x) if h!=hz else x; return x[int(a*hz):int(b*hz) if b else None]
def picco(n,d,lo=120):
    """il pezzo piu' forte di una registrazione, con attacco pulito"""
    x=sosfilt(butter(2,lo,'high',fs=hz,output='sos'),vera(n)); p=int(np.argmax(abs(x))); a=max(0,p-int(.012*hz)); x=x[a:a+int(d*hz)].copy(); m=np.arange(len(x))/hz; return norm(x*np.clip(np.minimum(m/.004,(len(x)/hz-m)/(d*.4)),0,1))
def chela(t,g): metti(t-.01,picco('crack',.35,300),.55*g); metti(t,scatto(),.35*g); metti(t,colpo(95,.25),.35*g)
def guscio(t,g): metti(t-.01,picco('crunch',.7),.75*g); metti(t+.05,picco('carote',.6),.45*g); metti(t,colpo(52,.9),.65*g)
def terra(t,g): metti(t-.01,norm(sosfilt(butter(2,900,'low',fs=hz,output='sos'),vera('esplode',0,1.6))*np.exp(-np.arange(int(1.6*hz))/hz*2.2)),.70*g); metti(t,colpo(40,1.3),.85*g); botto(t,.5*g,1.3)
M+=0; M[:N]+=.13*norm(anello_(lambda n:filt(r.normal(0,1,n),28,110)))
[sciame(q,5,.6,.022) for q in np.arange(4.5,D-1,2.7)]
def morso(t,g): metti(t-.10,fruscio(.16,300,2600,.9),.30*g); metti(t,scatto(),.62*g); metti(t+.02,colpo(58,.7),.60*g)
def botta(t,g): botto(t,.85*g,1.6); metti(t,colpo(46,1.3),.95*g); metti(t+.02,schiaffo(),.45*g)
# apertura: presa al fotogramma 12, botta sul fondo al 27+14
u=0; chela(.40,1.1); botta(.40,.75); metti(.45,picco('crack',.3,300),.35); mossa(.55,.40,11); terra(41/30,1.0); mossa(1.1,.45,5); gorgoglio(1.4,1.2,.22,9.4); metti(55/30,colpo(42,1.2),.40); mossa(2.5,.24,2)
u=A['squadra']; d_=B['squadra']-u; a_=Q('squadra','dunk')-.06; b_=Q('squadra','scorpion')-.06; e_=d_-1.56; metti(u,colpo(50,.8),.35); morso(u+a_+.20,.55); mossa(u+a_-.1,.30,3); chela(u+b_+.12,.6); chela(u+b_+.32,.45); [metti(u+e_+.52*k,ping(f_,.30),.16) for k,f_ in enumerate((660,660,880))]; [metti(u+e_+.52*k,colpo(70,.3),.30) for k in range(3)]
u=A['dunk']; ta=Q('dunk','teeth')-.1; te=Q('dunk','bone')+.06; mossa(u+.1,.34,0); metti(u+.15,colpo(38,1.5),.42); mossa(u+ta-.1,.34,3); metti(u+ta,fruscio(.5,120,1100,.6),.26); gorgoglio(u+1.2,1.3,.14); morso(u+te,1.15); metti(u+te,picco('crack',.4),.5); metti(u+te-.02,norm(filt(r.normal(0,1,int(.16*hz)),3000,9000)*np.exp(-tt(.16)*26)),.20)
u=A['scorp']; ta=Q('scorp','longer'); te=Q('scorp','claws')+.10; mossa(u+.1,.34,5); metti(u+.1,colpo(44,1.2),.36); [metti(u+.35+j*.13,scatto(),.07) for j in range(6)]; metti(u+ta,ping(880,.5),.05); mossa(u+1.55,.32,9); chela(u+te,1.25); metti(u+te+.07,picco('crack',.3,300),.45); gorgoglio(u+1.0,1.2,.12)
u=A['scontro']; tg=Q('scontro','grab')+.12; ts=Q('scontro','slide')+.02; tf_=Q('scontro','armor')+.02; metti(u+.05,colpo(36,1.4),.40); mossa(u+.05,.50,9); metti(u+.15,fruscio(tg-.15,110,1500,.9),.42); chela(u+tg,1.2); botta(u+tg,.85); chela(u+tg+.10,.6); [mossa(u+tg+.35+j*.42,.40,11+j) for j in range(2)]; [metti(u+ts+j*.13,picco('crack',.16,500),.30-.02*j) for j in range(7)]; metti(u+ts,norm(filt(r.normal(0,1,int((tf_-ts)*hz)),1800,5200)*np.sin(np.pi*np.linspace(0,1,int((tf_-ts)*hz)))),.16); mossa(u+tf_,.40,2); gorgoglio(u+tg+.2,1.6,.22,9.4)
u=A['lotta']; ti=Q('lotta','into')-.05; tt_=Q('lotta','seabed')+.10; tf=Q('lotta','flips')-.05; tw=Q('lotta','tail')+.06; mossa(u+.02,.50,12); metti(u+.05,fruscio(ti,100,1600,.9),.44); botta(u+ti,1.0); metti(u+ti,picco('crack',.35),.40); metti(u+ti+.1,fruscio(tt_-ti-.05,90,900,.9),.34); terra(u+tt_,1.15); metti(u+tt_+.02,picco('carote',.5),.30); mossa(u+tf,.45,7); metti(u+tf,fruscio(.7,150,1700,.5),.34); metti(u+tw-.42,fruscio(.42,180,2600,.93),.50); mossa(u+tw-.3,.45,10); botta(u+tw,1.15); metti(u+tw,schiaffo(),.45); gorgoglio(u+tw+.1,1.2,.26,2.0)
u=A['presa']; tg=Q('presa','weak')+.16; td=Q('presa','dig')+.10; mossa(u+.1,.44,1); metti(u+tg-.5,fruscio(.5,120,1500,.9),.36); chela(u+tg,1.2); botta(u+tg,.6); [mossa(u+tg+.35+j*.48,.44,j+3) for j in range(4)]; [metti(u+tg+.40+j*.49,colpo(64,.4),.34) for j in range(4)]; gorgoglio(u+tg+.2,2.0,.26,9.6); guscio(u+td,.6); chela(u+td,1.2); botta(u+td,.75); mossa(u+td+.35,.44,8)
u=A['vince']; to=Q('vince','opens')-.02; tc=Q('vince','crunch')+.08; tn=Q('vince','dunkle')-.02; metti(u+.05,ping(300,1.0),.06); mossa(u+.2,.26,4); metti(u+to-.35,fruscio(.35,80,700,.95),.26); metti(u+to,scatto(),.6); botta(u+to,.9); x_=tt(tc-to); metti(u+to,norm(filt(r.normal(0,1,len(x_)),160,1900)*(.35+.65*(x_/x_[-1])**1.5)*np.clip(x_/.05,0,1)),.34); [mossa(u+to+.3+j*.42,.36+.02*j,j+5) for j in range(7)]; gorgoglio(u+to+.1,2.9,.30,9.4); sciame(u+to+.1,26,3.0,.05); guscio(u+tc,1.35); botta(u+tc,1.15); morso(u+tc,1.0); [mossa(u+tc+.28+j*.38,.46-.06*j,j+2) for j in range(4)]; [metti(u+tc+.32+j*.38,picco('carote',.3),.24-.05*j) for j in range(3)]; gorgoglio(u+tc+.15,1.9,.28,9.6); [metti(u+tn+.10+.06*k,ping(f_,.6),.05) for k,f_ in enumerate((660,880,1320))]
u=A['fine']; metti(u,colpo(40,1.2),.38); mossa(u+.15,.34,6); [metti(u+.3+j*.14,scatto(),.06) for j in range(5)]; d_=B['fine']-u; metti(u+.7,fruscio(d_-.7+.4,100,1500,.93),.42); mossa(u+1.0,.40,9)
M[:6*hz]+=M[N:N+6*hz]; M=M[:N]+.05*mare
env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; sf.write('mix.wav',mix*.7,hz)
# volume misurato su tre giri di fila: niente gradino tra fine e inizio
sf.write('tre.wav',np.tile(mix*.7,3),hz); subprocess.run(['ffmpeg','-y','-loglevel','error','-i','tre.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','tre2.wav'],check=True)
z,_=sf.read('tre2.wav'); sf.write('audio.wav',z[N:2*N],hz)
