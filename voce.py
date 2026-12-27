import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["T-Rex versus Triceratops.","Who would really win?"]),
('rex',["Let's start with the T-Rex.","Twelve meters long, and up to eight tons!"]),
('morso',["Its bite was a monster. Around eight thousand pounds of force!","It could crush solid bone."]),
('denti',["And its teeth were up to thirty centimeters long, root included!"]),
('tri',["Now, the Triceratops.","It was just as heavy... and it had three horns!"]),
('corna',["The two big ones could reach one meter. Like two giant spears!"]),
('scudo',["And behind them, a huge shield, made of solid bone."]),
('scontro',["So, what happens when they meet?","The T-Rex attacks from behind... but the Triceratops turns around!"]),
('attacco',["Now it's face to face.","One wrong move, and those horns go straight into the T-Rex!"]),
('vince',["Nobody knows for sure. But face to face, the winner is... the Triceratops!"]),
('vero',["And here's the crazy part.","A real Triceratops skull has T-Rex bite marks on its horn.","And the bone had healed. It survived the attack!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'rex':.45,'morso':.75,'denti':.45,'tri':.45,'corna':.4,'scudo':.55,'scontro':.75,'attacco':1.0,'vince':1.1,'vero':.45,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
