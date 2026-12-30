import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,rettili,felini,fiumi,corpi; from fiumi import *; from corpi import *; from mathutils import Vector,Matrix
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
NCU=5; NCK=4
class Bestia:
    def __init__(s,n,k,D,rug=.45,spec=.4):
        s.n=n; s.D=D; P,c=D.P,D.c; s.c=c; s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=rug,spec=spec),f'{n}{i}'); colora(o,c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None): o=s.o[k]; o.hide_render=False; v,K=s.D.vertici(p,loc,yaw,sc,giro); riempi(o,v); return K
def cetaceo(q):
    """balena (megattera) e delfino a cubetti, muso verso +x, lunghi 2 (poi si scala)"""
    V=.030 if q=='bal' else .034; P=griglia((-1.2,-.75,-.40),(1.1,.75,.46),V); x,y,z=P[...,0],P[...,1],P[...,2]; ay=abs(y); nf=n_(P,26); ng=n_(P,6,3); u=np.clip((x+1.)/2.,0,1)
    if q=='bal':
        r=.27*np.clip(np.sin(np.pi*u**.72),0,1)**.62+.018; ce=-.03+.05*(1-u); cor=np.hypot(y/(r*.92+1e-6),(z-ce)/(r+1e-6)); on=(cor<1)&(abs(x)<1.0); pt=(x-.36)-(ay-.20)*-.75; pin=(ay>.18)&(ay<.72)&(abs(x-.36+(ay-.2)*.72)<.105-.10*(ay-.2))&(abs(z+.12+(ay-.2)*.18)<V*.8); co=(x<-.90)&(x>-1.18)&(ay<.42)&(abs(z-.02)<V*.8)&(abs(x+1.0+ay*.32)<.105-.12*ay)&~((ay<.03)&(x<-1.05)); do=(ay<V)&(x>-.42)&(x<-.20)&(z>.12)&(z<.36-.45*(-.20-x))
        col=lin('#24425e')*(.75+.5*nf[...,None])*(.9+.3*ng[...,None]); pa=(z<ce-.30*r-.05)&(x>-.25); col[pa]=(lin('#d5e3e8')*(.85+.2*nf[...,None]))[pa]; col[pa&(np.sin(y*95)>.55)]*=.55; col[pin&(z<9)]=(lin('#c4d6de')*(.8+.3*nf[...,None]))[pin]; b=(abs(z-ce+.02+.14*np.clip(x-.45,0,1))<.013)&(x>.42)&(ay>.3*r); col[b]=lin('#0e1c2a'); e=np.hypot(x-.50,z-ce+.055); la=ay>.6*r; col[la&(e<.036)]=lin('#0b1016'); col[la&(np.hypot(x-.508,z-ce+.045)<.014)]=lin('#ffffff'); on=on|pin|co|do
        tb=(cor<1.12)&(cor>=1)&(x>.62)&(z>ce+.04)&(n_(P,23,9)>.66); on|=tb; col[tb]=lin('#5f7f98')
    else:
        r=.225*np.clip(np.sin(np.pi*np.clip((x+1.)/1.72,0,1)**.80),0,1)**.62+.014; ce=.01; cor=np.hypot(y/(r*.86+1e-6),(z-ce)/(r+1e-6)); on=(cor<1)&(x>-1)&(x<.72); be=cono(P,A(.62,0,-.055),A(.93,0,-.075),.082,.050)<1; pin=(ay>.10)&(ay<.44)&(abs(x-.24+(ay-.1)*.85)<.105-.18*(ay-.1))&(abs(z+.12+(ay-.1)*.35)<V*.8); co=(x<-.88)&(ay<.34)&(abs(z)<V*.8)&(abs(x+1.0+ay*.36)<.10-.16*ay)&~((ay<.03)&(x<-1.05)); do=(ay<V)&(x>-.30)&(x<.06)&(z>.15)&(z<.44-.0*(x))&(z<.16+(.10-x)*1.25)&(z>.18+(-.13-x)*2.2)
        h=np.clip((z+.09)/.10,0,1)[...,None]; col=lin('#eef4f6')*(1-h)+lin('#5d87a6')*h; dor=z>.10; col[dor]=lin('#3b6382'); col[pin|co|do]=lin('#3b6382'); col=col*(.82+.34*nf[...,None]); b=(abs(z+.066)<.012)&(x>.56); col[b]=lin('#22384a'); e=np.hypot(x-.52,z-.015); la=ay>.55*r; col[la&(e<.045)]=lin('#0b1016'); col[la&(np.hypot(x-.532,z-.03)<.018)]=lin('#ffffff'); on=on|be|pin|co|do
    k=pelle(on); return P[k],np.clip(col[k],0,1),V
def nuotatore(i,t,p,yaw=0.,sc=1.,amp=.10,vel=2.6,giro=None):
    P,c,V=rec_['cet'][i]; o=CET[i]; o.hide_render=False; q=P.copy(); k=np.clip((.45-q[:,0])/1.5,0,1); q[:,2]+=amp*k**1.6*np.sin(vel*t+q[:,0]*2.0)-.12*amp*np.sin(vel*t+1.); q=q@((rz(yaw)@(giro if giro is not None else np.eye(3)))).T*sc+np.array(p,float); cubi(o,q,V*sc*1.05)
