import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Anaconda versus Komodo dragon.","Who would really win?"]),
('squadra',["Pick your side now!","Team snake... or team dragon?"]),
('ana',["This is the green anaconda, the heaviest snake on Earth.","A big female can weigh more than a grown man!"]),
('stretta',["It has no venom.","It wraps around its prey... and squeezes until the blood stops moving!"]),
('kom',["Now, the Komodo dragon.","The biggest lizard alive... up to three meters long!"]),
('ferro',["Its teeth are tipped with real iron...","and its bite is loaded with venom!"]),
('scontro',["So, what if they fought?","The dragon attacks first... and bites the snake!"]),
('lotta',["But the anaconda strikes back... right on the neck!","The dragon spins... and whips it with its tail!"]),
('spire',["Now the snake wraps around it... once... twice... and squeezes!"]),
('vero',["But here's the crazy part. Females of both species can have babies... with no male at all!","Scientists proved it, with DNA tests."]),
('vince',["So, who wins?","Anaconda!","Its squeeze beats venom. Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        a,hz=k.create(f,voice='am_fenrir',speed=1.08,lang='en-us'); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.35,'lotta':.75,'vince':.55,'squadra':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.35,'squadra':.9,'ana':.4,'stretta':.6,'kom':.4,'ferro':.5,'scontro':1.4,'lotta':1.3,'spire':1.0,'vero':.35,'vince':.45}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
