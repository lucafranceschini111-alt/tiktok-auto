import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["King cobra versus mongoose.","Who would really win?"]),
('cob',["Let's start with the king cobra.","The longest venomous snake on Earth. Up to eighteen feet!"]),
('occhi',["It can lift a third of its body off the ground... and look you straight in the eye."]),
('ven',["And one bite holds enough venom to kill twenty people... or even an elephant!"]),
('man',["Now, the mongoose.","It weighs less than two kilos... but it's insanely fast!"]),
('scudo',["And here's its secret. Cobra venom can't lock onto its muscles. It's not immune... but it's really hard to stop!"]),
('scontro',["So, what happens when they meet?","The cobra strikes first... and misses!"]),
('lotta',["It strikes again... but the fangs only hit fur!","The mongoose bites back, and jumps away!"]),
('attacco',["The cobra is getting slower.","One last strike... and the mongoose grabs its head!"]),
('vince',["So, most of the time, the winner is... the mongoose!"]),
('vero',["And here's the crazy part.","The king cobra isn't even a real cobra. Its scientific name means snake eater.","Because it eats other snakes... even cobras!"]),
('fine',["So, which fight should I explain next?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); g=np.zeros(int(.12*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'cob':.45,'occhi':.6,'ven':.5,'man':.5,'scudo':.5,'scontro':.9,'lotta':.9,'attacco':1.5,'vince':1.4,'vero':.7,'fine':1.0}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
