import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Lion versus tiger.","Who would really win?"]),
('leone',["Let's start with the lion.","Up to two hundred and fifty kilos, and over a meter tall."]),
('criniera',["The mane makes it look huge.","And it may even protect the neck in a fight."]),
('ruggito',["Its roar can be heard eight kilometers away!"]),
('rivali',["And male lions know how to fight.","They battle their rivals, to keep their family."]),
('tigre',["Now, the tiger.","Up to three hundred kilos. The biggest cat on Earth!"]),
('denti',["It has the longest fangs of any living cat.","About as long as your finger."]),
('agguato',["And it hunts alone.","It hides... it waits... and it jumps!"]),
('scontro',["So, what happens when they meet?","The lion charges, head on."]),
('zampe',["But the tiger stands up, and strikes with its front paws."]),
('vince',["So, one on one, most experts pick... the tiger."]),
('vero',["And it really happened.","In twenty eleven, in a zoo in Turkey, a tiger killed a lion with a single blow."]),
('branco',["But in the wild, lions bring their brothers.","And against three lions, the tiger should run!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'ruggito':.75,'agguato':.7,'scontro':.75,'zampe':.6,'vince':.75,'fine':1.0,'branco':.4,'chi':.35}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
