import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Elephant versus rhino.","Who would really win?"]),
('ele',["Let's start with the elephant.","The biggest land animal on Earth. Up to seven tons!"]),
('tro',["Its trunk has around forty thousand muscles.","It can lift more than two hundred and fifty kilos!"]),
('zanne',["And its tusks? They're giant teeth... that never stop growing."]),
('rin',["Now, the rhino.","Two and a half tons... and it charges at forty kilometers an hour!"]),
('corno',["Its horn can reach one and a half meters. And it's made of keratin, just like your nails!"]),
('scontro',["So, what happens when they meet?","The rhino charges first... but the elephant doesn't move!"]),
('attacco',["It's almost three times heavier.","It lowers its head... and pushes the rhino over!"]),
('vince',["So, the winner is... the elephant!"]),
('vero',["And here's the crazy part.","In South Africa, young elephants without adults killed over forty rhinos.","So rangers brought in six older males. And the attacks stopped!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'ele':.45,'tro':.6,'zanne':.5,'rin':.5,'corno':.45,'scontro':.8,'attacco':1.1,'vince':1.5,'vero':.6,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
