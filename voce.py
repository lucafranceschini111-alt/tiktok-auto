import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Gorilla versus grizzly bear.","Who would really win?"]),
('gorilla',["Let's start with the gorilla.","A big male can weigh over two hundred kilos."]),
('petto',["When it beats its chest, you can hear it one kilometer away!"]),
('denti',["And look at those teeth.","But it mostly eats plants. It only fights to protect its family."]),
('orso',["Now, the grizzly bear.","The biggest males weigh over three hundred kilos."]),
('artigli',["Its claws can be as long as your fingers.","And the gorilla? It has flat nails, just like you!"]),
('corsa',["The bear looks slow... but it isn't.","It can run faster than any human on Earth!"]),
('lotta',["And big males really do fight.","They battle in the river, for the best fishing spot."]),
('scontro',["So, what happens when they meet?","The gorilla charges, screaming."]),
('zampe',["But the bear stands up, and swings its claws."]),
('vince',["So, one on one, the safest bet is... the grizzly."]),
('vero',["But don't worry. In the wild, they will never meet!","Gorillas live in Africa. Grizzlies live in North America."]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'petto':.9,'corsa':.3,'lotta':.45,'scontro':.8,'zampe':.75,'vince':.9,'fine':1.0,'chi':.35}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