def bolle(E,t):
    """E: (istante, punto, quante, larghezza) bollicine che salgono"""
    P=np.zeros((160,3)); D=np.zeros(160); k=0
    for j,(t0,p,n,la) in enumerate(E):
        n=min(n,160-k); r=np.random.default_rng(90+j); e=t-t0-r.uniform(0,.35,n); ok=(e>0)&(e<2.6); e=np.clip(e,0,2.6); g=r.uniform(.6,1.2,n); P[k:k+n]=np.array(p)+r.normal(0,1,(n,3))*la*[1,1,.5]+np.stack([.05*np.sin(e*7+r.uniform(0,6,n)),.03*np.sin(e*5),g*e],1); D[k:k+n]=np.where(ok,r.uniform(.022,.060,n),0); k+=n
    BOL.hide_render=not E; cubi(BOL,P,D)
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra | erba
 savana=(('#ffe9b8','#ffcf87','#8fcbe0','#3f8fca'),'#f6d49a',.022,('#fff0cc',4.3),('#ffd9a0',1.6),.62,('#c99a4e','#946631'),('#dcae45','#c4902f','#f0cf72')),
 sera=(('#ffb35c','#ff7a48','#b2456f','#33285f'),'#f08a58',.026,('#ffd0a0',3.7),('#ff8a50',3.2),.60,('#b0713f','#7d4a29'),('#d9913a','#b9692a','#f0b659')),
 giungla=(('#dff5c4','#a9dd9a','#5fb58a','#2c7f74'),'#a9d8a6',.017,('#fff7d0',4.0),('#d8ffb0',1.8),.60,('#5f7a35','#4b4426'),('#4fa03a','#3a8030','#83c850')),
 bosco=(('#eaf5f2','#bfe2ee','#79b7e0','#3a7fc4'),'#cfe4ea',.020,('#fff0cf',4.4),('#dff0ff',1.4),.66,('#7f8f4a','#5d5a35'),('#8fae3e','#6f9434','#d9b548')),
 arena=(('#ffc06a','#ff7f52','#a8457a','#2c2a66'),'#ec8f66',.022,('#ffd2a4',4.0),('#ff9a62',3.4),.66,('#9a7a4a','#6d5230'),('#c79a3e','#a37a30','#e6c25e')),
 sotto=(('#7fe0dc','#3fb3bd','#1f7f97','#0f4f6c'),'#2f93a3',.060,('#e8fff0',3.6),('#8ff0e6',1.6),.62,('#c2b07a','#8f8a5c'),('#3f9a6a','#2f7f5a','#7fc08a')),
 mare=(('#8fdcf2','#3a9fd4','#1a62a8','#0c2f66'),'#2a7fbc',.034,('#e8fbff',3.8),('#8fd8ff',2.0),.66,('#cdbf92','#8f9a86'),('#3f9a6a','#2f7f5a','#7fc08a')),
 spazio=(('#1b2350','#141a40','#0d1230','#080b20'),'#141a40',.0,('#fff4e0',4.6),('#7fa8ff',2.2),.55,('#7f8f4a','#5d5a35'),('#8fae3e','#6f9434','#d9b548')),
 riva=(('#fff3cf','#d5eee0','#7cc6d8','#3a8fc6'),'#cfe8dc',.011,('#fff0cc',4.4),('#e8ffd8',1.5),.64,('#b39a62','#7c6a40'),('#6fae3e','#4f8f34','#b9c850')),
 tramonto=(('#ffcf6a','#ff8a4c','#b8456e','#33265f'),'#f0935e',.021,('#ffd2a0',4.1),('#ff9a5a',3.3),.66,('#a8824a','#6d5030'),('#a9a03c','#7f8a34','#e2c25a')),
 zoo=(('#e8f4fa','#bfe0f0','#7fbfe4','#3f8fd0'),'#d3e8f2',.018,('#fff6e4',4.0),('#ffffff',1.0),.70,('#b9a37e','#a6906c'),('#8fae52','#7a9a44','#a9c468')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,ana,kom,cai,anb,kob,VEL_,UOV,CET,BOL,PAL,NIN,BAN,UOM,MAN,RAM,TRO,PIN,MON,ACQ,PES,GLO,STE,POLV,ERBA,TERRA,ALB,GIU,ROC,REC,SOLE,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    ana=Bestia('ana',1,Boa(),.32,.55); kom=Bestia('kom',1,komodo(),.62,.3); cai=Bestia('cai',1,fiumi.coccodrillo()); anb=Bestia('anb',NCU,Boa(2.2,True)); kob=Bestia('kob',NCK,komodo(1.8,True)); CET=[]; rec_=dict(cet=[cetaceo(q) for q in('bal','del')])
    for i,(P,c,V) in enumerate(rec_['cet']): o=rete(len(P),materiale(f'cet{i}',rug=.35,spec=.5),f'cet{i}'); colora(o,c); CET.append(o)
    BOL=rete(160,materiale('bolle',emis=.9,nebbia=.4),'bolle'); colora(BOL,np.tile(lin('#d8fbff'),(160,1)))
    VEL_=rete(40,materiale('veleno',rug=.2,spec=.5,nebbia=0,emis=1.35),'veleno'); colora(VEL_,np.tile(lin('#a6f52e'),(40,1)))
    G=griglia((-.13,-.13,-.17),(.13,.13,.17),.022).reshape(-1,3); q=ell(G,(0,0,0),(.10,.10,.135)); G=G[(q<=1)&(q>.62)]; rec_['uov']=G; UOV=[rete(len(G),materiale(f'uovo{i}',rug=.5,spec=.3),f'uovo{i}') for i in range(NCK)]; [colora(o,np.clip(lin('#f4ead2')*np.random.default_rng(i).uniform(.82,1.05,len(G))[:,None],0,1)) for i,o in enumerate(UOV)]
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-40,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.05),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_['xy']=(P[:,0].copy(),P[:,1].copy()); rec_.update(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # erba: ciuffi di fili fatti di cubetti
    nt=3300; bx=r.uniform(-20,20,nt); by=np.where(r.random(nt)<.45,r.uniform(-4.6,3.5,nt),r.uniform(.9,16,nt)); v=[]
    for i in range(nt):
        for f in range(4 if by[i]<4 else 2):
            a,b=r.normal(0,.075,2); h=int(r.integers(3,9)); lx,ly=r.normal(0,.10,2)
            for k in range(h): v.append((bx[i]+a,by[i]+b,k,h,lx,ly,r.integers(0,3),r.uniform(.8,1.15)))
    v=np.array(v); Eb=v; ERBA=rete(len(v),materiale('erba',rug=.8,spec=.1),'erba',True)
    # acacie
    P=[];C=[];D=[]
    for i,(x,y,g) in enumerate(((-7.5,13,1.),(6.8,17,1.25),(-15,24,1.5),(1.2,30,1.4),(15,26,1.3),(-3.5,40,1.6),(24,36,1.5),(-26,34,1.4))):
        v=.17*g; alt=int(13+i%3*2)
        for k in range(alt): P+= [(x+math.sin(k*.35+i)*.18*g+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#5b3b25')*r.uniform(.8,1.2) for _ in range(4)]
        G=np.stack(np.meshgrid(np.arange(-14,15),np.arange(-14,15),np.arange(-3,4),indexing='ij'),-1).reshape(-1,3); n_=rumore(G[:,0]*.3+i,G[:,1]*.3,G[:,2]*.4); m=((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)<.35+1.0*n_*1.1; G=G[m]; G=G[(((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)>.25)|(abs(G[:,2])>0)]; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,(alt+1+G[:,2])*v]); C+=list(lin('#6f8a34')*r.uniform(.7,1.2,len(G))[:,None]+np.clip(G[:,2:3],0,3)*.02); D+=[v]*(alt*4+len(G))
    ALB=rete(len(P),materiale('alberi',rug=.9,spec=.05),'alberi',True); colora(ALB,np.clip(np.array(C),0,1)); cubi(ALB,np.array(P),np.array(D))
    # giungla: tronchi, chiome, felci, bambù
    P=[];C=[];D=[]
    def pal(x,y,R,h,v,col):
        G=np.stack(np.meshgrid(np.arange(-3,4),np.arange(-3,4),np.arange(0,int(h/v)),indexing='ij'),-1).reshape(-1,3); q=np.hypot(G[:,0],G[:,1])*v; m=(q<R*(1+.8*np.exp(-G[:,2]*v*1.6)))&(q>R-v*1.2); G=G[m]; P.extend(np.c_[x+G[:,0]*v,y+G[:,1]*v,G[:,2]*v]); C.extend(lin(col)*(r.uniform(.7,1.2,len(G))[:,None])+((rumore(G[:,0]*.6+x,G[:,1]*.6,G[:,2]*.25)>.56)[:,None]*lin('#5f8f3a')*.5)); D.extend([v]*len(G))
    for i in range(26): x=(-1)**i*r.uniform(1.8,13); y=r.uniform(3.2,17); pal(x,y,r.uniform(.22,.46),11,.17,'#4d3a28')
    for i in range(30): x=(-1)**i*r.uniform(1.4,9); y=r.uniform(2.2,8); h=int(r.integers(30,60)); P.extend([(x+k*.012*(i%5-2),y,k*.09) for k in range(h)]); C.extend([lin('#86b13c')*(.45 if k%6==0 else r.uniform(.9,1.1)) for k in range(h)]); D.extend([.085]*h)
    for i in range(95):
        x=r.uniform(-9,9); y=r.uniform(1.0,9); g=r.uniform(.7,1.4); cc=lin(['#3f8f3a','#2f7a3a','#5fae3f'][i%3])
        for f in range(8):
            a=f*math.pi/4+r.uniform(-.2,.2); L_=int(9*g+3)
            for k in range(L_): d=k*.075; z=.10+d*1.15-d*d*.95/g; lar=max(0,(1-abs(k/L_-.45)*1.6)); P+=[(x+math.cos(a)*d-math.sin(a)*w*.07,y+math.sin(a)*d+math.cos(a)*w*.07,max(.03,z)) for w in((-1,0,1) if lar>.45 else (0,))]; m_=3 if lar>.45 else 1; C+=[cc*r.uniform(.75,1.2)]*m_; D+=[.07]*m_
    for i in range(26): # chiome in alto
        x,y,z=r.uniform(-9,9),r.uniform(3,13),r.uniform(5.0,8.5); G=np.stack(np.meshgrid(*[np.arange(-5,6)]*3,indexing='ij'),-1).reshape(-1,3); q=np.linalg.norm(G*[1,1,1.6],axis=1); m=(q<5.6*(.55+.8*rumore(G[:,0]*.4+i,G[:,1]*.4,G[:,2]*.4)))&(q>2); G=G[m]; P.extend(np.c_[x+G[:,0]*.24,y+G[:,1]*.24,z+G[:,2]*.24]); C.extend(lin('#2f7436')*r.uniform(.6,1.3,len(G))[:,None]); D.extend([.24]*len(G))
    GIU=rete(len(P),materiale('giungla',rug=.8,spec=.12),'giungla',True); colora(GIU,np.clip(np.array(C),0,1)); cubi(GIU,np.array(P),np.array(D))
    # pini
    P=[];C=[];D=[]; pr=np.random.default_rng(12)
    for i in range(46):
        y=pr.uniform(6.5,30); x=(-1)**i*pr.uniform(2.2,5+y*.75); g=pr.uniform(.8,1.5); v=.15*g; H_=int(pr.integers(22,34)); P+=[(x+a*v,y+b*v,k*v) for k in range(6) for a in(0,1) for b in(0,1)]; C+=[lin('#5a3d28')*pr.uniform(.7,1.2) for _ in range(24)]; D+=[v]*24; cc=lin(['#2f6b3c','#255a3a','#3f7f3a','#c98a2c'][3 if i%9==4 else i%3])
        for k in range(4,H_):
            R_=(H_-k)/(H_-4)*7.2*(.62+.38*(1-(k%5)/5))+.3; q=np.arange(-8,9); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); d=np.hypot(*G.T); G=G[(d<=R_)&(d>R_-2.1)]; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,np.full(len(G),k*v)-np.hypot(*G.T)*v*.25]); C+=list(cc*(pr.uniform(.6,1.2,len(G))*(.75+.4*(k%5==0)))[:,None]); D+=[v]*len(G)
    PIN=rete(len(P),materiale('pini',rug=.85,spec=.08),'pini',True); colora(PIN,np.clip(np.array(C),0,1)); cubi(PIN,np.array(P),np.array(D)*1.02)
    # palme sulla riva lontana + cespugli
    P=[];C=[];D=[]; pr=np.random.default_rng(21)
    for i in range(34):
        y=pr.uniform(8.5,30); x=(-1)**i*pr.uniform(1.2,4.5+y*.70); g=pr.uniform(.8,1.35); v=.13*g; H_=int(pr.integers(26,44)); cu=pr.normal(0,.012); P+=[(x+cu*k*k*v*.8+a*v,y+b*v,k*v) for k in range(H_) for a in(0,1) for b in(0,1)]; C+=[lin('#7a5b3c')*pr.uniform(.7,1.2)*(.75 if (j//4)%3==0 else 1) for j in range(H_*4)]; D+=[v]*(H_*4); x2=x+cu*H_*H_*v*.8; cc=lin(['#4f9a3a','#3c8436','#7ab243'][i%3])
        for f in range(13):
            a=f*2*math.pi/13+pr.uniform(-.15,.15); e0=pr.uniform(.2,1.1)
            for k in range(13): d=k*v*.95; z=H_*v+d*e0-d*d*.42/g; w_=max(0,1-abs(k/12-.5)*1.7); P+=[(x2+math.cos(a)*d-math.sin(a)*w*v*.8,y+math.sin(a)*d+math.cos(a)*w*v*.8,z-abs(w)*v*.4) for w in((-1,0,1) if w_>.35 else (0,))]; m_=3 if w_>.35 else 1; C+=[cc*pr.uniform(.7,1.2)]*m_; D+=[v*.95]*m_
    for i in range(150):
        y=pr.uniform(5.6,14); x=pr.uniform(-5-y*.7,5+y*.7); R_=pr.uniform(.35,.95); v=.15; q=np.arange(-7,8); G=np.stack(np.meshgrid(q,q,np.arange(0,8),indexing='ij'),-1).reshape(-1,3); d=np.linalg.norm(G*[1,1,1.25],axis=1)*v/R_; m=(d<1+.4*(rumore(G[:,0]*.6+i,G[:,1]*.6,G[:,2]*.6)-.5))&(d>.62); G=G[m]; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,G[:,2]*v]); C+=list(lin(['#4c8c35','#3a7a38','#76a83c'][i%3])*(pr.uniform(.65,1.15,len(G))*(.7+.05*G[:,2]))[:,None]); D+=[v]*len(G)
    PAL=rete(len(P),materiale('palme',rug=.85,spec=.08),'palme',True); colora(PAL,np.clip(np.array(C),0,1)); cubi(PAL,np.array(P),np.array(D)*1.02)
    # ninfee giganti: dischi verdi col bordo rialzato, qualche fiore
    P=[];C=[];D=[]; pr=np.random.default_rng(8); v=.05
    for i,(x,y,R_) in enumerate(((-2.6,1.6,.52),(-1.2,2.6,.62),(1.5,2.0,.56),(2.9,3.1,.66),(.3,3.8,.60),(-3.9,3.4,.6),(4.6,1.9,.5),(-5.6,2.2,.6),(6.6,3.0,.62),(-1.9,-1.9,.42),(2.2,-2.0,.46),(-7.6,3.4,.6),(8.6,2.4,.6))):
        q=np.arange(-14,15); G=np.stack(np.meshgrid(q,q,indexing='ij'),-1).reshape(-1,2); d=np.hypot(*G.T)*v; an_=np.arctan2(G[:,1],G[:,0]); m=(d<R_)&~((abs(an_-(i*1.7%6.2-3.1))<.14)&(d>.1)); G=G[m]; d=d[m]; bo=d>R_-v*1.1; c=lin('#5fa63a')*pr.uniform(.85,1.12,len(G))[:,None]; c[(np.sin(an_[m]*9)>.86)]*=1.35; c[bo]=lin('#b3563f')*1.0; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,np.zeros(len(G))]); C+=list(c); D+=[v]*len(G); g=G[bo]; P+=list(np.c_[x+g[:,0]*v,y+g[:,1]*v,np.full(len(g),v)]); C+=[lin('#8fc04a')*pr.uniform(.85,1.1) for _ in g]; D+=[v]*len(g)
        if i%3==1:
            for a in range(10):
                for h in range(4): P.append((x+.1+math.cos(a*.628)*(.03+h*.022),y+math.sin(a*.628)*(.03+h*.022),.05+h*.032)); C.append(lin('#ffd3e4' if h>1 else '#f58fb5')); D.append(.036)
    rec_['nin']=(np.array(P),np.array(D)); NIN=rete(len(P),materiale('ninfee',rug=.45,spec=.4),'ninfee'); colora(NIN,np.clip(np.array(C),0,1))
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>8.2+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); C.append((lin('#f6fbff') if ne else lin('#6d7f96'))*r.uniform(.86,1.08))
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); colora(MON,np.clip(np.array(C),0,1)); cubi(MON,np.array(P),v*1.02)
    # fiume: griglia di cubi che ondeggiano
    G=np.stack(np.meshgrid(np.arange(-75,76),np.arange(-44,30),indexing='ij'),-1).reshape(-1,2); rec_['acq']=G; ACQ=rete(len(G),materiale('acqua',rug=.12,spec=.8),'acqua',True)
    # salmoni
    v=.026; G=np.stack(np.meshgrid(np.arange(-13,14),np.arange(-3,4),np.arange(-6,7),indexing='ij'),-1).reshape(-1,3); q=np.sqrt((G[:,0]/10.)**2+(G[:,1]/2.4)**2+(G[:,2]/3.4)**2); cod=(G[:,0]<-7)&(abs(G[:,2])<(-G[:,0]-7)*1.0+1)&(G[:,1]==0); pin=(abs(G[:,0]-0)<3)&(G[:,2]>2)&(G[:,2]<5)&(G[:,1]==0); G=G[(q<1)|cod|pin]; c=np.where((G[:,2]>0)[:,None],lin('#c9962f'),lin('#f6e3a0')); c[G[:,0]>6]=lin('#9a6a24'); c[(G[:,0]==7)&(G[:,2]==1)&(abs(G[:,1])>0)]=lin('#0a0a0a'); rec_['pes']=G*v; PES=[]
    for i in range(3): o=rete(len(G),materiale(f'pesce{i}',rug=.3,spec=.6),f'pesce{i}'); colora(o,np.clip(c*np.random.default_rng(i).uniform(.8,1.15,len(G))[:,None],0,1)); PES.append(o)
    # corridore: pezzi rigidi (testa, busto, braccia, avambracci, cosce, gambe)
    v=.042; Q=[]; box=lambda p,x,y,z,c: Q.extend([(p,(i+.5)*v,(j+.5)*v,(k+.5)*v,c) for i in range(*x) for j in range(*y) for k in range(*z)])
    box(0,(-2,3),(-2,3),(36,41),0); box(0,(-3,2),(-3,4),(38,43),4); box(0,(3,4),(-1,2),(38,39),0); box(1,(-2,2),(-4,5),(25,35),1); box(1,(-2,2),(-3,4),(21,25),2); box(1,(-1,1),(-1,2),(35,36),0); box(1,(2,3),(-1,2),(29,32),5); box(1,(-3,-2),(-1,2),(29,32),5)
    for i,g in((0,1),(1,-1)):
        y=(5,8) if g>0 else (-7,-4); box(2+i,(-1,2),y,(28,35),0); box(4+i,(-1,2),y,(20,28),0); y=(1,4) if g>0 else (-3,0); box(6+i,(-2,2),y,(12,22),2); box(6+i,(-1,2),y,(11,14),0); box(8+i,(-1,2),y,(2,11),0); box(8+i,(-1,4),y,(0,2),3)
    rec_['uo']=np.array([q[:4] for q in Q],float); UOM=rete(len(Q),materiale('uomo',rug=.7),'uomo'); colora(UOM,np.array([lin(['#b97a50','#e23b3b','#24408f','#f4f4f4','#2a1a12','#ffffff'][q[4]])*r.uniform(.88,1.08) for q in Q]))
    # mano del gorilla: palmo verso il fondo, dorso verso -y, unghie piatte
    P=[];C=[];I=[]; v=.0085; dita=[(-.052,.105,.105,.0175),(-.017,.112,.122,.0185),(.018,.110,.116,.0180),(.052,.100,.092,.0165)]
    G=griglia((-.16,-.07,-.42),(.16,.07,.13),v).reshape(-1,3); q=np.minimum(ell(G,(0,.0,.035),(.082,.036,.088)),cono_(G,A(0,0,-.42),A(0,0,-.03),.074,.050)); q=np.where(q<=1,q,9); nf=rumore(G[:,0]*60+30,G[:,1]*60+30,G[:,2]*24+30); m=(q<1)&(q>.72); c=np.where((G[:,2:3]>-.045+.02*(nf[:,None]-.5)),lin('#5a4e4b')*(.85+.35*nf[:,None]),lin('#3b3944')*(.6+1.3*nf[:,None])); P.append(G[m]); C.append(c[m]); I.append(np.zeros(m.sum()))
    for i,(x,z0,L_,R_) in enumerate(dita+[(.085,.0,.095,.0195)]):
        G=griglia((-.03,-.03,-.03),(.03,.03,L_+.03),v*.92).reshape(-1,3); q=cono_(G,A(0,0,0),A(0,0,L_),R_*1.08,R_*.92); nf=rumore(G[:,0]*60+30+i,G[:,1]*60+30,G[:,2]*60+30); m=(q<1)&(q>.45); c=lin('#5a4e4b')*(.85+.35*nf[:,None]); c[abs(G[:,2]-L_*.36)<.005]*=.7; c[abs(G[:,2]-L_*.68)<.005]*=.7; un=(G[:,2]>L_*.80)&(G[:,1]<-.35*R_)&(abs(G[:,0])<R_*.68)&(G[:,2]<L_+R_*.75); c[un]=lin('#e8d2c4')*1.0; P.append(G[m]); C.append(c[m]); I.append(np.full(m.sum(),i+1))
    rec_['man']=(np.concatenate(P),np.concatenate(I)); MAN=rete(len(rec_['man'][0]),materiale('mano',rug=.6,spec=.3),'mano'); colora(MAN,np.clip(np.concatenate(C),0,1))
    # rametto da mangiare
    q=[(0,0,k*.02,0) for k in range(-12,22)]
    for k in range(16):
        a=k*2.4; z=.06+k*.022
        for j in range(1,8): q+=[(math.cos(a)*j*.017,math.sin(a)*j*.017,z+j*.011-j*j*.0012,1+k%2)]+([(math.cos(a)*j*.017-math.sin(a)*w*.014,math.sin(a)*j*.017+math.cos(a)*w*.014,z+j*.011-j*j*.0012,1+k%2) for w in(-1,1)] if 1<j<6 else [])
    q=np.array(q); rec_['ram']=q; RAM=rete(len(q),materiale('ramo',rug=.6),'ramo'); colora(RAM,np.array([lin(c) for c in('#8a6a3a','#6fc043','#4f9a36')])[q[:,3].astype(int)]*r.uniform(.8,1.15,len(q))[:,None])
    # tronco da spezzare: due meta
    v=.020; G=np.stack(np.meshgrid(np.arange(-5,6),np.arange(-22,22),np.arange(-5,6),indexing='ij'),-1).reshape(-1,3); q=np.hypot(G[:,0],G[:,2]); fr=np.where(G[:,1]<0,-1,1); lim=1.6*np.sin(G[:,0]*2.1)+1.6*np.sin(G[:,2]*2.7+1); m=(q<4.6)&((q>2.6)|(abs(G[:,1])>19)|(abs(G[:,1])<4)); G=G[m]; q=q[m]; fr=np.where(G[:,1]+.5<lim[m],-1,1); c=np.where((q>3.4)[:,None],lin('#6b4a2e')*(.7+.6*rumore(G[:,0]*.9+9,G[:,1]*.25+9,G[:,2]*.9+9))[:,None],lin('#d9b27a')*(.85+.15*np.sin(q*4))[:,None]); rec_['tro']=((G+[0,.5,0])*v,fr); TRO=rete(len(G),materiale('tronco',rug=.85,spec=.1),'tronco'); colora(TRO,np.clip(c,0,1))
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
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.95,spec=.05),'roccia'); colora(ROC,np.clip(lin('#9c7f63')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#e8c890')*1.6,0,1)); cubi(ROC,G*v-[0,0,.09],v)
    # recinto dello zoo sul piano x=0: pali e rete con un buco
    P=[];C=[];D=[]
    for y in np.arange(-1.35,9.01,1.5): P+=[(0,y,k*.09) for k in range(27)]; C+=[lin('#5e6b74')*r.uniform(.85,1.1) for _ in range(27)]; D+=[.095]*27
    for y in np.arange(-1.35,9,.05):
        for z in np.arange(.05,2.35,.05):
            i=int(round(y/.05)); j=int(round(z/.05)); buco=((y+.55)/.42)**2+((z-.98)/.34)**2<1
            if ((i+j)%5==0 or (i-j)%5==0) and not buco: P.append((0,y,z)); C.append(lin('#aab6bd')*r.uniform(.85,1.1)); D.append(.036)
    REC=rete(len(P),materiale('recinto',rug=.4,spec=.5),'recinto'); colora(REC,np.array(C)); cubi(REC,np.array(P),np.array(D))
    G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-9,10),indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.2]; SOLE=rete(len(G),materiale('disco',emis=1.25,nebbia=0),'disco',True); colora(SOLE,np.tile(lin('#fff0b0'),(len(G),1))); rec_['sole']=G; SOLE.visible_diffuse=SOLE.visible_glossy=SOLE.visible_shadow=False
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n,sole=(6.,46.,9.),alberi=True):
    global AMBO
    cielo,neb,k,sol,con,fc,terra,erba=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*b[:,None]; colora(TERRA,np.clip(c*1.05,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32)); colora(ERBA,np.clip(np.array([lin(c) for c in erba])[Eb[:,6].astype(int)]*Eb[:,7:8]*(.55+.6*Eb[:,2:3]/Eb[:,3:4]),0,1))
    ALB.hide_render=not(alberi and n in('savana','sera')); PAL.hide_render=n not in('riva','tramonto'); NIN.hide_render=True; GIU.location=(0,0,0); ERBA.location=(0,0,0); ERBA.hide_render=n=='spazio'; PIN.hide_render=n not in('bosco','arena'); MON.hide_render=n not in('bosco','arena'); ACQ.hide_render=True; GLO.hide_render=STE.hide_render=n!='spazio'; TERRA.hide_render=PIANO.hide_render=n=='spazio'
    for o in PES+CET+UOV+[VEL_,BOL,UOM,MAN,RAM,TRO]: o.hide_render=True
    ACQ.visible_shadow=ACQ.visible_diffuse=n not in('sotto','mare')
    GIU.hide_render=n!='giungla'; REC.hide_render=n!='zoo'; ROC.hide_render=True; SOLE.hide_render=n not in('savana','sera','arena','tramonto'); G=rec_['sole']; cubi(SOLE,np.c_[sole[0]+G[:,0]*.62,np.full(len(G),sole[1]),sole[2]+G[:,1]*.62],.60)
