import sys; from mondo import *; import mondo as W
O='/tmp/claude-0/s/212487285059/scratchpad/ic/'; os.makedirs(O,exist_ok=True); w=int(sys.argv[2]); prepara(w,w*16//9,8,2)
ap=dict(bocca=1.15,testa=.42,collo=.12)
L=[('riva','i',{},(3.6,-4.2,1.2),(.15,0,.5)),('riva','c',{},(3.4,-4.4,1.6),(-.1,0,.25)),('riva','i',ap,(3.6,-2.4,1.0),(.75,0,.62)),('riva','c',dict(bocca=.6,testa=.25),(2.6,-1.6,.75),(1.1,0,.38)),
 ('riva','i',dict(bocca=1.2,testa=.5,collo=.15),(2.9,-.5,.75),(.9,0,.62)),('riva','i',corsa_i(.15),(.1,-5.2,.9),(.1,0,.45)),('mare','w',{},(1.2,-6.,1.2),(0,0,1.5)),('sotto','i',{**passo_i(.3)},(1.6,-4.4,.9),(.2,0,.8))]
for i in range(int(sys.argv[1]),len(L),2):
    amb,chi,p,da,a=L[i]
    for o in W.ipp.o+W.coc.o: o.hide_render=True
    ambiente(amb); erba(1.,1.,togli=[(0,0,3.)]); camera(da,a,24,t=0,luce=1.5)
    if chi=='i': W.ipp.posa(0,{**fermo_i(.4),**p})
    elif chi=='c': W.coc.posa(0,{**fermo_c(.4),**p})
    else: nuotatore(0,1.,(-.1,.8,2.0),.35,1.25); nuotatore(1,.6,(.35,-1.0,1.0),.25,.62); W.ipp.posa(0,passo_i(.2),(-.4,-.3,0),sc=.55)
    if amb in('sotto','mare'): fondale(1.); W.ERBA.hide_render=True
    if amb=='sotto': fiume(1.,z0=2.3,tinta='#8fe8e0',nin=False)
    polvere([],0,0); anelli(0,[]); anelli(1,[]); W.S_.render.filepath=O+f'p{i}.png'; bpy.ops.render.render(write_still=True)
