import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Woolly mammoth versus saber-tooth cat.","Who would really win?"]),
('squadra',["Pick your side now!","Team mammoth... or team saber-tooth?"]),
('mam',["This is the woolly mammoth.","As heavy as an elephant... and covered in hair almost a meter long!"]),
('zanne',["And its tusks could grow over four meters long!"]),
('smi',["Now, the saber-tooth. It's not a tiger... and its arms were stronger than any cat alive today."]),
('fauci',["Its fangs were eighteen centimeters long... and its mouth opened almost twice as wide as a lion's!"]),
('scontro',["So, what if they fought?","The cat attacks from behind... and jumps on its back!"]),
('lotta',["But the mammoth throws it off!","The cat leaps again... and the tusks smash it away!"]),
('attacco',["Now the mammoth charges... and the cat grabs its face!"]),
('vero',["But here's the crazy part.","The last mammoths were still alive... when the pyramids were already built!"]),
('vince',["So, who wins?","Mammoth!","It was just too big. Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.30,'lotta':1.0,'vince':.55,'squadra':.15,'mam':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'mam':.35,'zanne':.6,'smi':.35,'fauci':.55,'scontro':1.3,'lotta':1.2,'attacco':1.1,'vero':.9,'vince':.45}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