def erba(T,alta=1.,dx=0.,togli=None,h=1.,sotto=0):
    """vento nell'erba; togli: [(x,y,raggio)] zone libere; dx sposta tutto (per le corse)"""
    v=Eb; k=v[:,2]; x=(v[:,0]-dx+20)%40-20+dx; y=v[:,1]; w=np.sin(T*2.1+x*.9+y*.6)*.5+np.sin(T*3.7+x*2.3)*.25; u=k/9; s=np.full(len(v),.034); z=(k+.5)*.034*alta
    P=np.stack([x+(v[:,4]+.16*w+.05)*u*u*alta*1.5,y+v[:,5]*u*u*alta*1.5,z+sotto],1)
    ok=np.ones(len(v),bool)
    for (a,b,r) in togli or []: ok&=np.hypot(x-a,y-b)>r
    cubi(ERBA,P,np.where(ok,s*(1-.45*k/v[:,3])*(1+.25*(alta-1)),0)*1.25)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def fiume(T,x0=0.,y0=0.,z0=0.,tinta='#2c8a8a',schiuma='#e2fff2',onde=1.,urti=(),nin=True,ndx=0.,da=-99.,xa=-99.):
    """acqua: superficie a z0+.17 ; urti = [(x,y,istante,forza)] cerchi che si allargano ; x0 = centro in multipli di cubo"""
    G=rec_['acq']; v=.17; x0=round(x0/v)*v; x=G[:,0]*v+x0; y=G[:,1]*v+y0; ACQ.hide_render=False; h=onde*(.030*np.sin(x*2.3+T*3.4+y*1.1)+.024*np.sin(y*3.1-T*2.6+x*.7)+.016*np.sin(x*5.1+T*5.)); an=0*h
    for (a,b,t0,f) in urti:
        e=T-t0
        if 0<e<2.2: d=np.hypot(x-a,y-b); w=np.exp(-((d-.25-e*1.9)/.20)**2)*np.exp(-e*1.7)*f; h=h+.13*w; an=np.maximum(an,w)
    s=np.clip(np.clip((h+.0)/.085,0,1)**3*.8+an*.9,0,1)[:,None]; sch=np.modf(abs(np.sin((np.round(x/v))*12.9898+np.round(y/v)*78.233)*43758.5))[0]; c=lin(tinta)*(.78+.34*sch[:,None])*(1-s*.75)+lin(schiuma)*s*.75; colora(ACQ,np.clip(c,0,1)); cubi(ACQ,np.c_[x,y,np.round(h/.02)*.02+.17-v/2+z0],np.where((y<da+.25*np.sin(x*.9))|(x<xa+.22*np.sin(y*.9)+.10*np.sin(y*2.3)),0,v*1.03))
    if nin: P,D=rec_['nin']; NIN.hide_render=False; X=(P[:,0]-ndx+9)%18-9+ndx; cubi(NIN,np.c_[X,P[:,1]+y0,P[:,2]+z0+.185+.018*np.sin(T*2.2+np.round(P[:,1])*1.3)],D*1.04)
