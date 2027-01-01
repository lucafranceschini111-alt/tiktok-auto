import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from felini import *; import bestie,tasso,ghiottone,donnola; from bestie import cono as cono_; from mathutils import Vector,Matrix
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
class Bestia:
    def __init__(s,n,k):
        s.n=n; s.M=dict(leo=ghiottone,iena=tasso,don=donnola)[n]; v0=s.M.VB; s.M.VB=dict(leo=.0262,iena=.0225,don=.0205)[n]; s.D=s.M.felino(n); s.M.VB=v0; P,c=s.D[0],np.clip(s.D[1],0,1)
        s.c=c; s.o=[]
        for i in range(k): o=rete(len(P),materiale(f'{n}{i}',rug=.72,spec=.18),f'{n}{i}'); colora(o,s.c); s.o.append(o)
    def posa(s,k,p,loc=(0,0,0),yaw=0,sc=1.,giro=None):
        o=s.o[k]; o.hide_render=False; v,K=s.M.vertici(s.D,p,(0,0,0),yaw,sc)
        if giro is not None: v=v@giro.T; K={q:giro@w for q,w in K.items()}
        l=np.array(loc,float); riempi(o,v+l); return {q:w+l for q,w in K.items()}
NIC=(.25,0,1.35) # dove sta la carne nella neve
RAMO=9.12 # spessore della neve
AMB=dict( # orizzonte, basso, medio, alto | nebbia, densità | sole (colore, forza) | contro | cielo forza | terra | erba
 savana=(('#fff1cf','#c9e6e6','#74c0e4','#2f80c8'),'#e6dfc0',.0115,('#fff0d0',4.1),('#ffe6bc',1.9),.72,('#c49a55','#946a38'),('#d8b04a','#b99a3a','#e9d070')),
 sera=(('#ffd070','#ff9f5c','#d0607a','#4a3b86'),'#f0a06a',.0125,('#ffe2c0',4.2),('#ffb070',3.6),.78,('#b4864e','#7c5836'),('#d4a844','#a68c38','#efcf68')),
 neve=(('#f4f8fb','#cfe4f2','#86bde6','#3f86cc'),'#dbe9f4',.0125,('#fff3df',3.1),('#dcecff',1.9),.66,('#f4f8fc','#c3d2e4'),('#cdbb86','#a8985f','#e6eef4')),
 autunno=(('#fff0cf','#cfe9e4','#7cc3dc','#3585c0'),'#efdcb4',.0115,('#fff0d4',3.9),('#ffdca0',2.6),.74,('#8f9a4a','#6a7438'),('#e8a63a','#cf7a2c','#f0d062')))
