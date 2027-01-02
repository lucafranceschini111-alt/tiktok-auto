import sys; from scene import *; import mondo as W; prepara(108,192,1,1); W.riempi=W.cubi=lambda *a:None; W.colora=lambda *a:None
i,n=int(sys.argv[1]),int(sys.argv[2]); a,b=NF*i//n,min(NF,NF*(i+1)//n+1); P=[]; S=[]
for f in range(a,b): T=f/30; nm,t,d=al(T); o=scena(nm,t,d,T); P.append({k:v for k,v in o.items() if k!='flash'}); S.append((nm,round(t,2)))
M=[]
for j in range(1,len(P)):
    if S[j][0]!=S[j-1][0]: continue
    for w in('s','g','o'):
        D=[math.hypot(P[j][k][0]-P[j-1][k][0],P[j][k][1]-P[j-1][k][1]) for k in P[j] if k in P[j-1] and k[0]==w]
        if D: M.append((round(np.median(D)),round(max(D)),w,a+j,*S[j]))
print('PUNTI',a,b,sorted(M,reverse=True)[:9],flush=True)
