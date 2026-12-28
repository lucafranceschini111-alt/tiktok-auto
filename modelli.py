import sys; from mondo import *; import mondo as W
q=int(sys.argv[1]); prepara(400,560,8,2); O=sys.argv[2]
def r_(n,da,a,ang): camera(da,a,ang,mano=0); erba(0,1.,togli=[(0,0,1.6)]); polvere([],0,0); anelli(0,[]); anelli(1,[]); bpy.context.view_layer.update(); W.S_.render.filepath=f'{O}/{n}.png'; bpy.ops.render.render(write_still=True)
W.cob_.o[0].hide_render=W.man_.o[0].hide_render=W.naj_.o[0].hide_render=True
if q==0:
    ambiente('savana'); K=W.cob_.posa(0,dict(C=rizzata(0),cappa=1,lingua=1,t=.1,dir=(1,-.5,0))); r_('a1',(3.6,-6,1.5),(0,0,1.25),28); r_('a2',tuple(K['naso']+A(1.3,-1.5,.15)),tuple(K['nuca']+A(.1,0,-.1)),26); W.cob_.posa(0,dict(C=lancio((2.1,0,.4)),cappa=.4,bocca=1.,dir=(1,0,-.1))); r_('a3',(2.0,-6,1.3),(.6,0,.6),28); ambiente('sera'); W.cob_.posa(0,dict(C=striscia(0),cappa=0,lingua=1,t=.1)); r_('a4',(2.2,-5.0,1.5),(-1.6,0,.2),30)
else:
    ambiente('savana'); W.man_.posa(0,fermo_m(0)); r_('b1',(1.8,-3.6,1.0),(-.1,0,.4),26); r_('b2',(2.1,-1.1,.8),(.75,0,.54),22); W.man_.posa(0,dritta(0)); r_('b3',(2.6,-3.6,1.0),(-.3,0,.8),28); ambiente('sera'); W.man_.posa(0,{**corsa_m(.1),'pelo':1.,'bocca':.6}); r_('b4',(.8,-3.9,.8),(-.2,0,.45),28)
