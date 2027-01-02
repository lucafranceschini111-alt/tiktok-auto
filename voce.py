import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Spinosaurus versus Giganotosaurus.","Who would really win?"]),
('squadra',["Pick your side now!","Team Spino... or team Giga?"]),
('giga',["This is Giganotosaurus.","Forty five feet long... and maybe as fast as thirty miles an hour!"]),
('denti',["Its teeth were flat blades... made to slice through giant prey!"]),
('spino',["Now, Spinosaurus.","Even longer! With a sail as tall as a grown man!"]),
('fiume',["It had crocodile jaws for giant fish... and a tail like a huge paddle!"]),
('scontro',["So, what if they fought?","Spinosaurus slashes first, with its huge claws... but Giganotosaurus charges, and slams right into it!"]),
('lotta',["But Spinosaurus snaps back, and grabs its neck!","Giga breaks free... and bites. Once! Twice!"]),
('attacco',["Then Spino spins around... and whips it with that giant tail! Giga goes down!"]),
('vero',["But here's the crazy part.","The very first Spinosaurus bones... were destroyed by bombs, in World War Two!"]),
('vince',["So, who wins?","On land... Giganotosaurus! Stronger legs, deadlier bite.","But in deep water? Spino! Did you pick right?"])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.25*hz),np.float32)); t+=.25
    for f in F:
        ph=k.tokenizer.phonemize(f,'en-us').replace('spˌɪnəsˈɔːɹəs','spˌaɪnəsˈɔːɹəs').replace('ɡˌɪɡənˌɑːɾəsˈɔːɹəs','ɡˌɪɡənˌoʊɾəsˈɔːɹəs').replace('spˈiːnoʊ','spˈaɪnoʊ'); print(ph); a,hz=k.create(ph,voice='am_fenrir',speed=1.08,lang='en-us',is_phonemes=True); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp={'scontro':.25,'lotta':.60,'vince':.35,'squadra':.15,'giga':.12,'spino':.15}.get(n,.12); g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.25,'squadra':.85,'giga':.3,'denti':.35,'spino':.4,'fiume':.45,'scontro':1.0,'lotta':1.05,'attacco':1.25,'vero':.8,'vince':.8}.get(n,.22); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
