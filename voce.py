import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Jaguar versus caiman.","Who would really win?"]),
('giag',["Let's start with the jaguar.","A big male can weigh over one hundred kilos."]),
('nuota',["And unlike most cats, it loves water!","It swims, and it hunts, right in the river."]),
('morso',["But its real weapon is the bite.","For its size, it's the strongest of all the big cats!"]),
('caim',["Now, the caiman.","The biggest males can reach three meters."]),
('denti',["Look inside that mouth. More than seventy teeth!","And when one breaks, a new one grows."]),
('corazza',["Its back is covered in armor.","Bony plates, right under the skin."]),
('occhi',["It hides in the water. Only its eyes stick out..."]),
('scontro',["So, what happens when they meet?","The jaguar waits on the bank... and jumps!"]),
('attacco',["One bite, on the back of the head. And the caiman can't fight back."]),
('vince',["So, the winner is... the jaguar!"]),
('vero',["And this is real. It happens in Brazil!","In one study, about one jaguar kill in four was a caiman."]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'nuota':.35,'morso':.5,'caim':.3,'denti':.3,'corazza':.3,'occhi':1.0,'scontro':.7,'attacco':.55,'vince':1.1,'fine':1.0,'chi':.35}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
