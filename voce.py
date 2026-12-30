import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Megalodon versus Mosasaurus.","Who would really win?"]),
('squadra',["Pick your side now!","Team shark... or team lizard?"]),
('mega',["This is Megalodon, the biggest shark that ever lived.","Some scientists think it reached twenty four meters!"]),
('denti',["Its biggest teeth were as big as your hand.","And we still find its bite marks... on whale bones!"]),
('mosa',["Now, the Mosasaurus.","It's not a dinosaur... it's a giant sea lizard, as long as a bus!"]),
('palato',["And it hides a secret.","A second set of teeth... on the roof of its mouth!"]),
('scontro',["So, what if they fought?","The Mosasaurus strikes first... and bites the shark's fin!"]),
('lotta',["But Megalodon breaks free... and rams it in the ribs!","The lizard swings its giant tail... right in the shark's face!"]),
('carica',["Now they turn... open their jaws... and charge!"]),
('vero',["But here's the crazy part. They never met!","The Mosasaurus died out... more than forty million years before Megalodon appeared."]),
('vince',["So, who wins?","Megalodon!","Did you pick the right side?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.35,'lotta':.75,'vince':.55,'squadra':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'mega':.35,'denti':.4,'mosa':.45,'palato':.55,'scontro':1.5,'lotta':1.3,'carica':.75,'vero':.35,'vince':.45}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
