import subprocess,json,numpy as np
z=subprocess.run(['ffmpeg','-loglevel','error','-i','chi-vince-megalodonte-mosasauro.mp4','-vf','scale=108:192','-f','rawvideo','-pix_fmt','gray','-'],stdout=subprocess.PIPE).stdout
f=np.frombuffer(z,np.uint8).reshape(-1,192,108).astype(float); d=abs(np.diff(f,axis=0)).mean((1,2)); J=json.load(open('tempi.json')); c=[round(j['a']*30) for j in J]; m=np.array([np.median(d[max(0,i-6):i+7]) for i in range(len(d))])
print(len(f),'fermi',int((d<.05).sum()),'salti',[(i+1,round(d[i],1),round(m[i],1)) for i in range(len(d)) if d[i]>4*m[i]+2]); print('cambi scena',c)
