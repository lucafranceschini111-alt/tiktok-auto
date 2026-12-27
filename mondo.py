import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,marini,felini; from marini import striscia,VELT,fermo_t; from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as wcv
FPS=30; J=json.load(open(QUI+'/tempi.json')); FINE=J[-1]['b']; NF=int(round(FINE*FPS))
U=lambda *a:(lambda v:v/np.linalg.norm(v))(np.array(a,float))
ls=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
MAT=[]
def nodo(T,t,**k):
    n=T.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def materiale(n,rug=.7,spec=.2,emis=0,nebbia=1.):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; L=T.links; b=T.nodes['Principled BSDF']; o=T.nodes['Material Output']; b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=spec; a=nodo(T,'ShaderNodeAttribute',attribute_name='col')
    if emis: L.new(a.outputs['Color'],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emis; b.inputs['Base Color'].default_value=(0,0,0,1)
    else: L.new(a.outputs['Color'],b.inputs['Base Color'])
    if not nebbia: return m
    cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.name='kneb'; e.inputs[1].default_value=-.03; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); em=nodo(T,'ShaderNodeEmission'); em.name='neb'; mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(em.outputs[0],mi.inputs[1]); L.new(b.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); m['f']=nebbia; MAT.append(m); return m
CFl=[len(f) for f in CF]; CFi=np.concatenate([np.array(f) for f in CF]); NL=len(CFi)
C8=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)]); F8=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
def rete(n,mat,nome,semplice=False):
    F=F8 if semplice else CF; nv=8 if semplice else 24; l0=[len(f) for f in F]; fi=np.concatenate([np.array(f) for f in F]); nl=len(fi)
    me=bpy.data.meshes.new(nome); me.vertices.add(n*nv); me.loops.add(n*nl); me.polygons.add(n*len(F)); me.loops.foreach_set('vertex_index',(fi[None]+np.arange(n)[:,None]*nv).ravel().astype(np.int32)); l=np.concatenate([[0],np.cumsum(l0)[:-1]]); me.polygons.foreach_set('loop_start',(l[None]+np.arange(n)[:,None]*nl).ravel().astype(np.int32)); me.update(calc_edges=False); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(mat); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); o['nv']=nv; return o
