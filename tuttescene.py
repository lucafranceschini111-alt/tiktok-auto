import sys; from scene import *; prepara(108,192,1,1); a,b=int(sys.argv[1]),int(sys.argv[2]); err=set(); n=0
for f in range(int(NF*a/b),int(NF*(a+1)/b),11):
    T=f/FPS; nm,t,d=al(T)
    try: scena(nm,t,d,T); n+=1
    except Exception as e: err.add((nm,repr(e)))
print('SCENE',n,'errori:',err)
