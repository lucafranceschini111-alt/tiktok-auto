import numpy as np, soundfile as sf, json
from kokoro_onnx import Kokoro
S='/tmp/claude-0/s/212487285059/scratchpad/voce/'; k=Kokoro(S+'kokoro.onnx',S+'voices.bin')
R=[('chi',["Dunkleosteus versus the giant sea scorpion.","Who wins?"]),
('squadra',["Pick your side! Team Dunk... or team Scorpion?"]),
('dunk',["Dunkleosteus! No teeth... just giant blades of bone!"]),
('scorp',["The scorpion! Longer than a man... with eighteen inch claws!"]),
('scontro',["They charge! Claws grab the face... but slide right off the armor!"]),
('lotta',["Dunk slams it into the seabed! It flips... and whips back with its tail!"]),
('presa',["Then it finds the weak spot. No armor back there! The claws dig in!"]),
('vince',["Crazy part? Dunk's mouth opens in one fiftieth of a second... and sucks prey in. Crunch!","Dunkleosteus wins!"]),
('fine',["Now send this to a friend, and ask them..."])]
hz=24000; t=0.; out=[]; J=[]
for n,F in R:
    s0=t; L=[]
    if n=='chi': out.append(np.zeros(int(.10*hz),np.float32)); t+=.10
    for f in F:
        ph=k.tokenizer.phonemize(f,"en-us").replace("dˌʌŋklɪˈɑːstɪəs","dˌʌŋkəlˈɑːstɪəs"); print(ph); a,hz=k.create(ph,voice='am_fenrir',speed=1.13,lang='en-us',is_phonemes=True); i=np.flatnonzero(abs(a)>.012); a=a[max(0,i[0]-240):i[-1]+1200]; L.append([f,t,t+len(a)/hz]); gp=.10; g=np.zeros(int(gp*hz),np.float32); out+=[a.astype(np.float32),g]; t+=(len(a)+len(g))/hz
    p={'chi':.10,'squadra':.55,'dunk':.15,'scorp':.15,"scontro":.60,"lotta":.60,"presa":.60,"vince":.35,'fine':.0}.get(n,.2); g=np.zeros(int(p*hz),np.float32); out.append(g); t+=len(g)/hz; J.append(dict(n=n,a=s0,b=t,frasi=L))
sf.write('voce.wav',np.concatenate(out),hz); json.dump(J,open('tempi.json','w'),indent=1)
for q in J: print(q['n'],round(q['a'],2),round(q['b'],2),round(q['b']-q['a'],2),[(f[0][:22],round(f[1]-q['a'],2),round(f[2]-q['a'],2)) for f in q['frasi']])
