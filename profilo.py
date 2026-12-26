"""profilo.py lato campioni nomi.. : immagini profilo quadrate"""
from mondo import *
import mondo as W
def img(n):
    sq,orc=W.sq,W.orc
    for o in sq.o+orc.o+W.ANELLI+[W.FONDO,W.PESCI]: o.hide_render=True
    W.SUP.hide_render=False; T=9.3
    if n=='squalo':
        sq.posa(0,(0,0,0),(1,0,.03),0,.8,.5,bocca=.66); a=math.radians(-34); r=4.0; camera((2.0+r*math.cos(a),r*math.sin(a),-.55),(1.72,0,-.06),20.5,f=30,luce=2.6)
    elif n=='orca':
        orc.posa(0,(0,.9,.0),(.42,-1,.06),-.1,1.,.6,bocca=.30); camera((.5,-6.3,-.95),(.60,0,.03),19.6,f=30,luce=2.4)
    elif n=='faccia':  # testa contro testa
        sq.posa(0,(-2.35,.9,.95),(1,-.62,-.05),-.05,.8,.5,bocca=.64); orc.posa(0,(2.75,1.5,-.75),(-1,-.85,.10),.05,1.,.6,bocca=.30); camera((.05,-8.2,-.75),(-.05,0,.0),19,f=30,luce=2.4)
    elif n=='sopra':  # squalo sopra, orca sotto, diagonali
        sq.posa(0,(-1.35,.2,1.25),(1,-.62,-.12),-.1,.8,.5,bocca=.62); orc.posa(0,(1.75,.3,-1.45),(-1,-.70,.12),.1,1.,.6,bocca=.28); camera((.0,-8.6,-.3),(.0,0,-.05),26,f=30,luce=2.4)
    W.bolle([],0); W.neve((0,0,0),T); tempo(T); W.S_.render.filepath=os.path.abspath(f'profilo/{n}-{L}.png'); bpy.ops.render.render(write_still=True); print('FATTO',n,flush=True)
L=int(sys.argv[1]); prepara(L,L,int(sys.argv[2]),4)
for n in sys.argv[3:]: img(n)
