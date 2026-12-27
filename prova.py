import sys; from mondo import *; import mondo as W
O='/tmp/claude-0/s/212487285059/scratchpad/ot/'; prepara(300,533,8,2)
L=[('polo','o',{},(0,0,0),0,(3.4,-4.2,1.3),(.1,0,.75)),('polo','t',{},(0,0,0),0,(4.0,-4.0,1.5),(-.1,0,.70)),('polo','t',dict(bocca=.5),(0,0,0),0,(3.3,-1.2,1.15),(1.05,0,1.0)),('polo','o',dict(bocca=.4),(0,0,0),0,(3.1,-1.3,1.25),(1.05,0,1.05)),('aurora','t',dict(collo=.4,testa=.2,bocca=.4),(0,0,0),0,(0,-6.6,1.3),(-.2,0,1.5)),('polo','t',{},(0,0,0),0,(-.4,-2.5,4.6),(-.3,0,.3))]
for i in range(int(sys.argv[1]),len(L),2):
    amb,chi,p,lo,yaw,da,a=L[i]
    for o in W.ors.o+W.tri.o: o.hide_render=True
    ambiente(amb); aurora(1.) if amb=='aurora' else None; (W.ors if chi=='o' else W.tri).posa(0,{**(fermo(0) if chi=='o' else fermo_t(.4)),**p},lo,yaw); camera(da,a,24,t=0,luce=1.0); polvere([],0,0); W.S_.render.filepath=O+f'p{i}.png'; bpy.ops.render.render(write_still=True)
