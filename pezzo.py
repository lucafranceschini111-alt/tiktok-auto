"""pezzo.py k n : disegna il pezzo k di n (fotogrammi consecutivi) a piena qualità"""
import time; from scene import *
k,n=int(sys.argv[1]),int(sys.argv[2]); solo=[s for s in (sys.argv[3] if len(sys.argv)>3 else '').split(',') if s]
F=[f for f in range(NF) if not solo or al(f/FPS)[0] in solo]; F=F[len(F)*k//n:len(F)*(k+1)//n]; g=json.load(open('giro.json')); F=list(range(*g['lista'][k])) if g.get('lista') else F; os.makedirs('fot',exist_ok=True); prepara(1080,1920,int(os.environ.get('CAMP','14')),os.cpu_count()); P={}
for f in F:
    t0=time.time(); T=f/FPS; nm,t,d=al(T); P[f]=scena(nm,t,d,T); W.S_.render.filepath=os.path.abspath(f'fot/{f:04d}.png'); bpy.ops.render.render(write_still=True); print('FOT',f,nm,round(time.time()-t0,1),flush=True)
if F: json.dump(P,open(f'fot/pun{F[0]:04d}.json','w')); json.dump(dict(v=f'v{F[0]:04d}.mp4',F=F),open(f'fot/fot-{F[0]:04d}.json','w')); print('INIZIO',F[0],len(F))
