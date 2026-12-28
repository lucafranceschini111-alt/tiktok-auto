import sys; from mondo import *; import mondo as W
O='/tmp/claude-0/s/212487285059/scratchpad/ot/'; os.makedirs(O,exist_ok=True); w=int(sys.argv[2]); prepara(w,w*16//9,8,2)
L=[('savana','e',{},(4.6,-5.2,1.5),(.25,0,1.0)),('savana','n',{},(3.0,-3.6,1.0),(.1,0,.5)),('sera','e',{**fermo_e(.3),**tromba(.3,1.),'ore':1.15,'bocca':.35},(5.2,-2.6,1.5),(.5,0,1.25)),('sera','n',corsa_n(.12),(1.2,-4.2,.8),(.1,0,.5)),
 ('savana','e',passo_e(.5),(.2,-6.6,1.2),(.2,0,1.0)),('savana','n',dict(bocca=.25),(2.6,-1.5,.75),(.95,0,.52)),('savana','e',{},(3.2,-2.1,1.7),(1.15,0,1.45)),('sera','e',{**passo_e(.2,EC),'ore':.9},(4.6,-5.0,.8),(.2,0,1.0))]
for i in range(int(sys.argv[1]),len(L),2):
    amb,chi,p,da,a=L[i]
    for o in W.ele_.o+W.rin_.o: o.hide_render=True
    ambiente(amb); erba(1.,1.,togli=[(0,0,.9)]); camera(da,a,24,t=0,luce=1.1); B=W.ele_ if chi=='e' else W.rin_; B.posa(0,{**(fermo_e(0) if chi=='e' else fermo_n(.4)),**p}); polvere([],0,0); anelli(0,[]); anelli(1,[]); W.S_.render.filepath=O+f'p{i}.png'; bpy.ops.render.render(write_still=True)