def fondale(T):
    """riflessi di luce che ballano sul fondo"""
    c=lin(AMB[AMBO][6][0])*(1-rec_['t'][0][:,None])+lin(AMB[AMBO][6][1])*rec_['t'][0][:,None]; X,Y=rec_['xy']; w=np.sin(X*2.1+T*1.5+1.4*np.sin(Y*1.7-T*1.1))*np.sin(Y*2.4-T*1.3+1.2*np.sin(X*1.5+T*.9)); colora(TERRA,np.clip(c*(rec_['t'][1]*(.80+1.1*np.clip(1-abs(w)*4.5,0,1)))[:,None],0,1))
def salmone(i,p,ang_,yaw=0.,t=0.):
    G=rec_['pes']; o=PES[i]; o.hide_render=False; q=G.copy(); q[:,1]+=.05*np.sin(t*22+q[:,0]*9)*np.clip(.5-q[:,0]*2,0,1.2); q=q@(rz(yaw)@ry(ang_)).T*.85+np.array(p,float); cubi(o,q,.026*.85*1.05)
def corridore(t,x,y,yaw=0.,passo=.46):
    """t in secondi; passo = durata di un ciclo"""
    G=rec_['uo']; UOM.hide_render=False; w=2*math.pi*t/passo; P=G[:,1:].copy(); I=G[:,0]
    def gira(ids,piv,a): m=np.isin(I,ids); P[m]=(P[m]-piv)@ry(a).T+piv
    for i,g in((0,0.),(1,math.pi)):
        c=math.sin(w+g); k=max(0,math.cos(w+g)); gira([8+i],A(0,0,.47),-(.25+1.5*k)); gira([6+i,8+i],A(0,0,.90),.15+.85*c); gira([4+i],A(.02,0,1.18),1.45); gira([2+i,4+i],A(.02,0,1.43),-.75*c-.15)
    m=I<6; P[m]=(P[m]-A(0,0,.92))@ry(-.16).T+A(0,0,.92); P[:,2]+=.05+.05*abs(math.sin(w)); cubi(UOM,P@rz(yaw).T+A(x,y,0),.0435); return A(x,y,1.9)
