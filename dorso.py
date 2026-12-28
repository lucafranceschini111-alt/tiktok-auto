import sys; from scene import *; import mondo as W; prepara(108,192,1,1); a,b=int(sys.argv[1]),int(sys.argv[2]); U_=[]; orig=rivali.Serpe.telaio
def tel(f,p):
    X,T,B,N=orig(f,p)
    if p.get('su',1) and T[int(.8/f.V)][2]>.6: F=np.array(p['dir'],float); F[2]=0; F/=np.linalg.norm(F); r_=A(0,0,.28)-F; j=int(.8/f.V); g=r_-T[j]*(T[j]@r_); U_.append((round(float(N[j]@g/np.linalg.norm(g)),2),N[::12].copy()))
    else: U_.append((1.,N[::12].copy()))
    return X,T,B,N
erba=polvere=anelli=cubi=lambda *a,**k:None; W.riempi=W.cubi=lambda *a:None; rivali.Serpe.telaio=tel; R=[]; ini=None
for f in range(a,b):
    n,t,d=al(f/30); U_.clear(); o=scena(n,t,d,f/30)
    if U_: g=min(q[0] for q in U_); s_=0 if ini is None or ini[0]!=n else float(np.degrees(np.arccos(np.clip((U_[0][1]*ini[1]).sum(1),-1,1))).max()); ini=(n,U_[0][1]); R.append((f,n,g,round(s_)))
    else: ini=None
print('DORSO',a,b,'peggiore',min(R,key=lambda q:q[2]),'scatti',sorted(R,key=lambda q:-q[3])[:4],flush=True)
