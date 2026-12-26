import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Great white shark versus orca.","Who would really win?"]),
('squalo',["Let's start with the shark.","Up to six meters long, and around two tons."]),
('morso',["Its weapon is the bite.","About three hundred teeth, with edges like a saw."]),
('senso',["And it can feel electricity!","Even the tiny pulse of a beating heart."]),
('orca',["Now, the orca.","Up to eight meters, and six tons. That's three times heavier!"]),
('sonar',["It sees with sound.","It sends out clicks... and the echo tells it exactly where the shark is."]),
('gruppo',["And it's never really alone.","Orcas hunt as a family, and teach each other how to do it."]),
('sotto',["So, what happens when they meet?","The orca comes from below... and rams!"]),
('gira',["Then, scientists think, it flips the shark upside down."]),
('fermo',["And here's the strange part.","Upside down, many sharks simply freeze. They can't fight back."]),
('vince',["So the winner is... the orca."]),
('vero',["And this isn't just a theory.","In South Africa, one orca killed a young great white in under two minutes."]),
('fuga',["After that, the other sharks disappeared for months!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'sotto':.7,'vince':.7,'fine':1.0,'gira':.35,'fuga':.4,'chi':.35}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
