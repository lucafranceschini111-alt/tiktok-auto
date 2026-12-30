import sys; from mondo import *; import mondo as W
prepara(540,960,12,2); O='/tmp/claude-0/s/212487285059/scratchpad/lt/'; os.makedirs(O,exist_ok=True)
def f(n): bpy.context.view_layer.update(); S=W.S_.render; S.filepath=O+n; bpy.ops.render.render(write_still=True); print(n,flush=True)
w=sys.argv[1]
def via(): nascondi(); W.tempo(1.); W.SUP.hide_render=False
if w=='a':
    via(); W.mega.posa(0,(0,0,2.2),(1,-.25,0),fase=1,bocca=.45); W.mosa.posa(0,(.3,0,-1.8),(1,-.25,0),fase=2,bocca=.5); camera((0,-13.5,.2),(0,0,.1),36,f=2,luce=2.); f('a.png')
    via(); W.mega.posa(0,(0,0,0),(.75,-1,.0),fase=1,bocca=.6); k=W.mega.posa(0,(0,0,0),(.75,-1,.0),fase=1,bocca=.6)['naso']; camera(k+[.6,-4.2,-.7],k+[-.4,.6,-.1],36,f=3,luce=2.); f('b.png')
if w=='b':
    via(); k=W.mosa.posa(0,(0,0,0),(.6,-1,.0),fase=1,bocca=.75)['naso']; camera(k+[.5,-3.0,-1.0],k+[-.3,.5,-.1],36,f=3,luce=2.); f('c.png')
    via(); W.OSS.posa((0,0,-1.5),.25); W.DEN.posa((-1,-1,3.),.3); W.MAN.posa((1,-1,3.),-.2); W.BUS.posa((0,1,5.5),0); camera((.5,-12.5,2),(0,0,1.8),36,f=3,luce=2.); f('d.png')