def mano(t,p,sc=1.,giro=None,apri=1.):
    q,I=rec_['man']; MAN.hide_render=False; o=q.copy(); B=[(-.052,.105),(-.017,.112),(.018,.110),(.052,.100),(.066,.020)]
    for i,(x,z) in enumerate(B): m=I==i+1; a=(x*2.6 if i<4 else .85)*apri; b=.10*math.sin(t*3.2-i*.7)-.10; o[m]=o[m]@rx(b).T@ry(-a).T+A(x,0,z)
    o=o*sc@(giro if giro is not None else np.eye(3)).T+np.array(p,float); cubi(MAN,o,.0088*sc)
def ramo(p,giro,sc=1.,resto=1.):
    q=rec_['ram']; RAM.hide_render=False; z=q[:,2]; cubi(RAM,q[:,:3]*sc@giro.T+np.array(p,float),np.where(z<.06+.40*resto,.019*sc,0))
def tronco(p,rotto=0.,giro=None):
    """rotto = secondi dalla rottura"""
    q,f=rec_['tro']; TRO.hide_render=False; o=q.copy()
    if rotto>0:
        for g in(-1,1): m=f==g; c=A(0,g*.22,0); o[m]=(o[m]-c)@(rx(-g*rotto*3.2)@ry(rotto*1.5)).T+c+A(.35*rotto,g*.75*rotto,.5*rotto-4.2*rotto*rotto)
    cubi(TRO,o@(giro if giro is not None else np.eye(3)).T+np.array(p,float),.0205)
def globo(a,c=(0,0,0),incl=0.):
    """gira il mondo: a = longitudine rivolta a chi guarda (-y)"""
    R=ry(incl)@rz(math.radians(-90-a)); cubi(GLO,rec_['glo']@R.T+np.array(c,float),.0525); return R
def sul_globo(R,lat,lon,c,az=0.):
    la,lo=math.radians(lat),math.radians(lon); up=R@np.array([math.cos(la)*math.cos(lo),math.cos(la)*math.sin(lo),math.sin(la)]); vi=np.array([0,-1.,0]); fx=np.cross(vi,up); fx/=np.linalg.norm(fx); fy=np.cross(up,fx); M=np.stack([fx,fy,up],1); return np.array(c,float)+up*1.15,M@rz(az)
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); p=r.uniform(0,1,(110,3))*D_+np.array([.25*T,.05*T,.06*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.006,.016,110)); C[:110]=lin('#fff0c0'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
