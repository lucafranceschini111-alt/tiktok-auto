import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Leopard versus hyena.","Who would really win?"]),
('squadra',["Pick your side now!","Team leopard... or team hyena?"]),
('leo',["This is the leopard. A silent hunter...","and every leopard's spots are unique, just like your fingerprints!"]),
('albero',["It can even carry prey heavier than itself... straight up a tree!"]),
('iena',["Now, the spotted hyena.","It sounds like it's laughing... but that usually means it's nervous!"]),
('osso',["And its bite is so strong... it crushes bones like snacks!"]),
('scontro',["So, what if they fought?","The leopard jumps from a tree... and knocks the hyena down!"]),
('lotta',["But the hyena gets up, and bites back!","The leopard answers with its claws... left, right!"]),
('attacco',["Now they crash into each other... and nobody backs down!"]),
('vero',["But here's the crazy part.","Hyenas look like dogs... but they're actually closer to cats!"]),
('vince',["So, who wins?","Hyena!","The leopard escapes up a tree. Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.30,'lotta':.95,'vince':.55,'squadra':.15,'leo':.12}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'leo':.45,'albero':.7,'iena':1.15,'osso':.65,'scontro':1.3,'lotta':1.2,'attacco':1.1,'vero':.9,'vince':.45}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
