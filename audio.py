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
iv,_=sf.read('ippo_vero.wav'); cv,_=sf.read('cocco_vero.wav')
# ippopotami veri nel fiume Kafue, Zambia (Freesound 194871 e 194870, toadie, CC0); alligatore vero (437933 craigsmith e 527844 D.jones, CC0)
IPPO=dict(lungo=(4.6,6.95),forte=(7.25,8.25),corto=(10.40,10.92),grida=(20.75,21.45),ride=(20.75,23.0),chiude=(24.65,25.6),coro=(26.35+6.2,26.35+7.35),risata=(26.35+14.0,26.35+15.9),nota=(2.55,2.95),basso=(14.3,17.0))
COC=dict(uno=(8.5,10.4),due=(15.4,17.4),tre=(23.4,24.6),quattro=(26.0,27.6),cinque=(32.8,35.1),profondo=(37.5+7.45,37.5+9.6),medio=(37.5+4.6,37.5+6.7),scatto=(15.9,16.7))
def aria(y,g=1.):
    o=np.zeros(len(y)+int(.6*hz)); o[:len(y)]=y
    for r_,g_ in((.047,.14),(.093,.10),(.161,.07),(.26,.04)): k=int(r_*hz); o[k:k+len(y)]+=filt(y,hi=3000)*g_*g
    return o
