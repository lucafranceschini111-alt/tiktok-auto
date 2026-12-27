import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Polar bear versus walrus.","Who would really win?"]),
('orso',["Let's start with the polar bear.","A big male can weigh over five hundred kilos."]),
('naso',["Its nose is incredible.","It can smell a seal hiding under a meter of snow!"]),
('nuota',["And it can swim for days. One bear swam for nine days straight!"]),
('tric',["Now, the walrus.","A big male can weigh one and a half tons. That's three polar bears!"]),
('zanne',["Its tusks can grow up to one meter.","It hooks them into the ice, to pull itself out of the water!"]),
('pelle',["And its skin is up to four centimeters thick.","With a huge layer of fat underneath."]),
('scontro',["So, what happens when they meet?","The bear charges... but the walrus doesn't run!"]),
('attacco',["Claws and teeth can't get through that skin.","And one hit from those tusks can kill a bear."]),
('vince',["So, the winner is... the walrus!"]),
('vero',["But bears are smart.","The Inuit say some bears throw ice at the walrus's head!","Scientists studied those stories. They think it's rare... but real!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'orso':.25,'naso':.5,'nuota':.4,'tric':.45,'zanne':.6,'pelle':.35,'scontro':.7,'attacco':.8,'vince':1.1,'vero':.35,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
