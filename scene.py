from mondo import *
import mondo as W
P_={}  # punti da scrivere sullo schermo
def nuoto(t,hz): return 2*np.pi*hz*t
def scena(n,t,d,T):
    """n nome, t secondi dall'inizio della scena, d durata, T tempo del video"""
    sq,orc=W.sq,W.orc; K={}; W.FONDO.hide_render=True; W.SUP.hide_render=True; W.PESCI.hide_render=True; E=[]; an=[None,None]; u=t/d; c=(0,0,0); sc=0
    for o in sq.o+orc.o+W.ANELLI: o.hide_render=True
    if n in('chi','fine'):
        if n=='fine': tt=t-d
        else: tt=t
        W.SUP.hide_render=False
        K['s']=sq.posa(0,(-.35+.16*tt,0,2.35),(1,-.42,-.02),0,nuoto(T if n=='chi' else tt,.62),.9,piega=.12*math.sin(tt),bocca=.10+.05*math.sin(tt*1.4)); K['o']=orc.posa(0,(.25-.16*tt,.4,-2.0),(-1,-.42,.04),0,nuoto(tt if n=='fine' else T,.42),.75,piegav=.06)
        z=mix(13.8,12.6,ls(tt,-3,3.3)); camera((.0,-z,.1),(0,0,.25),36,t=tt,f=2.2)
    elif n=='squalo':
        x=1.5*t; K['s']=sq.posa(0,(x,0,0),(1,0,.02),.05*math.sin(t*2),nuoto(t,.8),1.05,bocca=.12); k=ls(t,.7,2.1); a=mix(-22,-88,k); r=mix(4.2,11.6,k); cx=mix(1.7,-.35,k); camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(-.7,.5,k)),(x+cx,0,mix(.05,.15,k)),36,t=t,f=1.4); c=(x,0,0); W.SUP.hide_render=False
    elif n=='morso':
        x=.7*t; b=mix(.06,.62,ls(t,.25,1.5)); b=mix(b,.0,ls(t,2.55,2.68)); b=mix(b,.70,ls(t,3.0,3.45)); av=ls(t,3.0,4.1)*1.1; K['s']=sq.posa(0,(x+av,0,0),(1,0,.03),.06*math.sin(t*1.7),nuoto(t,.6),.55,bocca=b); a=mix(-48,-20,ls(t,0,3)); r=mix(3.0,2.5,u); cx=1.95; camera((x+cx+r*math.cos(math.radians(a)),r*math.sin(math.radians(a)),mix(-.35,-.62,u)),(x+cx+av*.4,0,-.05),36,t=t,scossa=.05*math.exp(-abs(t-2.68)*9)*(t>2.6),f=9,luce=2.6); c=(x+2,0,0); E=[(2.62,(x+2.2,0,-.2),40,.5)]
    elif n=='senso':
        f=np.array([1.35+.1*math.sin(t*2),-.3,-2.35+.08*math.sin(t*3)]); k=ls(t,.9,3.4); l=mix(np.array([-2.2,1.2,3.0]),np.array([-.55,.35,.95]),k); av=mix(np.array([1,-.55,-.15]),np.array([.75,-.35,-.95]),ls(t,.8,2.2)); K['s']=sq.posa(0,l,av,.12*math.sin(t*1.5),nuoto(t,.75),.85,piega=.25*math.sin(t*1.2),bocca=.25*ls(t,2.4,3.4)); W.PESCI.hide_render=False
        P=W.Pp.copy()*.13; P[:,1]+=np.where(P[:,0]<0,-P[:,0]*.5*math.sin(t*11),0); v=np.zeros((len(W.Pp)*46,3)); z=np.zeros(len(v)); M=np.array([[.9,-.4,0],[.4,.9,0],[0,0,1]]); v[:len(W.Pp)]=P@M.T+f; z[:len(W.Pp)]=.13; cubi(W.PESCI,v,z); K['p']=dict(centro=f)
        cen=[]; ds=[]
        for j in range(5):
            e=t*1.35-j*.5; e=(t-.15-j*.62-(.16 if j%2 else 0))
            if 0<e<1.5: a,b=anello(1,f,(0,1,.12),.3+e*2.5,.075*(1-e/1.5),30+0*j); cen.append(a); ds.append(b)
        if cen: a,b=np.concatenate(cen),np.concatenate(ds); a=np.concatenate([a,np.zeros((150-len(a),3))]); b=np.concatenate([b,np.zeros(150-len(b))]); an[1]=(a,b)
        camera((.2,-9.6,-.2),(.05,0,.15),36,t=t,f=1.8); c=(0,0,0)
    elif n=='orca':
        if t<.92: K['o']=orc.posa(0,(0,mix(3.2,1.0,u*3),.2),(.32,-1,.02),.12,nuoto(t,.5),.6,bocca=.05+.22*ls(t,.2,.9)); camera((.35,-6.1,-1.05),(.35,0,.1),36,t=t,f=2.4,luce=2.0); W.SUP.hide_render=False
        else:
            x=1.3*t; K['o']=orc.posa(0,(x+.05,0,1.75),(1,0,0),0,nuoto(t,.45),.7); K['s']=sq.posa(0,(x+.05,0,-1.95),(1,0,0),0,nuoto(t,.8),.8,bocca=.08); r=mix(15.0,14.0,ls(t,.9,4)); camera((x+.6,-r,.2),(x-.3,0,.1),36,t=t,f=2.6); c=(x,0,0); W.SUP.hide_render=False
    elif n=='sonar':
        o=np.array([-.55,.2,-3.0]); K['o']=orc.posa(0,o,(.38,.15,.95),0,nuoto(t,.42),.5,bocca=.0); eco=max([math.exp(-((t-q)/.16)**2) for q in(2.55,3.35,4.15)]); sp=np.array([.75+.1*t,1.3,4.3]); K['s']=sq.posa(0,sp,(-1,-.5,.02),0,nuoto(t,.7),.8,luce=.9*eco); m=K['o']['melone']; v=(sp-m)/np.linalg.norm(sp-m); D=float(np.linalg.norm(sp-m))
        for i,(base,vv) in enumerate(((1.15,3.1),(2.75,3.1))):
            cen=[];ds=[]
            for j in range(5):
                e=(t-base-j*(.4 if i==0 else .4)); q=e*vv
                if 0<e and q<D-.6: 
                    pos=m+v*q if i==0 else sp-v*(q+.6); R=.25+.28*q if i==0 else .9-.12*q; a,b=anello(i,pos,v,R,.075 if i==0 else .07,30); cen.append(a); ds.append(b)
            if cen: a,b=np.concatenate(cen),np.concatenate(ds); an[i]=(np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
        W.SUP.hide_render=False; camera((.3+.5*u,-13.4,-.6),(.1,0,.55),36,t=t,f=2.4)
    elif n=='gruppo':
        W.FONDO.hide_render=False; W.SUP.hide_render=False; x=1.5*t; z0=-5.4
        K['o']=orc.posa(0,(x,.2,z0+1.0),(1,-.1,.03),0,nuoto(t,.45),.75); K['o2']=orc.posa(1,(x-1.5,3.2,z0-1.25),(1,-.05,.02),.05,nuoto(t,.48)+1.5,.75,sc=.84); K['o3']=orc.posa(2,(x+.9,-1.2,z0-.95),(1,-.12,.05),-.05,nuoto(t,.7)+.7,.85,sc=.48); a=math.radians(mix(-38,-62,ls(t,0,d))); r=mix(11.5,10.5,u); camera((x+r*math.cos(a),r*math.sin(a),z0-1.9),(x+.1,0,z0+.1),36,t=t,f=2.2); c=(x,0,z0); pesci(t,(3.5,4.6,z0-.6),(1,.1,0),(4.5,2,2.2),vel=1.1,paura=K['o']['naso'])
    elif n=='sotto':
        ti=3.22; k=ls(t,1.3,ti)**1.7; col=max(0,t-ti); W.SUP.hide_render=False
        lo=np.array([-.1,.15,mix(-13.,-1.15,min(1,max(0,(t-1.35)/(ti-1.35)))**1.55)+1.6*(1-math.exp(-col*2.2))]); K['o']=orc.posa(0,lo,(.10,.05,1),-math.pi/2+.25,nuoto(t,1.05),1.0 if t<ti else .5,bocca=.30*ls(t,2.6,3.2))
        q=1-math.exp(-col*2.6); K['s']=sq.posa(0,(-.35+.32*min(t,ti)-.2+.5*q,.0,2.95+1.45*q),(1,-.30,.02+.9*q),1.15*q,nuoto(t,.7 if t<ti else 1.2),.85,piega=-1.0*q*math.exp(-col),bocca=.08+.55*q); E=[(ti-.05,(0,-.2,2.5),190,3.0)]; sc=.32*math.exp(-col*4) if col>0 else 0; camera((2.0,-13.2,mix(3.4,1.2,ls(t,1.0,3.2))),(0,0,mix(1.9,.9,ls(t,1.0,3.0))+.8*q),36,scossa=sc,t=t,f=2.6)
    elif n=='gira':
        W.SUP.hide_render=False; r=math.pi*ls(t,.55,2.55); K['s']=sq.posa(0,(.1,-.2,.95+.15*math.sin(r)),(1,-.28,.04),r,nuoto(t,mix(1.1,.35,u)),mix(.85,.25,u),piega=.5*math.sin(r),bocca=.32,ali=.15*math.sin(t*7)*(1-u)); K['o']=orc.posa(0,(-.55,.75-.1*u,-1.35-.1*math.sin(r)),(1,-.34,.30),-.55*math.sin(r),nuoto(t,.6),.6,bocca=.16); a=math.radians(mix(-66,-96,u)); R=11.4; camera((R*math.cos(a),R*math.sin(a),-.2),(0,0,0.),36,t=t,f=2.4); E=[(.2,(.4,-.3,.6),60,.9),(1.4,(1.6,-.5,1.),50,.6)]
    elif n=='fermo':
        W.SUP.hide_render=False; m=1-ls(t,.6,1.7); z=.9-.14*t; K['s']=sq.posa(0,(0,0,z),(1,0,-.05),math.pi+.10*math.sin(t*.8),nuoto(t,.3),.35*m+.02,bocca=.22,piega=.10); a=math.radians(mix(-28,-82,ls(t,.2,4.6))); R=mix(6.6,10.6,ls(t,.3,3.4)); camera((mix(.9,0,u)+R*math.cos(a),R*math.sin(a),z-mix(1.4,.6,u)),(mix(1.1,-.2,ls(t,.2,3)),0,z+.05),36,t=t,f=1.7); q=t*.55; K['o']=orc.posa(0,(5.5*math.cos(q+1.6),7.5+2.5*math.sin(q+1.6),-2.2),(-math.sin(q+1.6),.45*math.cos(q+1.6),0),.15,nuoto(t,.4),.6); E=[(.6,(2.2,0,z),30,.25),(2.4,(2.2,0,z-.2),25,.2)]
    elif n=='vince':
        W.SUP.hide_render=False; k=ls(t,0,2.3); K['o']=orc.posa(0,(mix(-.9,.05,k),mix(6.0,.4,k),mix(-3.2,.1,k)),(.30,-1,.34),-.22*(1-k),nuoto(t,.55),.75,bocca=.10+.16*ls(t,.9,1.4),ali=-.25*math.sin(t*2)); camera((.5,-6.6,-1.7),(.25,0,mix(-.5,.25,k)),36,t=t,fuoco=float(np.linalg.norm(np.array([.5,-6.6,-1.7])-K['o']['naso'])),f=3,luce=2.0)
    elif n=='vero':
        W.FONDO.hide_render=False; W.SUP.hide_render=False; x=2.3*t-7.5; z0=-6.4; g=mix(4.9,3.0,ls(t,.6,5.0)); y=.7*math.sin(t*1.9); yo=.7*math.sin((t-.45)*1.9); vy=.7*1.9*math.cos(t*1.9); vo=.7*1.9*math.cos((t-.45)*1.9)
        K['s']=sq.posa(0,(x+g-1.1,y,z0+.55+.35*math.sin(t*1.2)),(2.3,vy,.42*math.cos(t*1.2)),-.35*math.cos(t*1.9),nuoto(t,1.7),1.1,piega=.35*math.sin(t*1.9),sc=.5,bocca=.1); K['o']=orc.posa(0,(x-1.45,yo,z0+.05),(2.3,vo*.8,.06),-.22*math.cos((t-.45)*1.9),nuoto(t,.95),1.0,bocca=.05+.33*ls(t,4.2,5.3)); a=math.radians(mix(-52,-34,u)); R=13.2; camera((x+.2+R*math.cos(a),R*math.sin(a),z0+mix(2.6,1.2,u)),(x+.35,0,z0+.15),36,t=t,f=2.2); c=(x,0,z0); pesci(t,(0,2.6,z0-.9),(1,.0,0),(5,2.2,1.6),vel=1.35,paura=K['s']['naso'])
    elif n=='fuga':
        W.FONDO.hide_render=False; W.SUP.hide_render=False; z0=-6.4
        for i,(x,y,z,s,f) in enumerate(((-.6,0,0,1,0),(1.5,2.6,1.7,.85,1.4),(-1.6,5.,2.6,.9,2.2),(1.0,7.5,-.2,.8,3.1))): K['s' if i==0 else f's{i}']=sq.posa(i,(x+.1*t,y+2.6*t,z0+z),(.10+.1*math.sin(t+f),1,.03),.08*math.sin(t+f),nuoto(t,.95)+f,1.,sc=s)
        camera((.9,-7.5+.5*t,z0-.5),(0,3+.8*t,z0+.8),40,t=t,fuoco=8+2*t,f=2.4); c=(0,1,z0)
    W.bolle(E,t); W.neve((CAM_()+np.array(c))/2 if 0 else c,T)
    for i in(0,1):
        if an[i] is not None: W.ANELLI[i].hide_render=False; cubi(W.ANELLI[i],*an[i])
    tempo(T); bpy.context.view_layer.update(); o={}
    for a,q in K.items():
        for b,p in q.items(): v=wcv(W.S_,W.CAM,Vector(p)); o[f'{a}.{b}']=[round(v.x*1080,1),round((1-v.y)*1920,1),round(v.z,2)]
    return o
def al(T):
    for q in J:
        if T<q['b'] or q is J[-1]: return q['n'],T-q['a'],q['b']-q['a']
if __name__=='__main__':
    modo=sys.argv[1]
    if modo=='prova':
        nomi=sys.argv[2].split(','); w=int(sys.argv[3]); out=sys.argv[4]; prepara(w,w*16//9,8,2)
        for q in J:
            for fr in(.12,.5,.88):
                if q["n"] in nomi and not os.path.exists(f"{out}/{q['n']}_{int(fr*100):02d}.png"): T=q['a']+fr*(q['b']-q['a']); scena(q['n'],T-q['a'],q['b']-q['a'],T); W.S_.render.filepath=f'{out}/{q["n"]}_{int(fr*100):02d}.png'; bpy.ops.render.render(write_still=True); print('FATTO',q['n'],fr,flush=True)
    else:
        import time; os.makedirs('fot',exist_ok=True); os.makedirs('pun',exist_ok=True); i,n=int(sys.argv[2]),int(sys.argv[3]); fili=int(sys.argv[4]); prepara(1080,1920,16,fili); solo=sys.argv[5].split(',') if len(sys.argv)>5 else None
        for k in range(i,NF,n):
            T=k/FPS; nm,t,d=al(T)
            if (solo and nm not in solo) or os.path.exists(f'fot/{k:04d}.png'): continue
            t0=time.time(); o=scena(nm,t,d,T); json.dump(o,open(f'pun/{k:04d}.json','w')); W.S_.render.filepath=f'/home/user/duello/fot/{k:04d}.png'; bpy.ops.render.render(write_still=True); print('FOT',k,nm,round(time.time()-t0,1),flush=True)
