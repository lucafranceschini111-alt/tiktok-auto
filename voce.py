import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Sperm whale versus giant squid.","Who would really win?"]),
('balena',["Let's start with the sperm whale.","It's the biggest toothed hunter on Earth... up to eighteen meters long!"]),
('sonar',["And it's the loudest animal alive.","In total darkness... it hunts with sound!"]),
('calamaro',["Now, the giant squid.","Up to twelve meters long... with eight arms, and two giant tentacles!"]),
('occhio',["Its eyes are as big as dinner plates.","So even in the dark... it can see the whale coming!"]),
('ventose',["And look at those suckers.","Every single one... has a ring of tiny teeth!"]),
('scontro',["So, what happens when they meet?","The whale charges... but the squid grabs its head!"]),
('lotta',["The suckers cut into its skin!","The whale shakes it off... and the squid vanishes in a cloud of ink!"]),
('attacco',["But the whale can hear it... it opens its jaws... and bites!"]),
('vince',["So, the winner is... the sperm whale!"]),
('vero',["And here's the crazy part.","Nobody has ever seen this fight!","We only know it happens... because of the scars on the whales."]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.35,'lotta':.55}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'balena':.35,'sonar':.7,'calamaro':.45,'occhio':.5,'ventose':.5,'scontro':1.1,'lotta':.9,'attacco':1.9,'vince':1.4,'vero':.7,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