def prepara(w=1080,h=1920,camp=14,fili=4):
    global S_,CAM,leo,ien,don,ALBERO,ALB2,CIBO,GELO,MON,POLV,ERBA,TERRA,ALB,ROC,SOLE,ANELLI,RAMPA,BG,Eb,Eh,Ec,Es,AMBO,PIANO,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); AMBO=None; ris=(w,h); r=np.random.default_rng(3)
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; BG=T.nodes['Background']; g=nodo(T,'ShaderNodeNewGeometry'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],sp.inputs[0]); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[1].default_value=0; mr.inputs[2].default_value=-.62; st=nodo(T,'ShaderNodeMath',operation='SNAP'); st.inputs[1].default_value=.035; T.links.new(sp.outputs[2],mr.inputs[0]); T.links.new(mr.outputs[0],st.inputs[0]); RAMPA=nodo(T,'ShaderNodeValToRGB'); e=RAMPA.color_ramp.elements; e[0].position=0; e[1].position=1; e.new(.16); e.new(.48); T.links.new(st.outputs[0],RAMPA.inputs[0]); T.links.new(RAMPA.outputs[0],BG.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); m2=nodo(T,'ShaderNodeMapRange'); m2.name='forza'; m2.inputs[4].default_value=1; T.links.new(lp.outputs['Is Camera Ray'],m2.inputs[0]); T.links.new(m2.outputs[0],BG.inputs[1])
    for n,rot,a in(('sole',(.86,-.42,0),.02),('contro',(-1.12,.35,0),.08),('riemp',(1.2,0,0),.5)): l=bpy.data.lights.new(n,'SUN'); l.angle=a; o=bpy.data.objects.new(n,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=400; c.dof.use_dof=True
    leo=Bestia('leo',1); ien=Bestia('iena',1); don=Bestia('don',1)
    # terra a blocchi
    c_=.19; X,Y=np.meshgrid(np.arange(-118,119),np.arange(-64,110),indexing='ij'); H=np.round((rumore(X*.07,Y*.07,0)*1.5+rumore(X*.25,Y*.25,4)*.7+rumore(X*.9,Y*.9,2)*.5)/.25)*.25; H=H-H.max(); q=np.clip((abs(Y*c_+.0)-1.2)/2,0,1); H=H*(.045+.12*q)*1.; P=np.stack([X*c_,Y*c_,H-c_/2],-1).reshape(-1,3); TERRA=rete(len(P),materiale('terra',rug=.95,spec=.05),'terra',True); cubi(TERRA,P,c_*1.09); TERRA['n']=len(P); rec_=dict(t=(np.clip((rumore(X*.16,Y*.16,7).ravel()-.3)*2.2,0,1),r.uniform(.80,1.14,len(P))))
    me=bpy.data.meshes.new('piano'); me.from_pydata([(-300,-300,-.5),(300,-300,-.5),(300,300,-.5),(-300,300,-.5)],[],[(0,1,2,3)]); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(MAT[-1]); PIANO=bpy.data.objects.new('piano',me); s.collection.objects.link(PIANO)
    # erba: ciuffi di fili fatti di cubetti
    nt=3300; bx=r.uniform(-20,20,nt); by=np.where(r.random(nt)<.45,r.uniform(-4.6,3.5,nt),r.uniform(.9,16,nt)); v=[]
    for i in range(nt):
        for f in range(4 if by[i]<4 else 2):
            a,b=r.normal(0,.075,2); h=int(r.integers(3,9)); lx,ly=r.normal(0,.10,2)
            for k in range(h): v.append((bx[i]+a,by[i]+b,k,h,lx,ly,r.integers(0,3),r.uniform(.8,1.15)))
    v=np.array(v); Eb=v; ERBA=rete(len(v),materiale('erba',rug=.8,spec=.1),'erba',True)
    # pini con la neve
    P=[];C=[];D=[];AU=[]
    for i,(x,y,g) in enumerate(((-6.2,11,1.),(-9.5,14,1.3),(6.6,12.5,1.15),(10.5,15,1.3),(-3.6,19,1.2),(3.4,21,1.3),(-14,18,1.4),(15,20,1.4),(0.2,27,1.5),(-8,27,1.6),(8.5,28,1.6),(-20,26,1.6),(21,27,1.6),(-3.8,36,1.8),(5,38,1.8),(14,37,1.8),(-14,37,1.8),(27,36,1.8),(-27,35,1.8))):
        v=.20*g; alt=int(27+i*7%6); tr=4
        for k in range(tr+2): P+=[(x+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#4b3526')*r.uniform(.8,1.2) for _ in range(4)]; D+=[v]*4
        G=np.stack(np.meshgrid(np.arange(-10,12),np.arange(-10,12),np.arange(tr,alt+1),indexing='ij'),-1); gx,gy,gz=G[...,0]-.5,G[...,1]-.5,G[...,2]; u=(alt-gz)/(alt-tr); rr=8.6*u**.85*(.70+.42*((alt-gz)%5)/4)+.6; m=np.hypot(gx,gy)<rr*(.82+.36*rumore(G[...,0]*.7+i*3,G[...,1]*.7,G[...,2]*.7)); k_=pelle(m); su_=m&~np.pad(m,((0,0),(0,0),(0,1)))[...,1:]; g3=G[k_]; ne=su_[k_]&(r.random(len(g3))<.80); ro_=r.uniform(.66,1.18,len(g3))[:,None]; AU+=[lin('#5a3c28')]*(4*(tr+2)); ca=[lin(h) for h in('#e9a02c','#d9641f','#f2c440','#c8461c','#7f8f34')][(i*7+2)%5]; AU+=list(ca*ro_*(.72+.5*np.clip((g3[:,2:3]-tr)/(alt-tr),0,1)))
        P+=list(np.c_[x+g3[:,0]*v,y+g3[:,1]*v,g3[:,2]*v]); c=lin('#2f5b45')*r.uniform(.6,1.25,len(g3))[:,None]; c[ne]=lin('#f2f7fc')*r.uniform(.86,1.04,ne.sum())[:,None]; C+=list(c); D+=[v]*len(g3)
    ALB=rete(len(P),materiale('alberi',rug=.9,spec=.05),'alberi',True); rec_['alb']=(np.clip(np.array(C),0,1),np.clip(np.array(AU),0,1)); colora(ALB,rec_['alb'][0]); cubi(ALB,np.array(P),np.array(D))
    # acacie
    P=[];C=[];D=[]
    for i,(x,y,g) in enumerate(((-7.5,13,1.),(6.8,17,1.25),(-15,24,1.5),(1.2,30,1.4),(15,26,1.3),(-3.5,40,1.6),(24,36,1.5),(-26,34,1.4))):
        v=.17*g; alt=int(13+i%3*2)
        for k in range(alt): P+= [(x+math.sin(k*.35+i)*.18*g+a*v,y+b*v,k*v) for a in(0,1) for b in(0,1)]; C+=[lin('#5b3b25')*r.uniform(.8,1.2) for _ in range(4)]
        G=np.stack(np.meshgrid(np.arange(-14,15),np.arange(-14,15),np.arange(-3,4),indexing='ij'),-1).reshape(-1,3); n_=rumore(G[:,0]*.3+i,G[:,1]*.3,G[:,2]*.4); m=((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)<.35+1.0*n_*1.1; G=G[m]; G=G[(((G[:,0]/13)**2+(G[:,1]/13)**2+(G[:,2]/2.6)**2)>.25)|(abs(G[:,2])>0)]; P+=list(np.c_[x+G[:,0]*v,y+G[:,1]*v,(alt+1+G[:,2])*v]); C+=list(lin('#6f8a34')*r.uniform(.7,1.2,len(G))[:,None]+np.clip(G[:,2:3],0,3)*.02); D+=[v]*(alt*4+len(G))
    ALB2=rete(len(P),materiale('acacie',rug=.9,spec=.05),'acacie',True); colora(ALB2,np.clip(np.array(C),0,1)); cubi(ALB2,np.array(P),np.array(D))
    # montagne con la neve
    v=1.15; X_,Y_=np.meshgrid(np.arange(-62,63),np.arange(0,26),indexing='ij'); h_=np.zeros(X_.shape)
    for x0,y0,al,la in((-26,12,13,15),(-8,15,17,17),(13,13,14,14),(31,15,18,18),(-46,14,17,17),(50,13,14,15)): h_=np.maximum(h_,al*np.clip(1-np.hypot(X_-x0,(Y_-y0)*1.25)/la,0,1)**.92)
    h_=np.round(h_+(rumore(X_*.35,Y_*.35,3)-.5)*4.5*(h_>1)); P=[];C=[]
    C2=[]
    for a,b in np.argwhere(h_>0):
        for k in range(max(0,int(h_[a,b])-3),int(h_[a,b])): ne=k>4.5+2.2*math.sin(a*1.3)+1.0*math.cos(b*2.1); P.append((X_[a,b]*v,52+Y_[a,b]*v,k*v)); u_=r.uniform(.86,1.08); C.append((lin('#f6fbff') if ne else lin('#7484a0'))*u_); C2.append((lin('#f6fbff') if k>10.5+2.2*math.sin(a*1.3) else lin('#8a9a6c'))*u_)
    MON=rete(len(P),materiale('monti',rug=.95,spec=.05,nebbia=.55),'monti',True); rec_['mon']=(np.clip(np.array(C),0,1),np.clip(np.array(C2),0,1)); colora(MON,rec_['mon'][0]); cubi(MON,np.array(P),v*1.02)
    # neve alta tagliata di netto: faccia a y=0, cima a z=RAMO, con la carne sepolta in una nicchia
    v=.19; pr=np.random.default_rng(8); nx,ny,nz=58,44,int(round(RAMO/v)); G=np.stack(np.meshgrid(np.arange(-29,30),np.arange(0,6),np.arange(nz),indexing='ij'),-1).reshape(-1,3); hx,hz_=G[:,0]*v-NIC[0],G[:,2]*v+v/2-NIC[2]; e_=(hx/1.25)**2+(hz_/.74)**2; prof=np.where(e_<1,4,0); m_=(G[:,1]==prof)|((e_>=1)&(e_<1.5)&(G[:,1]<5)); G=G[m_]; prof=prof[m_]; e_=e_[m_]; z=G[:,2]*v; on_=np.sin(z*2.6+.5*np.sin(G[:,0]*.16)+1.5*rumore(G[:,0]*.1+3,z*.4,G[:,1]*.1)); u=np.clip(z/RAMO,0,1)[:,None]; c=(lin('#9fc2e6')*(1-u)+lin('#eef5fc')*u)*(.94+.07*on_[:,None])*pr.uniform(.94,1.05,len(G))[:,None]; c[on_>.86]*=.90; c[(prof>0)|(G[:,1]>0)]*=.66; P=[G*v+[0,v/2,v/2]]; C=[c]; D=[np.full(len(G),v*1.05)]
    G=np.stack(np.meshgrid(np.arange(-44,45),np.arange(1,64),indexing='ij'),-1).reshape(-1,2); b_=(np.round(rumore(G[:,0]*.16,G[:,1]*.16,G[:,0]*0)*4)/4-.5)*.16*np.clip(G[:,1]/8-.6,0,1); P.append(np.c_[G*v+[0,v/2],RAMO-v/2+b_]); C.append(lin('#f2f7fd')*pr.uniform(.90,1.04,len(G))[:,None]); D.append(np.full(len(G),v*1.05)); pianoro=np.array([(x_*40.,31.5+y_*40.,RAMO-20.12) for x_ in(-2,-1,0,1,2) for y_ in(0,1,2)]); P.append(pianoro); C.append(np.tile(lin('#eaf2fa'),(15,1))); D.append(np.full(15,40.)); P,C,D=np.concatenate(P),np.concatenate(C),np.concatenate(D); ALBERO=rete(len(P),materiale('neve',rug=.9,spec=.08),'neve',True); colora(ALBERO,np.clip(C,0,1)); cubi(ALBERO,P,D); print('neve',len(P))
    # carne con l'osso, in due meta' (asse x)
    v=.0235; G=griglia((-.56,-.22,-.22),(.56,.22,.22),v); ca_=ell(G,(-.04,0,0),(.33,.185,.185)); os_=np.minimum.reduce([cono_(G,A(-.44,0,0),A(.44,0,0),.050,.050)]+[ell(G,(sx*.455,0,sz*.048),(.062,.062,.060)) for sx in(1,-1) for sz in(1,-1)]); F_=np.minimum(ca_,os_); q=F_<1; g3=G[q]; ca_=ca_[q]; n1=rumore(g3[:,0]*9+5,g3[:,1]*9+5,g3[:,2]*9+5); c=lin('#f4ead2')*pr.uniform(.88,1.05,len(g3))[:,None]; me_=ca_<1; c[me_]=(lin('#b23a32')*(.62+.75*n1[:,None])+lin('#f0c9b0')*(np.sin(g3[:,2:3]*52+g3[:,0:1]*18+n1[:,None]*6)>.82)*.5)[me_]; CIBO=[]; rec_['cibo']=[]
    for sg in(1,-1): w=(g3[:,0]*sg>-.012+.030*np.sin(g3[:,2]*70)); p3=np.pad(np.zeros(1),0); h=g3[w]; o=rete(len(h),materiale(f'cibo{sg}',rug=.45,spec=.35),f'cibo{sg}'); k_=c[w].copy(); in_=(abs(h[:,0])<.045); k_[in_&(np.hypot(h[:,1],h[:,2])<.050)]=lin('#e9b0a0'); colora(o,np.clip(k_,0,1)); CIBO.append(o); rec_['cibo'].append(h)
    # blocco di ghiaccio attorno alla carne: cubetti che si staccano e volano
    v=.062; G=griglia((-.56,-.30,-.28),(.56,.30,.28),v); m_=(abs(G[...,0])<.56)&(abs(G[...,1])<.30)&(abs(G[...,2])<.28); q=pelle(m_); g3=G[q]; n1=rumore(g3[:,0]*7.3+2,g3[:,1]*7.3+2,g3[:,2]*7.3+2); bo=(abs(g3[:,0])>.48).astype(int)+(abs(g3[:,1])>.22)+(abs(g3[:,2])>.20); k_=(bo>=2)|(n1>np.quantile(n1,.56)); g3=g3[k_]; GELO=rete(len(g3),materiale('gelo',rug=.12,spec=.7,emis=0),'gelo'); colora(GELO,np.clip((lin('#9fdcf6')*(1-n1[k_][:,None])+lin('#eafaff')*n1[k_][:,None])*pr.uniform(.86,1.08,len(g3))[:,None],0,1)); r_=pr.normal(0,1,(len(g3),3)); rec_['gelo']=(g3,v,r_,pr.uniform(.7,1.3,len(g3)))
    # roccia piatta su cui salire: cima a z=1.25, centro 0,0
    v=.10; dim=(49,31,14); G=np.stack(np.meshgrid(np.arange(-24,25),np.arange(-15,16),np.arange(-1,13),indexing='ij'),-1).reshape(-1,3); q=G*v; n1=rumore(q[:,0]*1.5+9,q[:,1]*1.5,q[:,2]*1.5); n_=rumore(q[:,0]*4+3,q[:,1]*4,q[:,2]*4); R=((abs(q[:,0])/(2.0-.42*q[:,2]))**3+(abs(q[:,1])/(1.25-.22*q[:,2]))**3)**(1/3); m=R<1.12-.85*(n1-.30)-.30*(n_-.5); m|=(q[:,2]>.9)&(q[:,2]<1.15)&(abs(q[:,0])<1.12)&(abs(q[:,1])<.55); ix=tuple((G-[-24,-15,-1]).T); m3=np.zeros(dim,bool); m3[ix]=m; k=pelle(m3)[ix]; G=G[k]; n1,n_=n1[k],n_[k]; ROC=rete(len(G),materiale('roccia',rug=.95,spec=.05),'roccia'); rec_['roc']=(np.clip(np.where(((G[:,2]*v>.95)&(n_>.28))[:,None],lin('#f2f7fd')*r.uniform(.9,1.04,len(G))[:,None],np.clip(lin('#8890a0')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35,0,1)),0,1),np.clip(lin('#a08a6e')*(r.uniform(.78,1.10,len(G))*(.45+.95*n1)*(.8+.4*n_))[:,None]*1.35+np.clip(G[:,2:3]*v-1.0,0,.2)*lin('#e8c890')*1.6,0,1)); colora(ROC,rec_['roc'][0]); cubi(ROC,G*v-[0,0,.09],v)
    G=np.stack(np.meshgrid(np.arange(-9,10),np.arange(-9,10),indexing='ij'),-1).reshape(-1,2); G=G[np.hypot(*G.T)<9.2]; SOLE=rete(len(G),materiale('disco',emis=1.25,nebbia=0),'disco',True); colora(SOLE,np.tile(lin('#fff0b0'),(len(G),1))); rec_['sole']=G; SOLE.visible_diffuse=SOLE.visible_glossy=SOLE.visible_shadow=False
    POLV=rete(420,materiale('polvere',rug=1,spec=0,nebbia=.6),'polvere'); ANELLI=[rete(150,materiale(f'an{i}',emis=1.7,nebbia=.2),f'an{i}') for i in(0,1)]; [colora(o,np.tile(lin(c),(150,1))) for o,c in zip(ANELLI,('#ffe14a','#fff6d0'))]
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x,s.render.resolution_y=ris; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def ambiente(n,sole=(6.,46.,9.),alberi=True):
    global AMBO
    for o in(ALB,ALB2,MON,SOLE): o.rotation_euler=(0,0,0)
    cielo,neb,k,sol,con,fc,terra,erba=AMB[n]; e=RAMPA.color_ramp.elements
    if AMBO!=n:
        AMBO=n
        for q,c in zip(sorted(e,key=lambda q:q.position),cielo): q.color=(*lin(c),1)
        for m in MAT: T=m.node_tree.nodes; T['neb'].inputs[0].default_value=(*lin(neb),1); T['kneb'].inputs[1].default_value=-k*m['f']
        for nm,(c,f) in(('sole',sol),('contro',con)): l=bpy.data.objects[nm].data; l.color=lin(c); l.energy=f
        S_.world.node_tree.nodes['forza'].inputs[3].default_value=fc; a,b=rec_['t']; c=(lin(terra[0])*(1-a[:,None])+lin(terra[1])*a[:,None])*b[:,None]; colora(TERRA,np.clip(c*1.05,0,1)); PIANO.data.attributes['col'].data.foreach_set('color',np.tile(np.r_[lin(terra[0]),1],4).astype(np.float32)); [colora(o_,rec_[k_][n!='neve']) for o_,k_ in((ALB,'alb'),(MON,'mon'),(ROC,'roc'))]; colora(ERBA,np.clip(np.array([lin(c) for c in erba])[Eb[:,6].astype(int)]*Eb[:,7:8]*(.55+.6*Eb[:,2:3]/Eb[:,3:4]),0,1))
    ALB.hide_render=not(alberi and n in('neve','autunno')); ALB2.hide_render=not(alberi and n in('savana','sera')); ALBERO.hide_render=GELO.hide_render=True; [setattr(o,'hide_render',True) for o in CIBO]; MON.hide_render=not alberi; ROC.hide_render=True; SOLE.hide_render=n!='sera'; G=rec_['sole']; cubi(SOLE,np.c_[sole[0]+G[:,0]*.62,np.full(len(G),sole[1]),sole[2]+G[:,1]*.62],.60)
def gira(a):
    for o in(ALB,ALB2,MON,SOLE): o.rotation_euler=(0,0,a)
def cibo(i,p,giro=np.eye(3),sc=1.): CIBO[i].hide_render=False; cubi(CIBO[i],rec_['cibo'][i]@np.array(giro).T*sc+np.array(p,float),.0235*1.06*sc)
def gelo(p,e=0.,sc=1.,giro=np.eye(3)):
    """e = secondi dalla rottura: i cubetti volano e cadono"""
    g,v,r,w=rec_['gelo']; GELO.hide_render=False; q=g*sc@np.array(giro).T+np.array(p,float); d=np.full(len(g),v*1.02*sc)
    if e>0: ve=(g/np.linalg.norm(g,axis=1)[:,None]*1.7+r*.75)*w[:,None]; ve[:,2]=abs(ve[:,2])*1.1+.8; q=q+ve*(1-math.exp(-1.6*e))/1.6*1.25; q[:,2]-=3.6*e*e; q[:,2]=np.maximum(q[:,2],v*.5*sc); d=d*np.clip(1.25-e*.55,.0,1)
    cubi(GELO,q,d)
def erba(T,alta=1.,dx=0.,togli=None,h=1.,sotto=0,corsia=()):
    """vento nell'erba; togli: [(x,y,raggio)] zone libere; dx sposta tutto (per le corse)"""
    v=Eb; k=v[:,2]; x=(v[:,0]-dx+20)%40-20+dx; y=v[:,1]; w=np.sin(T*2.1+x*.9+y*.6)*.5+np.sin(T*3.7+x*2.3)*.25; u=k/9; s=np.full(len(v),.034); z=(k+.5)*.034*alta
    P=np.stack([x+(v[:,4]+.16*w+.05)*u*u*alta*1.5,y+v[:,5]*u*u*alta*1.5,z+sotto],1)
    ok=np.ones(len(v),bool)
    for (a,b,r) in togli or []: ok&=np.hypot(x-a,y-b)>r
    for y0,l_ in corsia: ok&=abs(y-y0)>l_
    cubi(ERBA,P,np.where(ok,s*(1-.45*k/v[:,3])*(1+.25*(alta-1)),0)*1.25)
def camera(da,a,ang=30,fuoco=None,scossa=0,t=0,roll=0,f=16.,luce=1.0,mano=1.):
    da,a=np.array(da,float),np.array(a,float); m=mano*np.array([math.sin(t*1.3)*.022+math.sin(t*2.9)*.009,math.sin(t*1.1+1)*.02,math.sin(t*1.7+2)*.02]); da=da+m; a=a+m*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); l=bpy.data.objects['riemp']; l.data.energy=luce; l.rotation_euler=CAM.rotation_euler; CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=float(fuoco or np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.10
def polvere(E,t,T,c=(0,0,0),tinta='#d9b27a'):
    """E: (istante, punto, quanti, forza) sbuffi ; il resto pulviscolo nell'aria"""
    P=np.zeros((420,3)); D=np.zeros(420); C=np.tile(lin(tinta),(420,1)); r=np.random.default_rng(1); D_=np.array([5.,6,3.4]); nv=AMBO=='neve'; fo=AMBO=='autunno'; p=r.uniform(0,1,(110,3))*D_+np.array([.30*T,.08*T,-.55*T] if nv or fo else [.25*T,.05*T,.06*T])+.05*np.sin(T*.8+r.uniform(0,6,(110,3))); c=np.array(c,float); p=(p-c+D_/2)%D_-D_/2+c+[0,0,1.2]; d=np.linalg.norm(p-np.array(CAM.location),axis=1); P[:110]=p; D[:110]=np.where((d<1.2)|(p[:,2]<.1),0,r.uniform(.012,.030,110) if nv else r.uniform(.020,.040,110)*(np.arange(110)<46) if fo else r.uniform(.006,.016,110)); C[:110]=lin('#ffffff') if nv else np.array([lin(h) for h in('#f0a52c','#d9591f','#f4cc4a')])[np.arange(110)%3] if fo else lin('#fff0c0'); k=110
    for j,(t0,p,n,f) in enumerate(E):
        n=min(n,420-k); r=np.random.default_rng(50+j); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.7; v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.25,1,n)[:,None]*f; vi=1.1; ok=(e>0)&(e<vi); e=np.clip(e,0,vi); q=np.array(p)+v*(1-np.exp(-3.2*e))[:,None]/1.8+np.stack([0*e,0*e,-.25*e*e],1); q[:,2]=np.maximum(q[:,2],.02); P[k:k+n]=q; D[k:k+n]=np.where(ok,r.uniform(.03,.085,n)*np.clip(e*14,0,1)*np.clip((vi-e)/vi,0,1)**.7,0); k+=n
    colora(POLV,C); cubi(POLV,P,D)
def anello(c,av,raggio,spess=.05,n=30):
    f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,2*np.pi,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def anelli(i,L):
    ANELLI[i].hide_render=not L
    if L: a=np.concatenate([q[0] for q in L]); b=np.concatenate([q[1] for q in L]); cubi(ANELLI[i],np.concatenate([a,np.zeros((150-len(a),3))]),np.concatenate([b,np.zeros(150-len(b))]))
