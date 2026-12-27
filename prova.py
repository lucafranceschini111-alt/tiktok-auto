import sys; from mondo import *; import mondo as W
O='/tmp/claude-0/s/212487285059/scratchpad/ot/'; os.makedirs(O,exist_ok=True); w=int(sys.argv[2]); prepara(w,w*16//9,8,2)
L=[('giorno','r',{},(0,0,0),0,(4.2,-6.2,1.5),(-.2,0,1.05)),('giorno','t',{},(0,0,0),0,(4.4,-4.6,1.4),(.0,0,.8)),('lava','r',dict(bocca=.55),(0,0,0),0,(4.2,-2.2,1.7),(1.35,0,1.62)),('lava','t',dict(bocca=.2),(0,0,0),0,(4.4,-2.6,1.2),(1.05,0,.95)),
 ('lava','r',due(.35,**RP),(0,0,0),0,(.4,-8.6,1.2),(-.2,0,1.05)),('giorno','t',quattro(.3,**TP),(0,0,0),0,(.2,-6.4,1.2),(0,0,.75)),('giorno','r',due(.12,**RC),(0,0,0),0,(3.5,-7.6,1.0),(0,0,1.1)),('museo','f',{},0,0,(0,-4.6,1.5),(0,0,1.15))]
for i in range(int(sys.argv[1]),len(L),2):
    amb,chi,p,lo,yaw,da,a=L[i]
    for o in W.rex_.o+W.tri.o: o.hide_render=True
    ambiente(amb); camera(da,a,24,t=0,luce=1.2)
    if chi=='f': fossile((0,0,1.2),rz(-.5),1.25,1,0)
    else: B=W.rex_ if chi=='r' else W.tri; B.posa(0,{**(fermo_r(0) if chi=='r' else fermo_c(.4)),**p},lo,yaw)
    natura(2.); polvere([],0,0); W.S_.render.filepath=O+f'p{i}.png'; bpy.ops.render.render(write_still=True)
