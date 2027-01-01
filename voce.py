import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Honey badger versus wolverine.","Who would really win?"]),
('squadra',["Pick your side now!","Team honey badger... or team wolverine?"]),
('tasso',["This is the honey badger.","Guinness World Records named it the most fearless animal on Earth!"]),
('pelle',["Grab it by the neck... and it spins around inside its own loose skin, and bites you back!"]),
('ghio',["Now, the wolverine.","It can smell a meal buried under twenty feet of snow!"]),
('morso',["And its jaws can crush frozen meat... and even solid bone!"]),
('scontro',["So, what if they fought?","The honey badger charges first... but the wolverine leaps, and lands right on top of it!"]),
('lotta',["But the honey badger twists around, and bites back!","The wolverine answers with its claws... left, right!"]),
('attacco',["They crash into each other... and roll away in a ball of teeth and claws!"]),
('vero',["But here's the crazy part.","These two monsters belong to the same family... as the tiny, cute weasel!"]),
('vince',["So, who wins?","Wolverine! It's bigger, and stronger.","But the honey badger? It gets right back up! Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.30,'lotta':.95,'vince':.40,'squadra':.15,'tasso':.12,'ghio':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'tasso':.45,'pelle':.45,'ghio':.95,'morso':.75,'scontro':1.2,'lotta':1.2,'attacco':1.15,'vero':.9,'vince':.75}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
