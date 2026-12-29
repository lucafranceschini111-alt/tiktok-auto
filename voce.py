import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Hippo versus crocodile.","Who would really win?"]),
('ippo',["Let's start with the hippo.","It looks funny... but it can weigh over three tons!"]),
('zanne',["Now look inside that mouth.","Teeth up to half a meter long!"]),
('fondo',["And it can't really swim.","It walks... on the bottom of the river!"]),
('cocco',["Now, the Nile crocodile.","Up to five meters long... and it can wait for hours, without moving."]),
('morso',["Its bite is one of the strongest on Earth.","And when it grabs you... it spins!"]),
('scontro',["So, what happens when they meet?","The crocodile attacks first... and bites the leg!"]),
('lotta',["But that skin can be five centimeters thick!","The hippo shakes it off... and opens its giant mouth!"]),
('attacco',["One bite... and the crocodile flies back into the river!"]),
('vince',["So, the winner is... the hippo!"]),
('vero',["And here's the crazy part.","This monster eats grass! And its closest living relatives?","Whales... and dolphins!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.35,'lotta':.45}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'ippo':.35,'zanne':.6,'fondo':.6,'cocco':.4,'morso':1.0,'scontro':.8,'lotta':.75,'attacco':1.6,'vince':1.3,'vero':.7,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
