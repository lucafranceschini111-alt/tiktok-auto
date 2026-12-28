import sys; from scene import *; prepara(108,192,1,1); a,b=int(sys.argv[1]),int(sys.argv[2]); P=[]
for f in range(a,b): T=f/30; nm,t,d=al(T); o=scena(nm,t,d,T); P.append({k:v for k,v in o.items() if k!='flash'})
M=[(a+i+1,max((math.hypot(P[i+1][k][0]-P[i][k][0],P[i+1][k][1]-P[i][k][1]),k) for k in P[i] if k in P[i+1])) for i in range(len(P)-1)]
print('PUNTI',len(P),sorted(((round(v[0]),v[1],f) for f,v in M),reverse=True)[:7],flush=True)
