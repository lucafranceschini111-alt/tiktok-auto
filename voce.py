import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Wolf versus cougar.","Who would really win?"]),
('squadra',["Pick your side now!","Team wolf... or team cougar?"]),
('lupo',["This is the gray wolf. A marathon runner...","it can travel up to thirty miles in a single day!"]),
('ulula',["And its howl? Other wolves can hear it from over six miles away!"]),
('puma',["Now, the cougar.","For its size, it has the biggest back legs of any cat!"]),
('salto',["So it can jump eighteen feet... straight up! Like jumping onto a roof!"]),
('scontro',["So, what if they fought?","The wolf charges... but the cougar leaps, and lands right on top of it!"]),
('lotta',["But the wolf gets up, and bites back!","The cougar answers with its claws... left, right!"]),
('attacco',["Full speed... they crash into each other, and nobody backs down!"]),
('vero',["But here's the crazy part.","Cougar, puma, mountain lion... it's all the same animal! It has forty names... a world record!"]),
('vince',["So, who wins?","Cougar!","But if the whole pack shows up... run! Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.30,'lotta':.95,'vince':.55,'squadra':.15,'lupo':.12,'puma':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'lupo':.45,'ulula':1.5,'puma':.45,'salto':.75,'scontro':1.3,'lotta':1.2,'attacco':1.1,'vero':.9,'vince':.45}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