def vero(V_,S_,n,sf_=.10,dr=.5):
    a,b=S_[n]; y=V_[int(a*hz):int(b*hz)].copy(); x=np.arange(len(y))/hz; y*=np.clip(np.minimum(x/.008,(x[-1]-x)/sf_),0,1); e=np.sort(abs(y))[-len(y)//4:]; y=y/np.sqrt(np.mean(e**2)); return aria(np.tanh(y*dr)/dr)*.24
ippo=lambda n:vero(iv,IPPO,n,.08)
cocco=lambda n:vero(cv,COC,n,.14)
def tonfo(): return norm(colpo(52,1.1)+.35*np.pad(schiaffo(),(0,int(1.1*hz)-int(.35*hz))))
def tuffo(): x=tt(1.6); return norm(filt(r.normal(0,1,len(x)),180,4600)*np.exp(-x*3.2)*np.clip(x/.03,0,1)+.8*filt(r.normal(0,1,len(x)),50,320)*np.exp(-x*5)+.35*filt(r.normal(0,1,len(x)),1500,7000)*np.exp(-((x-.45)/.25)**2))
Q=quando; frusta=lambda:fruscio(.26,400,3600,.35)
for s_ in A: vento(A[s_],B[s_],.014); grilli(A[s_]+.2,B[s_]-.3,.007) if s_ not in('fondo','vero') else None
metti(A['chi']+.02,ippo('forte'),.52); metti(A['chi']+1.55,cocco('tre'),.34); sciabordio(A['chi'],B['chi'],.05)
u=A['ippo']; metti(u+.35,ippo('nota'),.30); [metti(u+q,colpo(62,.35),.20+.10*(q>1.8)) for q in np.arange(.2,4,.43)]; metti(u+Q('ippo','over')-.05,colpo(46,1.),.45); metti(u+2.0,ippo('corto'),.22); uccello(u+1.2,.03)
u=A['zanne']; metti(u+.25,ippo('lungo'),.40); metti(u+Q('zanne','teeth')-.1,fruscio(.4),.12); metti(u+Q('zanne','half')-.1,ping(880,.5),.05); metti(u+Q('zanne','half')+.02,ping(1320,.5),.04)
u=A['fondo']; sciabordio(u,B['fondo'],.05); rombo(u,B['fondo'],.16); [sciame(u+q,12,.5,.05) for q in np.arange(.1,3.2,.42)]; [metti(u+q,colpo(54,.45),.30) for q in np.arange(.3,3.5,.65)]; metti(u+1.2,filt(ippo('basso'),hi=700),.30)
u=A['cocco']; ta=Q('cocco','and')-.06; passi(u+.1,u+ta-.1,.26,.10); metti(u+.5,cocco('uno'),.30); metti(u+Q('cocco','five')-.05,ping(880,.5),.045); sciabordio(u+ta,B['cocco'],.07); metti(u+ta+.95,acqua(.5),.14); metti(u+ta+2.0,acqua(.6),.16); metti(u+ta+.1,ping(330,.9),.05)
u=A['morso']; sn=Q('morso','strongest')+.02; tg=Q('morso','grabs')-.02; ts=Q('morso','spins')-.16; metti(u+.05,cocco('tre'),.36); metti(u+sn,scatto(),.62); metti(u+sn,colpo(80,.5),.55); metti(u+tg,scatto(),.52); metti(u+tg,legno(),.36); metti(u+tg,acqua(.7),.32); metti(u+ts-.05,cocco('cinque'),.46); [metti(u+ts+q,acqua(.7),.34) for q in np.arange(0,1.4,.21)]; sciabordio(u+ts,B['morso'],.22)
u=A['scontro']; ta=Q('scontro','attacks')+.06; tm=Q('scontro','bites')+.06; sciabordio(u,u+ta,.08); metti(u+.15,filt(cocco('profondo'),hi=900),.34); metti(u+.65,ippo('nota'),.26); metti(u+ta-.10,frusta(),.36); metti(u+ta,tuffo(),.58); metti(u+ta+.08,cocco('due'),.50); passi(u+ta+.2,u+tm-.05,.09,.20); metti(u+tm,scatto(),.62); metti(u+tm,colpo(66,.9),.82); metti(u+tm+.10,ippo('grida'),.62); [metti(u+tm+.3+j*.21,fruscio(.2,300,2200,.35),.24) for j in range(8)]; metti(u+tm+.85,ippo('coro'),.42)
u=A['lotta']; tk=Q('lotta','shakes')+.10; tv=Q('lotta','opens')-.10; [metti(u+j*.21,fruscio(.2,300,2200,.35),.20) for j in range(13)]; [metti(u+.1+j*.42,colpo(80,.3),.24) for j in range(7)]; metti(u+.15,cocco('quattro'),.36); metti(u+1.75,ippo('corto'),.36); metti(u+tk-.18,frusta(),.44); metti(u+tk,colpo(58,1.),.90); metti(u+tk,schiaffo(),.50); metti(u+tk+.05,cocco('scatto'),.44); metti(u+tk+.62,tonfo(),.58); metti(u+tk+.62,acqua(.7),.30); metti(u+tv+.12,ippo('ride'),.62); metti(u+tv+.62,colpo(44,1.1),.42)
u=A['attacco']; tc=Q('attacco','bite')+.16; tl=Q('attacco','flies')-.02; tf=Q('attacco','river')+.10; [metti(u+.04+q,colpo(66,.25),.32) for q in(0,.13,.25)]; metti(u+tc,scatto(),.70); metti(u+tc,colpo(50,1.2),1.0); metti(u+tc,schiaffo(),.5); metti(u+tc+.06,cocco('scatto'),.52); [metti(u+tc+.22+j*.27,fruscio(.26,280,2400,.4),.36) for j in range(4)]; metti(u+tc+.35,ippo('chiude'),.46); metti(u+tl-.08,frusta(),.60); metti(u+tl+.02,fruscio(tf-tl,350,3200,.4),.34); metti(u+tl+.1,cocco('tre'),.32); metti(u+tf,tuffo(),.95); metti(u+tf,colpo(42,1.3),.70); metti(u+tf+.16,tuffo(),.36); metti(u+tf+.62,ippo('forte'),.56)
u=A['vince']; tr=Q('vince','hippo')-.02; sciabordio(u,B['vince'],.07); metti(u+tr,colpo(48,1.4),.50); [metti(u+tr+.06*k,ping(f_,.6),.045) for k,f_ in enumerate((660,880,1320))]; metti(u+tr+.50,ippo('risata'),.60)
u=A['vero']; tg=Q('vero','grass')-.1; tr=Q('vero','closest')-.42; tw=Q('vero','whales')-.32; metti(u+.02,ping(330,1.2),.06); [metti(u+.3+j*.33,fruscio(.17,900,4200,.3),.13) for j in range(7)]; metti(u+tg,ping(880,.5),.05); metti(u+tg+.15,ippo('nota'),.26); metti(u+tr,tuffo(),.30); rombo(u+tr,B['vero'],.20); [sciame(u+q,10,.5,.05) for q in np.arange(tr+.1,6.2,.5)]; metti(u+tw+.10,colpo(44,1.4),.40)
x=tt(1.9); f_=150*(1+.55*np.sin(np.pi*x/1.9)**2); y=np.sin(2*np.pi*np.cumsum(f_)/hz)+.4*np.sin(4*np.pi*np.cumsum(f_)/hz); metti(u+tw+.35,eco(filt(y,hi=900)*np.sin(np.pi*x/1.9)**1.2,4,.23,.5),.13)
[metti(u+Q('vero','dolphins')+.35+j*.045,clic(3800+j*90,.03),.05) for j in range(12)]
metti(A['fine']+.15,ippo('corto'),.24); metti(A['fine']+1.88,ippo('forte'),.44); sciabordio(A['fine'],B['fine'],.05)
M=M[:N]; env=np.sqrt(np.maximum(sosfilt(butter(1,5,'low',fs=hz,output='sos'),v*v),0)); duck=1-.38*np.clip(env/.06,0,1)
mix=v+(M*.9)*duck; e=np.clip((D-t)/.04,0,1); mix*=e; sf.write('mix.wav',mix*.8,hz); 
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','mix.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=9,volume=0.8dB','-ar','48000','-ac','2','audio.wav'],check=True)
