import sys; from scene import *; import mondo as W; prepara(108,192,1,1)
erba=polvere=anelli=cubi=lambda *a,**k:None; W.riempi=W.cubi=lambda *a:None
for f in range(int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])):
    n,t,d=al(f/30); o=scena(n,t,d,f/30); g=lambda k:'%4d'%o[k][0] if k in o else '   -'; print(f,n,round(t,2),'| testa',g('c.naso'),'cappuccio',g('c.cappuccio'),'spire',g('c.mezzo'),g('c.coda'),'| muso',g('m.naso'),'corpo',g('m.centro'),'coda',g('m.coda'),'| y',int(o.get('c.cima',[0,0])[1]),int(o.get('m.fronte',[0,0])[1]),flush=True)
