import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,felini,dino; from dino import *; from mathutils import Vector,Matrix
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
        s.n=n; s.D=dino.rex() if n=='rex' else dino.tricera(); P,c=s.D.P,s.D.c; s.c=c; s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.50,spec=.38),f'{n}{i}'); colora(o,c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        o=s.o[k]; o.hide_render=False; v,K=s.D.vertici(p,loc,yaw,sc,giro); riempi(o,v); return K
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra
 giorno=(('#ffeccb','#c4e6ea','#74bfe0','#3b86c4'),'#dbe8cf',.0095,('#ffe9c4',3.9),('#dcecff',1.5),.62,('#7f9a45','#8a7440')),
 lava=(('#ffa258','#c2508a','#4a3190','#12143e'),'#5b3a78',.0085,('#fff1de',4.3),('#ff9c5a',4.2),.62,('#6a7a62','#565064')),
 museo=(('#232838','#181c2a','#0f121c','#090b12'),'#141a40',.0,('#fff0d8',4.4),('#7fb0ff',2.8),.50,('#33384a','#262a38')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,rex_,tri,MON,VUL,LAV,FUM,ALB,FEL,PTE,OSS,DEN,FOS,ROC,BRA,POLV,TERRA,ANELLI,RAMPA,BG,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    rex_=Bestia('rex',1); tri=Bestia('tric',1)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-40,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.08),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # conifere a piani e cicadi
    P=[];C=[]; pr=np.random.default_rng(5); v=.17
    for i,(x,y,h_,ti) in enumerate(((-5.4,8.5,5.4,0),(4.9,9.5,6.4,0),(-9.0,11,7.0,0),(8.8,12.5,7.4,0),(-2.6,14.5,6.6,0),(2.3,17,7.4,0),(-13,15,8.,0),(13.5,17,8.4,0),(-6.4,18.5,8.4,0),(6.4,20,8.8,0),(-17.5,20,9.,0),(18.5,22,9.,0),(-3.4,6.4,1.9,1),(3.2,6.8,2.2,1),(7.2,7.2,2.6,1),(-7.6,6.6,2.4,1),(.4,9.2,2.6,1),(-11.6,8.0,2.8,1),(11.6,8.6,2.8,1),(-15.5,10,2.8,1),(15.8,11,3.,1))):
        if ti==0:
            for k in range(int(h_*.95/v)): P+=[(x+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#5e4028')*pr.uniform(.7,1.1) for _ in range(4)]
            n=7
            for j in range(n):
                z0=h_*(.24+.74*j/n); R_=h_*.235*(1-j/(n+.6))
                for l in range(3):
                    r_=R_*(1-l*.30); q=np.arange(-int(r_/v)-1,int(r_/v)+2); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); d=np.hypot(*G.T)*v; an_=np.arctan2(G[:,1],G[:,0]); m_=(d<r_*(1+.22*np.sin(an_*5+i+j)))&(d>r_-v*(2.6 if l else 9)); G=G[m_]; d=d[m_]
                    P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,z0+l*v-np.round(d*.42/v)*v]); C+=list(lin('#2c6238' if (i+j)%2 else '#387542')*(pr.uniform(.62,1.15,len(G))*(.72+.18*l))[:,None])
        else:
            for k in range(int(h_*.62/v)): P+=[(x+a*v+.06*math.sin(k),y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#7a5a38')*(.8 if k%2 else 1.1)*pr.uniform(.85,1.1) for _ in range(4)]
            for j in range(13):
                a_=j*2*math.pi/13+i; L_=h_*pr.uniform(.40,.52)
                for u in np.arange(0,1,.055):
                    for w_ in((-1,0,1) if .12<u<.8 else (0,)): P.append((x+math.cos(a_)*L_*u-math.sin(a_)*w_*v*.9,y+math.sin(a_)*L_*u+math.cos(a_)*w_*v*.9,h_*.62+L_*(.95*u-1.35*u*u)-abs(w_)*.05)); C.append(lin('#5fa03c')*pr.uniform(.7,1.15)*(1 if w_==0 else .82))
    ALB=rete(len(P),materiale('alberi',rug=.9,spec=.08),'alberi',True); colora(ALB,np.clip(np.array(C),0,1)); cubi(ALB,np.array(P)+[0,0,.05],v*1.05)
    # felci a terra, dietro e un po' davanti
    P=[];C=[];D=[]; pr=np.random.default_rng(12); v=.05
    Q=[(pr.uniform(-15,15),pr.uniform(1.7,7.5),pr.uniform(.34,.72)) for _ in range(90)]+[(pr.uniform(-12,12),pr.uniform(-3.0,-1.75),pr.uniform(.16,.30)) for _ in range(34)]
    for i,(x,y,L_) in enumerate(Q):
        for j in range(8):
            a_=j*math.pi/4+i
            for u in np.arange(0,1.01,v/L_*.9): 
                for w_ in((-1,0,1) if u<.75 else (0,)): P.append((x+math.cos(a_)*L_*u-math.sin(a_)*w_*v,y+math.sin(a_)*L_*u+math.cos(a_)*w_*v,L_*(1.5*u-1.35*u*u)+.02)); C.append(lin(('#6fae3e','#4f8f36','#8fbf4a')[i%3])*pr.uniform(.72,1.1)*(1 if w_==0 else .85)); D.append(v)
    FEL=rete(len(P),materiale('felci',rug=.9,spec=.08),'felci',True); colora(FEL,np.clip(np.array(C),0,1)); cubi(FEL,np.array(P),np.array(D)*1.05)
    # vulcano lontano con colate; la lava che sale e il fumo sono animati
    v=.62; q=np.arange(-26,27); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); rr=np.hypot(*G.T); n1=rumore(G[:,0]*.22+3,G[:,1]*.22+3,1); h=26*np.clip(1-rr/25,0,1)**1.35*(.86+.3*n1); h=np.where(rr<4.2,np.minimum(h,17.5),h); h=np.floor(h); an_=np.arctan2(G[:,1],G[:,0]); P=[];C=[];LP=[]; H={tuple(a):b for a,b in zip(G,h)}
    for (a,b),t_,rr_,an in zip(G,h,rr,an_):
        if t_<1: continue
        fo=int(min([H.get((a+1,b),0),H.get((a-1,b),0),H.get((a,b-1),0),H.get((a,b+1),0)])); co=b<1 and rr_>3 and min(abs(an-w0-.16*math.sin(rr_*.55+w0*4)) for w0 in(-1.05,-1.72,-2.35))<.62/max(rr_,3)**.72*1.5/1.6
        for k in range(max(0,min(fo,int(t_)-1)),int(t_)): 
            if co and k>=t_-2: LP.append((a*v,b*v,k*v,rr_))
            P.append((a*v,b*v,k*v)); C.append((lin('#6b5a58') if k>10 else lin('#6a7350') if k<4 else lin('#7a6a58'))*pr.uniform(.75,1.05))
    VX=A(4.2,47,-.3); rec_['VX']=VX; VUL=rete(len(P),materiale('vulcano',rug=.95,spec=.05,nebbia=.62),'vulcano',True); colora(VUL,np.clip(np.array(C),0,1)); cubi(VUL,np.array(P)+VX,v*1.03)
    rec_['lav']=np.array(LP); LAV=rete(len(LP)+260,materiale('lava',emis=2.6,nebbia=0),'lava',True); LAV.visible_shadow=False; FUM=rete(420,materiale('fumo',rug=1,spec=0,nebbia=.55),'fumo',True); BRA=rete(170,materiale('braci',emis=3.0,nebbia=0),'braci',True); BRA.visible_shadow=False
    # pterosauri lontani
    q=[(x*.5,0,0,0) for x in range(-2,4)]+[(3.5*.5+x*.4,0,.12,0) for x in range(3)]
    for sg in(1,-1): q+=[(.5-abs(y_)*.07+b*.45,sg*y_*.45,0,1) for y_ in range(1,9) for b in range(max(1,3-y_//3))]
    rec_['pte']=np.array(q,float); PTE=rete(len(q)*5,materiale('pterosauri',rug=.8,spec=.1,nebbia=.5),'pterosauri',True); colora(PTE,np.tile(lin('#5a3a30'),(len(q)*5,1)))
    # osso da stritolare
    v=.030; G=np.stack(np.meshgrid(np.arange(-17,18),np.arange(-7,8),np.arange(-7,8),indexing='ij'),-1).reshape(-1,3); q=G*v; R=np.minimum(np.hypot(q[:,1],q[:,2])/(.062+.05*np.clip((abs(q[:,0])-.27)/.16,0,1)),np.minimum.reduce([np.sqrt(((abs(q[:,0])-.43)/.085)**2+((abs(q[:,1])-.055)/.080)**2+(q[:,2]/.080)**2)])); R[abs(q[:,0])>.44]=np.sqrt(((abs(q[:,0])-.43)/.085)**2+((abs(q[:,1])-.055)/.080)**2+(q[:,2]/.080)**2)[abs(q[:,0])>.44]; G=G[R<1]; rec_['oss']=(G*v,v); OSS=rete(len(G),materiale('osso',rug=.55,spec=.3),'osso'); colora(OSS,np.clip(lin('#f3e6c4')*pr.uniform(.80,1.04,len(G))[:,None],0,1))
    # un dente intero: corona fuori, radice dentro la gengiva
    v=.020; P=[];C=[]
    for h_ in range(64):
        u=h_/63; r_=(.118*min(1,u*3.4+.18) if u<.52 else .118*(1-(u-.52)/.48)**.62)+.006; cx=.20*(u-.35)**2; k=int(r_/v+1)
        for a in range(-k,k+1):
            for b in range(-k,k+1):
                e=math.hypot(a,b*1.22)*v
                if e<=r_ and(e>r_-v*1.5 or h_<2 or h_>60): co=u>.50; P.append((cx+a*v,b*v,(.5-u)*63*v)); C.append((lin('#fff6da')*(.96-.10*((h_//4)%2)) if co else lin('#b98a56')*(.82+.25*((h_//3+a)%2)))*pr.uniform(.93,1.03))
    rec_['den']=(np.array(P),v,np.array(C)); DEN=rete(len(P),materiale('dente',rug=.30,spec=.5),'dente')
    # cranio fossile: la testa del triceratopo color osso, orbite vuote, morsi sul corno vicino
    D_=tri.D; m_=(D_.parte==30)|(D_.parte==31); P=D_.P[m_]; lu=D_.c[m_]@np.array([.3,.5,.2]); c=(lin('#cdb083')*(.62+.75*rumore(P[:,0]*30,P[:,1]*30,P[:,2]*30)[:,None]))*np.clip(.82+.5*(lu[:,None]-.15),.68,1.15); ay=abs(P[:,1]); orb=(np.hypot(P[:,0]-1.125,(P[:,2]-.846))<.058)&(ay>.10)&(ay<.23); c[orb]=lin('#171009'); na=(np.hypot((P[:,0]-1.345)/1.5,P[:,2]-.72)<.036)&(ay>.03)&(ay<.13); c[na]=lin('#171009'); gua=(((P[:,0]-1.24)/.075)**2+((P[:,2]-.73)/.026)**2<1)&(ay>.04)&(ay<.17); c[gua]*=.35
    co=(P[:,1]<-.06)&(P[:,0]>1.13)&(P[:,2]>.965)&(P[:,2]>.965); so=(P[:,0]*.80+P[:,2]*.45); mo=np.zeros(len(P),bool)
    for s0 in(1.545,1.605,1.665): mo|=co&(abs(so-s0)<.0145)
    rec_['fos']=(P-A(1.05,0,.90),D_.sz[m_],c,mo,co); FOS=rete(len(P),materiale('fossile',rug=.65,spec=.25,nebbia=0),'fossile'); colora(FOS,np.clip(c,0,1))
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>9+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#7d8f78'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.9,spec=.1),'roccia'); colora(ROC,np.clip(lin('#8d7a66')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#8fae4e')*2.6,0,1)); cubi(ROC,G*v-[0,0,.09],v)
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; CAM.location=(0,-7,1.2); s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n):
    global AMBO
    cielo,neb,k,sol,con,fc,terra=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*(.55+.45*b[:,None]); colora(TERRA,np.clip(c*1.0,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32))
    for o in(OSS,DEN,FOS,ROC,LAV,FUM,BRA,PTE): o.hide_render=True
    mu=n=='museo'; TERRA.hide_render=False; PIANO.hide_render=ALB.hide_render=FEL.hide_render=MON.hide_render=VUL.hide_render=mu; BRA.hide_render=LAV.hide_render=n!='lava'; FUM.hide_render=mu; PTE.hide_render=n!='giorno'
    for o in(TERRA,PIANO,ALB,FEL,VUL,MON,LAV,FUM,PTE): o.location=(0,0,0); o.rotation_euler=(0,0,0)
def gira(a):
    """gira tutto lo sfondo attorno al centro"""
    for o in(ALB,VUL,MON,LAV,FUM,PTE): o.rotation_euler=(0,0,a)
def natura(T,forte=1.):
    """vulcano, fumo, braci, pterosauri"""
    VX=rec_['VX']; top=VX+A(0,0,17.0*.62); r=np.random.default_rng(7)
    if not LAV.hide_render:
        q=rec_['lav']; w=.5+.5*np.sin(q[:,3]*1.1-T*3.2+q[:,0]); c=lin('#ff3a0a')*(1-w)[:,None]+lin('#ffc23a')*w[:,None]; n=260; e=((T*.42*forte+r.uniform(0,1,n))%1)*2.4; a=r.uniform(0,2*np.pi,n); s_=r.uniform(.4,3.6,n); vz=r.uniform(6,13.5,n); P=top+np.c_[np.cos(a)*s_*e,np.sin(a)*s_*e*.5,vz*e-5.6*e*e]; D=np.clip(1.15-e*.42,0,1)*r.uniform(.30,.66,n); D=np.where(P[:,2]<top[2]-6,0,D); u=np.clip(e/2.2,0,1); c2=lin('#ffd860')*(1-u)[:,None]+lin('#ff3208')*u[:,None]; colora(LAV,np.clip(np.r_[c,c2],0,1)); cubi(LAV,np.r_[q[:,:3]+VX+A(0,-.12,.10),P],np.r_[np.full(len(q),.66),D])
        n=170; r=np.random.default_rng(3); D_=np.array([7.,7,4.6]); c0=np.array(CAM.location)*[.45,.45,0]+A(0,0,1.7); p=r.uniform(0,1,(n,3))*D_+np.array([.55*T,.1*T,.75*T])*r.uniform(.6,1.5,(n,1))+.18*np.sin(T*1.7+r.uniform(0,6,(n,3))); p=(p-c0+D_/2)%D_-D_/2+c0; d=np.linalg.norm(p-np.array(CAM.location),axis=1); w=.5+.5*np.sin(T*7+r.uniform(0,6,n)); colora(BRA,lin('#ff7a1e')*(.45+.75*w)[:,None]); cubi(BRA,p,np.where((d<1.6)|(p[:,2]<.05),0,r.uniform(.010,.030,n)))
    if not FUM.hide_render:
        n=420; r=np.random.default_rng(9); e=(T*.030+r.uniform(0,1,n))%1; a=r.uniform(0,2*np.pi,n); R_=(1.4+8.5*e**.8)*np.sqrt(r.uniform(0,1,n)); P=top+np.c_[np.cos(a)*R_-13*e**1.4,np.sin(a)*R_*.6,24*e**.75+r.uniform(-.7,.7,n)]; L_=not LAV.hide_render; k=np.clip(e*2.2,0,1)[:,None]; c=(lin('#ff8a3a')*(1-k)+lin('#54303c')*k) if L_ else (lin('#8a8078')*(1-k)+lin('#d6d2c8')*k); colora(FUM,np.clip(c*r.uniform(.72,1.12,n)[:,None],0,1)); cubi(FUM,P,(1.0+1.9*e)*np.clip((1-e)*5,0,1)*r.uniform(.7,1.2,n))
    if not PTE.hide_render:
        q=rec_['pte']; O=[]
        for i in range(5): p=q[:,:3].copy(); p[:,2]+=abs(p[:,1])*.62*math.sin(T*4.2+i*1.3)*q[:,3]; O.append(p*.62@rz(.12*math.sin(T*.4+i)+math.pi).T+A(9-((T*1.35+i*2.1+ (i%2)*1.1)%26),24+i*2.2,9.0+i*1.15+.4*math.sin(T+i)))
        cubi(PTE,np.concatenate(O),.27)
def osso(p,giro,rotto=0.,sc=1.):
    P,v=rec_['oss']; OSS.hide_render=False; q=P*sc; d=np.full(len(q),v*1.05*sc)
    if rotto>0:
        r=np.random.default_rng(4); m=abs(P[:,0])<.085; vv=r.normal(0,1,q.shape)*A(1.6,1.3,1.1)+A(0,0,.9); q=q.copy(); q[m]+=vv[m]*rotto+A(0,0,0); d[m]*=np.clip(1.1-rotto*.8,0,1); G=np.array(giro)
        for sg in(1,-1): k=~m&(P[:,0]*sg>0); c=A(.30*sg,0,0)*sc; q[k]=(q[k]-c)@rz(sg*rotto*3.1).T@ry(sg*rotto*4.6).T+c+A(sg*.95*rotto,0,0)
        q=q@G.T; q[:,2]+=.7*rotto-4.2*rotto*rotto
        w=q+np.array(p,float); w[:,2]=np.maximum(w[:,2],.03); cubi(OSS,w,d); return
    cubi(OSS,q@np.array(giro).T+np.array(p,float),d)
def dente_(p,giro,sc=1.,luce=0.):
    P,v,c=rec_['den']; DEN.hide_render=False; colora(DEN,np.clip(c*(1+.12*luce),0,1)); cubi(DEN,P@np.array(giro).T*sc+np.array(p,float),v*1.05*sc)
def fossile(p,giro,sc=1.,morsi=0.,guarito=0.,T=0.):
    P,D,c,mo,co=rec_['fos']; FOS.hide_render=False; c=c.copy(); w=.5+.5*math.sin(T*8)
    c[mo]=c[mo]*(1-morsi)+(lin('#ff2a14')*(.8+.5*w)*(1-guarito)+lin('#4dffa0')*(.75+.25*w)*guarito)*morsi; colora(FOS,np.clip(c,0,1)); q=P.copy(); cubi(FOS,q@np.array(giro).T*sc+np.array(p,float),D*sc)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.35*T,.05*T,-.55*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.006,.018,110)); C[:110]=lin('#fff2c8'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