def colora(o,c): o.data.attributes['col'].data.foreach_set('color',np.repeat(np.c_[c,np.ones(len(c))].astype(np.float32),o['nv'],0).ravel())
def riempi(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def cubi(o,P,sc): sc=np.asarray(sc,np.float32).reshape(-1,1,1) if np.ndim(sc) else np.float32(sc); riempi(o,(np.asarray(P,np.float32)[:,None]+(C8 if o['nv']==8 else CV).astype(np.float32)[None]*sc))
from bestie import cono as cono_
class Bestia:
    def __init__(s,n,k):
        s.n=n
        s.D=marini.polare() if n=='orso' else marini.tricheco(); P,c=s.D.P,s.D.c
        s.c=c; s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.75 if n=='orso' else .48,spec=.15 if n=='orso' else .42),f'{n}{i}'); colora(o,c*(1 if i==0 else np.array([.72,.66,.62]))); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        o=s.o[k]; o.hide_render=False
        v,K=s.D.vertici(p,loc,yaw,sc,giro)
        riempi(o,v); return K
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra
 polo=(('#eaf4fb','#a9d6f0','#5aa6de','#2467b8'),'#bfe0f3',.014,('#fff0d4',3.5),('#cfe8ff',1.3),.62,('#e4eef6','#b4d2e8')),
 aurora=(('#2f7f8c','#1c4f7a','#152c5e','#0a1238'),'#1d4a72',.020,('#cfe4ff',2.5),('#5affc0',3.2),.95,('#c9dcf0','#7fa6cf')),
 spazio=(('#1b2350','#141a40','#0d1230','#080b20'),'#141a40',.0,('#fff4e0',4.6),('#7fa8ff',2.2),.55,('#e4eef6','#b4d2e8')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,ors,tri,NIN,MON,ACQ,GLO,STE,POLV,TERRA,ROC,BER,AUR,SEZ,FOC,BAN,CAMP_,BLO,BUC,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    ors=Bestia('orso',1); tri=Bestia('tric',1)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-40,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.55,spec=.35),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # lastre di ghiaccio che galleggiano
    P=[];C=[];D=[]; pr=np.random.default_rng(8); v=.09
    for i,(x,y,R_) in enumerate(((-3.0,2.0,.7),(-1.0,3.2,.9),(1.9,2.4,.75),(3.6,3.6,1.0),(.6,4.9,1.1),(-4.6,4.2,1.),(5.4,2.4,.8),(-6.4,2.8,.9),(7.4,3.8,1.),(-2.2,-2.0,.45),(2.6,-2.1,.5),(-8.0,4.4,1.),(8.6,2.6,.8),(-1.6,7.2,1.3),(4.2,7.6,1.4),(-6.2,7.8,1.4))):
        q=np.arange(-18,19); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); d=np.hypot(*G.T)*v; an_=np.arctan2(G[:,1],G[:,0]); m=d<R_*(1+.16*np.sin(an_*3+i)+.10*np.sin(an_*5+2*i)); G=G[m]
        for h in range(3): P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,np.full(len(G),(h-1.6)*v)]); C+=list(lin(['#4fa8c8','#9fd6ea','#eef6fb'][h])*pr.uniform(.90,1.06,len(G))[:,None]); D+=[v]*len(G)
    rec_['nin']=(np.array(P),np.array(D)); NIN=rete(len(P),materiale('lastre',rug=.35,spec=.5),'lastre',True); colora(NIN,np.clip(np.array(C),0,1))
    # iceberg: torri e tavole di ghiaccio azzurro
    P=[];C=[]; pr=np.random.default_rng(5); v=.24
    for i,(x,y,w_,h_) in enumerate(((-5.2,12.5,2.6,3.2),(4.6,14.5,3.4,4.6),(-11.5,17,3.8,5.2),(11.5,19,4.2,5.6),(.2,22,3.6,3.6),(-6.8,27,5.,7.2),(8.0,30,5.6,7.6),(-19,29,5.,6.),(21,31,5.6,7.),(-1.6,36,5.,5.4),(16.5,13,2.4,2.6),(-17.5,13,2.2,2.4))):
        n=int(w_/v); q=np.arange(-n,n+1); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); rr=np.hypot(G[:,0]*v/w_,G[:,1]*v/(w_*.8)); h=h_*np.clip(1.15-rr**2.2*1.1,0,1)*(.45+.95*rumore(G[:,0]*.16+i*3,G[:,1]*.16,i)); h=np.floor(h/v/2.)*2; k_=h>0; G,h=G[k_],h[k_]; H={tuple(a):b for a,b in zip(G,h)}
        for (a,b),t_ in zip(G,h):
            fo=int(min([H.get((a+1,b),0),H.get((a-1,b),0),H.get((a,b-1),0),H.get((a,b+1),0)]))
            for k in range(max(0,min(fo,int(t_)-1)),int(t_)): c=lin('#f4f9fd') if k>=t_-1 else lin('#6fb6dc')*(.80+.5*((k%5)/5))+lin('#bfe4f4')*.25; P.append((x+a*v,y+b*v,k*v)); C.append(c*pr.uniform(.90,1.05))
    BER=rete(len(P),materiale('iceberg',rug=.45,spec=.4),'iceberg',True); colora(BER,np.clip(np.array(C),0,1)); cubi(BER,np.array(P),v*1.03)
    # aurora: tre tende di luce verde e viola
    q=[]; 
    for i,(y0,z0,am,fa,al) in enumerate(((58,17,5.,0.,15),(70,27,7.,2.1,18),(82,38,6.,4.,17))):
        for a in range(-140,141):
            for b in range(al): q.append((a*.72,y0,z0,am,fa,b,al,i))
    rec_['aur']=np.array(q,float); AUR=rete(len(q),materiale('aurora',emis=1.0,nebbia=0),'aurora',True); AUR.visible_shadow=False
    # sezione del ghiaccio con la tana della foca
    v=.075; G=np.stack(np.meshgrid(np.arange(-62,63),np.arange(0,16),np.arange(-56,1),indexing='ij'),-1).reshape(-1,3); q=G*v; tana=((q[:,0]-.05)/.92)**2+((q[:,1])/.75)**2+((q[:,2]+1.42)/.46)**2<1; tana&=q[:,2]>-1.72; foro=(np.hypot(q[:,0]-.72,q[:,1])<.24)&(q[:,2]<-1.6); on=np.ones(len(G),bool)&~tana&~foro; dim=(125,16,57); m3=on.reshape(dim); vi=np.zeros(dim,bool); vi[:,0]=True; vi[:,:,-1]=True
    for ax,sh in((0,1),(0,-1),(1,1),(1,-1),(2,1),(2,-1)): vi|=~np.roll(m3,sh,ax)
    k_=(m3&vi).ravel(); G,q=G[k_],q[k_]; n1=rumore(q[:,0]*1.1+9,q[:,1]*2,q[:,2]*3.); z=q[:,2]+.10*np.sin(q[:,0]*1.7)*.5; c=np.where((z>-1.74)[:,None],lin('#dbe8f3')*(.74+.24*n1[:,None]),np.where((z>-2.35)[:,None],lin('#8fcbe6')*(.78+.40*n1[:,None]),lin('#1f6f9c')*(.75+.5*n1[:,None]))); st=np.modf(abs(z*2.6+.25*n1))[0]<.14; c[st&(z>-1.74)]*=.86; de=(((q[:,0]-.05)/1.02)**2+(q[:,1]/.85)**2+((q[:,2]+1.42)/.56)**2<1)&(q[:,1]>.04); c[de]=lin('#2f6f9f')*(.8+.4*n1[de][:,None]); SEZ=rete(len(G),materiale('sezione',rug=.6,spec=.3,nebbia=.5),'sezione',True); colora(SEZ,np.clip(c*pr.uniform(.95,1.04,len(G))[:,None],0,1)); cubi(SEZ,q-[0,0,v/2],v*1.02)
    P,C,te,V=marini.foca(); rec_['foc']=(P,te,V); FOC=rete(len(P),materiale('foca',rug=.45,spec=.4),'foca'); colora(FOC,C)
    # bordo del ghiaccio su cui si aggrappa il tricheco: x da 0 a 7, cima a z=.52
    v=.11; dim=(66,62,6); G=np.stack(np.meshgrid(np.arange(0,66),np.arange(-26,36),np.arange(-1,5),indexing='ij'),-1).reshape(-1,3); q=G*v; m=q[:,0]>.10*np.sin(q[:,1]*2.1)+.14*rumore(q[:,1]*2+5,q[:,2]*.6,3); m&=q[:,1]>-2.75+.2*np.sin(q[:,0]*1.4); m3=m.reshape(dim); k_=pelle(m3).ravel(); G,q=G[k_],q[k_]; c=np.where((G[:,2]>=4)[:,None],lin('#eef5fb'),lin('#74bfe0')*(.8+.09*G[:,2:3])); n1=rumore(q[:,0]*1.6,q[:,1]*1.6,4); BAN=rete(len(G),materiale('banco',rug=.45,spec=.4),'banco',True); colora(BAN,np.clip(c*(.86+.20*n1[:,None])*pr.uniform(.95,1.04,len(G))[:,None],0,1)); cubi(BAN,q+[0,0,.025],v*1.03)
    # campione di pelle: 4 cm di pelle sopra, grasso sotto, carne in fondo
    v=.026; G=np.stack(np.meshgrid(np.arange(-13,14),np.arange(-13,14),np.arange(-13,11),indexing='ij'),-1).reshape(-1,3); k_=(abs(G[:,0])==13)|(abs(G[:,1])==13)|(G[:,2]==10)|(G[:,2]==-13); G=G[k_]; n1=rumore(G[:,0]*.35+5,G[:,1]*.35+5,G[:,2]*.35+20); pl=G[:,2]>=6; gr=(G[:,2]<6)&(G[:,2]>=-11); c=np.where(pl[:,None],lin('#9a6148')*(.75+.5*n1[:,None]),np.where(gr[:,None],lin('#ffe2a0')*(.80+.28*n1[:,None]),lin('#b8484c')*(.8+.4*n1[:,None]))); c[pl&(G[:,2]==10)&(np.sin(G[:,0]*.9+3*n1)>.8)]*=.55; rec_['cam']=(G*v,c,pl,gr,v); CAMP_=rete(len(G),materiale('campione',rug=.45,spec=.35),'campione'); colora(CAMP_,np.clip(c,0,1))
    # blocco di ghiaccio da lanciare, che si rompe in pezzi
    v=.055; G=np.stack(np.meshgrid(*[np.arange(-5,6)]*3,indexing='ij'),-1).reshape(-1,3); q=np.max(abs(G)*[1,1,1.15],axis=1)+.9*rumore(G[:,0]*.5+3,G[:,1]*.5+3,G[:,2]*.5+3); k_=(q<5.55)&(np.max(abs(G),axis=1)>2); G=G[k_]; rec_['blo']=(G*v,v); BLO=rete(len(G),materiale('blocco',rug=.2,spec=.7),'blocco'); colora(BLO,np.clip(lin('#a9def2')*pr.uniform(.80,1.15,len(G))[:,None],0,1))
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>3.2+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#7fa9cc'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # fiume: griglia di cubi che ondeggiano
    G=np.stack(np.meshgrid(np.arange(-75,76),np.arange(-44,30),indexing='ij'),-1).reshape(-1,2); rec_['acq']=G; ACQ=rete(len(G),materiale('acqua',rug=.12,spec=.8),'acqua',True)
    # mappamondo
    TERRE=[[(-168,66),(-140,70),(-95,72),(-80,73),(-62,60),(-55,52),(-66,45),(-75,38),(-81,30),(-81,25),(-90,30),(-97,26),(-97,20),(-88,21),(-83,10),(-79,8),(-86,12),(-105,20),(-112,28),(-122,36),(-125,48),(-135,58),(-155,58)],[(-79,8),(-60,9),(-50,0),(-35,-7),(-40,-22),(-55,-35),(-66,-50),(-73,-52),(-72,-30),(-76,-14),(-81,-4)],[(-17,15),(-16,28),(-6,35),(10,37),(20,32),(33,31),(43,12),(51,11),(41,-3),(40,-16),(33,-27),(20,-35),(14,-22),(12,-6),(9,4),(-8,5)],[(-10,36),(-9,43),(-2,44),(-4,48),(5,53),(9,57),(5,60),(15,69),(30,71),(60,69),(100,77),(140,73),(178,68),(160,60),(140,55),(130,42),(120,38),(121,28),(108,20),(105,9),(99,8),(98,17),(89,22),(80,8),(72,20),(58,25),(45,13),(34,29),(36,36),(27,37),(22,37),(13,45),(17,40),(8,44),(0,38)],[(-52,60),(-44,60),(-20,70),(-20,82),(-60,82),(-68,76)],[(114,-22),(130,-12),(142,-11),(153,-27),(148,-38),(130,-32),(115,-34)]]
    def dentro(po,x,y):
        o=np.zeros(x.shape,bool); n=len(po)
        for i in range(n): (x1,y1),(x2,y2)=po[i],po[(i+1)%n]; m=((y1>y)!=(y2>y)); o^=m&(x<(x2-x1)*(y-y1)/((y2-y1) or 1e-9)+x1)
        return o
    N_=23; G=np.stack(np.meshgrid(*[np.arange(-N_-1,N_+2)]*3,indexing='ij'),-1).reshape(-1,3); q=np.linalg.norm(G,axis=1); lat=np.degrees(np.arcsin(np.clip(G[:,2]/np.maximum(q,1),-1,1))); lon=np.degrees(np.arctan2(G[:,1],G[:,0])); t=np.zeros(len(G),bool)
    for po in TERRE: t|=dentro(po,lon,lat)
    t|=lat<-72; m=(q>N_-2)&(q<=np.where(t,N_+.9,N_)); G,t,lat,lon,q=G[m],t[m],lat[m],lon[m],q[m]; c=np.tile(lin('#2f7fd0'),(len(G),1)); c[t]=lin('#5fa843'); de=t&(((lat>15)&(lat<31)&(lon>-17)&(lon<58))|((lat<-19)&(lat>-30)&(lon>115)&(lon<145))); c[de]=lin('#dcb865'); c[t&(abs(lat)<8)]=lin('#2f8a3c'); c[t&((lat>66)|(lat<-70))|(t&(lon>-60)&(lon<-18)&(lat>60))]=lin('#f4f9ff'); rec_['glo']=G*.05; GLO=rete(len(G),materiale('globo',rug=.6,spec=.2,nebbia=0),'globo'); colora(GLO,np.clip(c*r.uniform(.86,1.1,len(G))[:,None],0,1))
    q=r.normal(0,1,(420,3)); q[:,1]=abs(q[:,1])+.4; q/=np.linalg.norm(q,axis=1)[:,None]; STE=rete(420,materiale('stelle',emis=2.2,nebbia=0),'stelle',True); colora(STE,np.tile(lin('#fff3d0'),(420,1))*r.uniform(.3,1,420)[:,None]); cubi(STE,q*60,r.uniform(.10,.34,420))
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.45,spec=.4),'roccia'); colora(ROC,np.clip(lin('#a4cfe6')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#f4faff')*2.6,0,1)); cubi(ROC,G*v-[0,0,.09],v)
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n):
    global AMBO
    cielo,neb,k,sol,con,fc,terra=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*(.55+.45*b[:,None]); colora(TERRA,np.clip(c*1.0,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32))
    for o in(NIN,ACQ,SEZ,FOC,BAN,CAMP_,BLO,ROC): o.hide_render=True
    sp=n=='spazio'; GLO.hide_render=not sp; STE.hide_render=n=='polo'; AUR.hide_render=n!='aurora'; TERRA.hide_render=PIANO.hide_render=BER.hide_render=MON.hide_render=sp; TERRA.location=(0,0,0); PIANO.location=(0,0,0); BER.location=(0,0,0); AUR.rotation_euler=BER.rotation_euler=(0,0,0)
def aurora(T):
    q=rec_['aur']; x,y0,z0,am,fa,b,al,i=q.T; u=b/al; h=.55+.45*np.sin(x*.11+T*.55+fa)*np.sin(x*.043-T*.31+fa*2); y=y0+am*np.sin(x*.085+T*.35+fa)+2*np.sin(x*.21-T*.5); z=z0+2.6*np.sin(x*.06+T*.25+fa)+b*1.05*(.5+.7*h); f=np.clip(1-u,0,1)**1.3*np.clip(b/1.5+.35,0,1)*(.25+.9*h)*(.8+.2*np.sin(x*2.6+T*1.4)); c=lin('#3dffa8')*(1-u)[:,None]+lin('#a05cff')*u[:,None]; colora(AUR,np.clip(c*f[:,None]*1.15,0,1)); cubi(AUR,np.stack([x,y,z],1),np.where(f>.10,.74,0)*np.clip(f*2.2,.25,1))
def foca(p,t,su=0.,sc=1.,yaw=0.):
    P,te,V=rec_['foc']; FOC.hide_render=False; q=P.copy(); c=A(.22,0,.20); q[te]=(q[te]-c)@(rz(.35*math.sin(t*1.7))@ry(.10*math.sin(t*2.3)+su)).T+c; q[:,2]*=1+.025*math.sin(t*3.2); cubi(FOC,q@rz(yaw).T*sc+np.array(p,float),V*sc*1.05)
def campione(p,giro,sc=1.,parte=0,luce=0.):
    '''parte: 1 illumina la pelle, 2 il grasso ; si apre un poco'''
    P,c,pl,gr,v=rec_['cam']; CAMP_.hide_render=False; q=P.copy(); m=pl if parte==1 else gr if parte==2 else pl&False; c=c.copy(); c[m]=np.clip(c[m]*(1+.55*luce)+.10*luce,0,1); q[pl]+=A(0,0,.05*(parte>0)); colora(CAMP_,np.clip(c,0,1)); cubi(CAMP_,q@np.array(giro).T*sc+np.array(p,float),v*sc*1.04)
def blocco(p,giro,rotto=0.,sc=1.):
    P,v=rec_['blo']; BLO.hide_render=False; q=P@np.array(giro).T*sc; d=np.full(len(q),v*1.04*sc)
    if rotto>0: r=np.random.default_rng(4); vv=q*r.uniform(5,11,len(q))[:,None]+A(-.6,0,1.6)+r.normal(0,.35,q.shape); q=q+vv*rotto+A(0,0,-4.6)*rotto*rotto; d=d*np.clip(1.25-rotto*.9,0,1)
    cubi(BLO,q+np.array(p,float),d)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def fiume(T,x0=0.,y0=0.,z0=0.,tinta='#1f7fb0',schiuma='#eafaff',onde=1.,urti=(),nin=True,ndx=0.,da=-99.):
    """acqua: superficie a z0+.17 ; urti = [(x,y,istante,forza)] cerchi che si allargano ; x0 = centro in multipli di cubo"""
    G=rec_['acq']; v=.17; x0=round(x0/v)*v; x=G[:,0]*v+x0; y=G[:,1]*v+y0; ACQ.hide_render=False; h=onde*(.030*np.sin(x*2.3+T*3.4+y*1.1)+.024*np.sin(y*3.1-T*2.6+x*.7)+.016*np.sin(x*5.1+T*5.)); an=0*h
    for (a,b,t0,f) in urti:
        e=T-t0
        if 0<e<2.2: d=np.hypot(x-a,y-b); w=np.exp(-((d-.25-e*1.9)/.20)**2)*np.exp(-e*1.7)*f; h=h+.13*w; an=np.maximum(an,w)
    s=np.clip(np.clip((h+.0)/.085,0,1)**3*.8+an*.9,0,1)[:,None]; sch=np.modf(abs(np.sin((np.round(x/v))*12.9898+np.round(y/v)*78.233)*43758.5))[0]; c=lin(tinta)*(.78+.34*sch[:,None])*(1-s*.75)+lin(schiuma)*s*.75; colora(ACQ,np.clip(c,0,1)); cubi(ACQ,np.c_[x,y,np.round(h/.02)*.02+.17-v/2+z0],np.where(y<da+.25*np.sin(x*.9),0,v*1.03))
    if nin: P,D=rec_['nin']; NIN.hide_render=False; X=(P[:,0]-ndx+9)%18-9+ndx; cubi(NIN,np.c_[X,P[:,1]+y0,P[:,2]+z0+.20+.018*np.sin(T*2.2+np.round(P[:,1])*1.3)],D*1.04)
def globo(a,c=(0,0,0),incl=0.):
    """gira il mondo: a = longitudine rivolta a chi guarda (-y)"""
    R=ry(incl)@rz(math.radians(-90-a)); cubi(GLO,rec_['glo']@R.T+np.array(c,float),.0525); return R
def sul_globo(R,lat,lon,c,az=0.):
    la,lo=math.radians(lat),math.radians(lon); up=R@np.array([math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)]); vi=np.array([0,-1.,0]); fx=np.cross(vi,up); fx/=np.linalg.norm(fx); fy=np.cross(up,fx); M=np.stack([fx,fy,up],1); return np.array(c,float)+up*1.15,M@rz(az)
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.35*T,.05*T,-.55*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.010,.030,110)); C[:110]=lin('#ffffff'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
