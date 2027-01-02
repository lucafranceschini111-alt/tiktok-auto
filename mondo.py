import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from animali import *; from corpi import *; from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as wcv
FON=-4.0; FPS=30; J=json.load(open(QUI+'/tempi.json')); FINE=J[-1]['b']; NF=int(round(FINE*FPS))
U=lambda *a:(lambda v:v/np.linalg.norm(v))(np.array(a,float))
ls=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
def nodo(T,t,**k):
    n=T.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def acqua(T):
    """colore dell'acqua nella direzione di vista: chiaro verso la superficie, buio sotto"""
    g=nodo(T,'ShaderNodeNewGeometry'); s=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],s.inputs[0]); m=nodo(T,'ShaderNodeMapRange'); m.inputs[1].default_value=1; m.inputs[2].default_value=-1; T.links.new(s.outputs[2],m.inputs[0]); r=nodo(T,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    e[0].position=0; e[0].color=(*lin('#021a1c'),1); e[1].position=1; e[1].color=(*lin('#dcf7d8'),1)
    for p,c in((.32,'#04403f'),(.5,'#0d7473'),(.66,'#27a596'),(.82,'#79d6b4')): q=e.new(p); q.color=(*lin(c),1)
    T.links.new(m.outputs[0],r.inputs[0]); return r.outputs[0]
MAT=[]
def materiale(n,col=None,emis=0,rug=.5,nebbia=1.0,caust=1.0,spec=.35):
    m=bpy.data.materials.new(n); m.use_nodes=True; T=m.node_tree; L=T.links; b=T.nodes['Principled BSDF']; o=T.nodes['Material Output']; b.inputs['Roughness'].default_value=rug; b.inputs['Specular IOR Level'].default_value=spec
    if col is None: a=nodo(T,'ShaderNodeAttribute',attribute_name='col'); c=a.outputs['Color']
    else: a=nodo(T,'ShaderNodeRGB'); a.outputs[0].default_value=(*lin(col),1); c=a.outputs[0]
    lu=nodo(T,'ShaderNodeValue'); lu.outputs[0].default_value=0; lu.name='luce'
    if emis: L.new(c,b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emis; b.inputs['Base Color'].default_value=(0,0,0,1)
    else:
        g=nodo(T,'ShaderNodeNewGeometry'); s=nodo(T,'ShaderNodeSeparateXYZ'); L.new(g.outputs['Normal'],s.inputs[0]); sn=nodo(T,'ShaderNodeVectorMath',operation='SNAP'); sn.inputs[1].default_value=(.13,.13,.13); L.new(g.outputs['Position'],sn.inputs[0]); vo=nodo(T,'ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='F1'); vo.inputs['Scale'].default_value=1; ca=nodo(T,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); ca.name='caust'; ca.inputs[1].default_value=(1.15,1.15,0); L.new(sn.outputs[0],ca.inputs[0]); L.new(ca.outputs[0],vo.inputs['Vector'])
        p=nodo(T,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=3.2; L.new(vo.outputs['Distance'],p.inputs[0]); up=nodo(T,'ShaderNodeMapRange'); up.inputs[1].default_value=-.05; up.inputs[2].default_value=.8; L.new(s.outputs[2],up.inputs[0]); mu=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(p.outputs[0],mu.inputs[0]); mu.inputs[1].default_value=0; L.new(up.outputs[0],mu.inputs[1]); mu.inputs[2].default_value=0
        k=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(mu.outputs[0],k.inputs[0]); k.inputs[1].default_value=5.5*caust; k.inputs[2].default_value=.92; vm=nodo(T,'ShaderNodeVectorMath',operation='SCALE'); L.new(c,vm.inputs[0]); L.new(k.outputs[0],vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value=(*lin('#ffe27a'),1); L.new(lu.outputs[0],b.inputs['Emission Strength'])
    cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.inputs[1].default_value=-.047*nebbia; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); em=nodo(T,'ShaderNodeEmission'); L.new(acqua(T),em.inputs[0]); mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(em.outputs[0],mi.inputs[1]); L.new(b.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); MAT.append(m); return m
CFl=[len(f) for f in CF]; CFi=np.concatenate([np.array(f) for f in CF]); NL=len(CFi)
def rete(n,mat,nome):
    """maglia di n cubetti, coordinate da riempire a ogni fotogramma"""
    me=bpy.data.meshes.new(nome); me.vertices.add(n*24); me.loops.add(n*NL); me.polygons.add(n*len(CF)); me.loops.foreach_set('vertex_index',(CFi[None]+np.arange(n)[:,None]*24).ravel().astype(np.int32)); ls_=np.concatenate([[0],np.cumsum(CFl)[:-1]]); me.polygons.foreach_set('loop_start',(ls_[None]+np.arange(n)[:,None]*NL).ravel().astype(np.int32)); me.update(calc_edges=True); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(mat); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); return o
def colora(o,c): o.data.attributes['col'].data.foreach_set('color',np.repeat(np.c_[c,np.ones(len(c))],24,0).ravel().astype(np.float32))
def riempi(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def cubi(o,P,sc): sc=np.asarray(sc,float).reshape(-1,1,1) if np.ndim(sc) else sc; riempi(o,(P[:,None]+CV[None]*sc))
PAR={'dunk':dict(h=(1.52,-.17),piv=(.50,-.35),amp=.40,onda=1.10,rug=.38,spec=.5,ch=dict(naso=(0,0,-.05),bocca=(-.25,0,-.20),gola=(-.8,0,-.2),gmand=(-.5,0,-.45),fronte=(-.55,0,.55),testa=(-.9,0,.75),occhio=(-.84,-.6,.15),guancia=(-.9,-.6,-.1),dorso=(-2.0,0,.85),pancia=(-2.0,0,-.85),fianco=(-2.0,-.70,0),molle=(-4.1,0,.42),molleb=(-4.1,0,-.35),codina=(-4.9,0,.15),coda=(-6.6,0,1.3),centro=(-2.6,0,0)))}
class Animale:
    def __init__(s,f,tipo,n):
        s.P,c,s.parte,s.sz,L=f(); s.L=L*V; s.tipo=tipo; s.par=PAR[tipo]; s.P=s.P*V; s.P[:,0]+=s.L*.45; s.o=[]
        for k in range(n): m=materiale(f'{tipo}{k}',rug=s.par['rug'],spec=s.par['spec']); o=rete(len(s.P),m,f'{tipo}{k}'); colora(o,c); s.o.append(o)
        x0=s.L*.45; s.x0=x0; s.chiave={k:(x0+p[0],p[1],p[2]) for k,p in s.par['ch'].items()}
    def posa(s,k,loc,av,rollio=0,fase=0,amp=1,piega=0,piegav=0,bocca=0,ali=0,sc=1.,luce=0,codaf=0.,scrivi=True,testa=0.):
        """piega = curva di lato di tutto il corpo, codaf = frustata (curva forte solo nella meta' dietro), testa = la testa sola di lato"""
        n=81; S=np.linspace(-.80*s.L,.56*s.L,n); u=np.clip((.38*s.L-S)/(.95*s.L),0,1.15); env=.10+.9*u**1.9; kk=2*np.pi/(s.L*s.par['onda']); d=amp*s.par['amp']*env*np.sin(kk*S+fase); a1=np.arctan(np.gradient(d,S)); w_=np.clip((-S)/(.55*s.L),0,1.3); h_=np.clip((S-.12*s.L)/(.33*s.L),0,1); th=piega*S/s.L+a1-codaf*w_**1.3*1.6+testa*h_; ph=piegav*S/s.L
        T=np.stack([np.cos(ph)*np.cos(th),np.cos(ph)*np.sin(th),np.sin(ph)],1); N=np.stack([-np.sin(th),np.cos(th),0*th],1); B=np.cross(T,N); C=np.zeros((n,3)); C[1:]=np.cumsum((T[1:]+T[:-1])/2*np.diff(S)[:,None],0); i0=np.argmin(abs(S)); C-=C[i0]; C[:,1]+=d[i0]; h=np.array([s.x0-s.par['h'][0],0,s.par['h'][1]]); py,pz=s.par['piv']
        def tutto(c,off):
            c=c.copy(); off=off.copy(); m=s_parte==1
            if m.any() and bocca:
                ca,sa=math.cos(bocca),math.sin(bocca); q=c[m]-h; c[m]=np.stack([q[:,0]*ca+q[:,2]*sa,q[:,1],-q[:,0]*sa+q[:,2]*ca],1)+h; q=off[m]; off[m]=np.stack([q[...,0]*ca+q[...,2]*sa,q[...,1],-q[...,0]*sa+q[...,2]*ca],-1)
            for pp,sg in((2,1),(3,-1)):
                m=s_parte==pp; al_=ali[0 if pp==2 else 1] if isinstance(ali,(tuple,list)) else ali
                if m.any() and al_:
                    r=np.array([0,sg*py,pz]); ca,sa=math.cos(al_*sg),math.sin(al_*sg); q=c[m]-r; q[:,0]=c[m][:,0]; c[m]=np.stack([q[:,0],q[:,1]*ca-q[:,2]*sa+r[1],q[:,1]*sa+q[:,2]*ca+r[2]],1); q=off[m]; off[m]=np.stack([q[...,0],q[...,1]*ca-q[...,2]*sa,q[...,1]*sa+q[...,2]*ca],-1)
            x=c[:,0]; I=lambda M:np.stack([np.interp(x,S,M[:,j]) for j in range(3)],1); Cc,Tt,Nn,Bb=I(C),I(T),I(N),I(B)
            return Cc[:,None]+off[...,0:1]*Tt[:,None]+(c[:,None,1:2]+off[...,1:2])*Nn[:,None]+(c[:,None,2:3]+off[...,2:3])*Bb[:,None]
        f=U(*av); su=np.array([0,0,1.]) if abs(f[2])<.97 else np.array([1.,0,0]); l=np.cross(su,f); l/=np.linalg.norm(l); w=np.cross(f,l); cr,sr=math.cos(rollio),math.sin(rollio); l2=l*cr+w*sr; w2=w*cr-l*sr; M=np.stack([f,l2,w2],1)*sc; loc=np.array(loc,float)
        if scrivi:
            o=s.o[k]; o.hide_render=False; o.active_material.node_tree.nodes['luce'].outputs[0].default_value=luce; s_parte=s.parte; v=tutto(s.P,CV[None]*V*s.sz[:,None,None]); riempi(o,v.reshape(-1,3)@M.T+loc)
        K_=np.array(list(s.chiave.values())); nm=list(s.chiave); s_parte=np.array([1 if q=='gmand' else 2 if q=='pinnas' else 3 if q=='pinnad' else 0 for q in nm]); q=tutto(K_,np.zeros((len(K_),1,3)))[:,0]@M.T+loc
        def mappa(p,parte=0):
            nonlocal s_parte
            p=np.asarray(p,float); f_=p.reshape(-1,3); s_parte=np.full(len(f_),parte); return (tutto(f_,np.zeros((len(f_),1,3)))[:,0]@M.T+loc).reshape(p.shape)
        s.mappa=mappa; s.M=M/sc; return dict(zip(nm,q))
    def aggancia(s,k,chi,punto,av,**kw):
        """mette l'animale in modo che il suo punto 'chi' finisca esattamente su 'punto'"""
        q=s.posa(k,(0,0,0),av,scrivi=False,**kw)[chi]; return s.posa(k,np.array(punto,float)-q,av,**kw)
class Scorpione:
    """corpo a segmenti che si piega su e giu', chele con braccio e dito mobile, zampe e remi"""
    def __init__(s):
        P,c,s.parte,v,pe=scorpione(); s.x0=2.1; s.P=P*.1; s.P[:,0]+=s.x0; s.v=v*.1; s.per={k:np.array([s.x0-p[0]*.1,p[1]*.1,p[2]*.1]) for k,p in pe.items()}; s.L=LS*.1; s.o=rete(len(P),materiale('scor',rug=.32,spec=.6),'scor'); colora(s.o,c)
        q=lambda i,y,z:(s.x0-i*.1,y*.1,z*.1); s.chiave=dict(naso=(q(0,0,0),0),dorso=(q(16,0,3.3),0),centro=(q(16,0,0),0),ventre=(q(16,0,-2),0),testa=(q(6,0,3),0),coda=(q(45,0,0),0),codina=(q(36,0,0),0),presas=(q(-15.5,3.9,.1),1),presad=(q(-15.5,-3.9,.1),2),puntas=(q(-21.5,4.4,.1),1),puntad=(q(-21.5,-4.4,.1),2),remos=(q(16,20,0),11),remod=(q(16,-20,0),12),latod=(q(16,-7.5,0),0),latos=(q(16,7.5,0),0))
    def posa(s,loc,av,rollio=0,fase=0,amp=1,piega=0,piegav=0,codav=0.,codal=0.,apri=.2,chela=.25,alza=0.,lungo=0.,remi=1.,zampe=1.,sc=1.,luce=0,scrivi=True):
        """apri=(sin,des) braccia in fuori, chela=(sin,des) dita aperte, codav = coda su, codal = coda di lato, lungo = braccia tese in avanti"""
        due=lambda x:x if isinstance(x,(tuple,list)) else (x,x); apri,chela,alza=due(apri),due(chela),due(alza)
        n=81; S=np.linspace(s.x0-5.2,s.x0+.6,n); dietro=np.clip((s.x0-1.0-S)/3.6,0,1.1); th=piega*(S-.5)/s.L-codal*dietro**1.3; d=amp*.16*dietro**1.5*np.sin(2*np.pi*S/3.6+fase); ph=piegav*(S-.5)/s.L+np.arctan(np.gradient(d,S))-codav*dietro**1.4
        T=np.stack([np.cos(ph)*np.cos(th),np.cos(ph)*np.sin(th),np.sin(ph)],1); N=np.stack([-np.sin(th),np.cos(th),0*th],1); B=np.cross(T,N); C=np.zeros((n,3)); C[1:]=np.cumsum((T[1:]+T[:-1])/2*np.diff(S)[:,None],0); C-=C[np.argmin(abs(S-.5))]
        I=lambda M,x:np.stack([np.interp(x,S,M[:,j]) for j in range(3)],-1); Rz=lambda a:np.array([[math.cos(a),-math.sin(a),0],[math.sin(a),math.cos(a),0],[0,0,1.]]); Ry=lambda a:np.array([[math.cos(a),0,math.sin(a)],[0,1.,0],[-math.sin(a),0,math.cos(a)]]); Rx=lambda a:np.array([[1.,0,0],[0,math.cos(a),-math.sin(a)],[0,math.sin(a),math.cos(a)]])
        LI={}
        for o,sg in((0,1),(1,-1)):
            LI[1+o]=(1+o,Rz(sg*(apri[o]-.10))@Ry(-alza[o]),None); LI[3+o]=(1+o,LI[1+o][1],Rz(-sg*(chela[o]-.10)))
            for j in range(3): LI[5+2*j+o]=(5+2*j+o,Rz(sg*zampe*.30*math.sin(fase*1.3+j*2.1+o*math.pi))@Rx(sg*zampe*.16*math.cos(fase*1.3+j*2.1+o*math.pi)),None)
            LI[11+o]=(11+o,Rz(sg*remi*.55*math.sin(fase))@Rx(sg*remi*.40*math.cos(fase)),None)
        f=U(*av); su=np.array([0,0,1.]) if abs(f[2])<.97 else np.array([1.,0,0]); l=np.cross(su,f); l/=np.linalg.norm(l); w=np.cross(f,l); cr,sr=math.cos(rollio),math.sin(rollio); M=np.stack([f,l*cr+w*sr,w*cr-l*sr],1)*sc; loc=np.array(loc,float)
        def tutto(c,off,parte):
            out=np.zeros((len(c),)+off.shape[1:]); m=parte==0
            if m.any(): x=c[m][:,0]; Cc,Tt,Nn,Bb=I(C,x),I(T,x),I(N,x),I(B,x); q=off[m]; out[m]=Cc[:,None]+q[...,0:1]*Tt[:,None]+(c[m][:,None,1:2]+q[...,1:2])*Nn[:,None]+(c[m][:,None,2:3]+q[...,2:3])*Bb[:,None]
            for k,(pr,R,Rf) in LI.items():
                m=parte==k
                if not m.any(): continue
                p=s.per[pr]; q=c[m][:,None]+off[m]
                if Rf is not None: q=(q-s.per[k])@Rf.T+s.per[k]
                q=(q-p)@R.T
                if k<5: q=q+np.array([lungo,0,0])*.1
                F=np.stack([I(T,p[0]),I(N,p[0]),I(B,p[0])],1); out[m]=(q+np.array([0,p[1],p[2]]))@F.T+I(C,p[0])
            return out
        if scrivi: s.o.hide_render=False; s.o.active_material.node_tree.nodes['luce'].outputs[0].default_value=luce; riempi(s.o,tutto(s.P,CV[None]*s.v[:,None,None],s.parte).reshape(-1,3)@M.T+loc)
        K_=np.array([v[0] for v in s.chiave.values()]); pa=np.array([v[1] for v in s.chiave.values()]); q=tutto(K_,np.zeros((len(K_),1,3)),pa)[:,0]@M.T+loc; s.M=M/sc; return dict(zip(s.chiave,q))
    def aggancia(s,chi,punto,av,**kw):
        """chi: nome di un punto, oppure piu' nomi (si usa il punto medio)"""
        q=s.posa((0,0,0),av,**{**kw,'scrivi':False}); q=q[chi] if isinstance(chi,str) else np.mean([q[c] for c in chi],0); return s.posa(np.array(punto,float)-q,av,**kw)
def tabella(P,C,D,nome,mat):
    o=rete(len(P),mat,nome); colora(o,np.clip(np.asarray(C),0,1)); cubi(o,np.asarray(P,float),np.asarray(D,float)); return o
class Cosa:
    """oggetto fermo a cubetti che si puo' girare e spostare"""
    def __init__(s,P,C,v,nome,**k): s.P,s.v=P,v; s.o=rete(len(P),materiale(nome,**k),nome); colora(s.o,C)
    def posa(s,p,yaw=0.,giu=0.,rol=0.,sc=1.):
        s.o.hide_render=False; c,q=math.cos(yaw),math.sin(yaw); a,b=math.cos(giu),math.sin(giu); e,f=math.cos(rol),math.sin(rol); M=np.array([[c,-q,0],[q,c,0],[0,0,1]])@np.array([[a,0,b],[0,1,0],[-b,0,a]])@np.array([[1,0,0],[0,e,-f],[0,f,e]]); p=np.array(p,float); riempi(s.o,((s.P[:,None]+CV[None]*s.v*1.02)*sc).reshape(-1,3)@M.T+p); return lambda x:M@(np.array(x,float)*sc)+p
def prepara(w=1080,h=1920,camp=16,fili=4):
    global S_,dunk_,scor,SABB,SCHE,NEVE,BOLLE,PESCI,ANELLI,CAM,rng0,Pp,Pc,FONDO,SUP
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear()
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; bg=T.nodes['Background']; T.links.new(acqua(T),bg.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); mr=nodo(T,'ShaderNodeMapRange'); mr.inputs[3].default_value=1.75; mr.inputs[4].default_value=1.0; T.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); T.links.new(mr.outputs[0],bg.inputs[1])
    # il fondale visto dal mondo ha la direzione opposta
    for nome,e,col,rot,ang in(('sole',4.6,'#fff6dc',(.32,-.28,0),.03),('riemp',.9,'#8fe0f0',(1.25,0,-.5),.6)):
        l=bpy.data.lights.new(nome,'SUN'); l.energy=e; l.color=lin(col); l.angle=ang; o=bpy.data.objects.new(nome,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=300; c.dof.use_dof=True; c.dof.aperture_fstop=1.1
    dunk_=Animale(dunk,'dunk',1); scor=Scorpione()
    rng0=np.random.default_rng(1); NEVE=rete(420,materiale('neve','#d9f4f2',emis=.55,nebbia=1.6),'neve'); BOLLE=rete(260,materiale('bolle','#dffbff',emis=.8,nebbia=1.),'bolle'); ANELLI=[rete(150,materiale(f'an{i}',c_,emis=2.2,nebbia=.3),f'an{i}') for i,c_ in enumerate(('#7ff6ff','#ffe14a'))]
    Pp,Pc=pescetto(); PESCI=rete(len(Pp)*46,materiale('pesci',rug=.4),'pesci'); colora(PESCI,np.tile(Pc,(46,1))*np.repeat(np.random.default_rng(2).uniform(.7,1.2,46),len(Pp))[:,None])
    # fondale: sabbia a blocchi, rocce e coralli
    r=np.random.default_rng(4); c_=.30; g=np.arange(-52,52); X,Y=np.meshgrid(g,g,indexing='ij'); H=(rumore(X*.09,Y*.09,0)*5.5+rumore(X*.3,Y*.3,5)*1.6); pi=np.clip((np.hypot(X*c_,Y*c_)-3.2)/3.5,0,1); H=H*pi+1.6*(1-pi); Hq=np.round(H/ .8)*.8*c_; P=np.stack([X*c_,Y*c_,Hq+FON],-1).reshape(-1,3); q=r.uniform(.82,1.08,len(P))[:,None]; C=(lin('#4f5a48')*(1-np.clip(H.ravel()/9,0,1))[:,None]+lin('#9c9872')*np.clip(H.ravel()/9,0,1)[:,None])*q; Ps=[P,P-[0,0,c_]]; Cs=[C,C*.7]
    for k in range(34):
        x,y=r.uniform(-13,13),r.uniform(3.6,15) if k%4 else r.uniform(-3,3); x=x if k%4 else math.copysign(r.uniform(5,11),x); z=np.interp(0,[0],[0])+Hq[int(np.clip(x/c_+52,0,103)),int(np.clip(y/c_+52,0,103))]+FON; tipo=k%3
        if tipo==0:
            R=r.uniform(.6,1.5); a=np.stack(np.meshgrid(*[np.arange(-6,7)*.24]*3,indexing='ij'),-1).reshape(-1,3); m=np.linalg.norm(a*[1,1,1.35],axis=1)<R*(.8+.4*rumore(a[:,0]*2+k,a[:,1]*2,a[:,2]*2)); m&=np.linalg.norm(a,axis=1)>R*.55; a=a[m]; Ps.append(a+[x,y,z]); Cs.append((lin('#4d5a5e')*r.uniform(.7,1.2,len(a))[:,None])+np.clip(a[:,2:3],0,1)*lin('#4f7d55')*.6)
        else:
            col=lin(['#e4576b','#f08a3c','#a861c9','#e9c93e','#3fb7a4'][k%5]); q=[]
            for ramo in range(9):
                p=np.array([x,y,z]); d=np.array([*r.normal(0,.45,2),1.]); 
                for i in range(int(r.integers(7,17))): p=p+d/np.linalg.norm(d)*.13; d[:2]+=r.normal(0,.18,2); q.append(p.copy())
            q=np.array(q); q=np.round(q/.13)*.13; Ps.append(q); Cs.append(col*r.uniform(.75,1.15,len(q))[:,None])
    DD=[c_,c_]+[.24 if k%3==0 else .13 for k in range(34)]; alt=lambda x,y:Hq[int(np.clip(round(x/c_)+52,0,103)),int(np.clip(round(y/c_)+52,0,103))]+FON+c_/2
    for k,(x,y,g) in enumerate(((-2.4,-1.9,.5),(2.6,-2.7,2.4),(.6,-3.5,1.1),(-3.3,1.0,3.9),(3.5,.6,5.2),(-1.2,2.6,.2))):
        a=np.stack(np.meshgrid(np.arange(-7,8),np.arange(-4,5),np.arange(0,4),indexing='ij'),-1).reshape(-1,3)*.07; e=(a[:,0]/.50)**2+(a[:,1]/.29)**2+(a[:,2]/.24)**2; m=(e<1)&(e>.45); a=a[m]; cc=np.where(((np.round(a[:,0]/.07)%2==0)&(a[:,0]<.22))[:,None],lin('#3a2c4a'),lin('#8f6fb0')); cc[abs(a[:,1])<.05]=lin('#c9a6e0'); q=np.stack([a[:,0]*math.cos(g)-a[:,1]*math.sin(g)+x,a[:,0]*math.sin(g)+a[:,1]*math.cos(g)+y,a[:,2]+alt(x,y)],1); Ps.append(q); Cs.append(cc*r.uniform(.8,1.15,len(q))[:,None]); DD.append(.07)
    for k in range(46): x,y=r.uniform(-7,7),r.uniform(-5,7); g=r.uniform(.07,.16); Ps.append(np.array([[x,y,alt(x,y)+g*.3],[x+g*.9,y+.3*g,alt(x+g,y)+g*.2]])); Cs.append(np.tile(lin(['#6d7a70','#b9a882','#55605c'][k%3]),(2,1))*r.uniform(.7,1.1,(2,1))); DD.append(g)
    tot=np.concatenate(Ps); dim=np.concatenate([np.full(len(p),d) for p,d in zip(Ps,DD)]); FONDO=rete(len(tot),materiale('fondo',rug=.85,caust=.50,spec=.1),'fondo'); colora(FONDO,np.concatenate(Cs)); cubi(FONDO,tot,dim)
    SCHE=rete(200,materiale('schegge',rug=.6),'schegge'); q=np.random.default_rng(3).random(200)[:,None]; colora(SCHE,np.where(q<.4,lin('#c98a3e'),np.where(q<.75,lin('#e2502f'),lin('#ffe0a8'))))
    SABB=rete(420,materiale('sabb',rug=.9,spec=.1),'sabb'); colora(SABB,lin('#d8cc9c')*np.random.default_rng(5).uniform(.7,1.1,(420,1)))
    # superficie vista da sotto
    me=bpy.data.meshes.new('sup'); me.from_pydata([(-150,-150,0),(150,-150,0),(150,150,0),(-150,150,0)],[],[(3,2,1,0)]); SUP=bpy.data.objects.new('sup',me); s.collection.objects.link(SUP); SUP.location.z=9.5; m=bpy.data.materials.new('sup'); m.use_nodes=True; T=m.node_tree; L=T.links; o=T.nodes['Material Output']; ge=nodo(T,'ShaderNodeNewGeometry'); sn=nodo(T,'ShaderNodeVectorMath',operation='SNAP'); sn.inputs[1].default_value=(.35,.35,9); L.new(ge.outputs['Position'],sn.inputs[0]); vo=nodo(T,'ShaderNodeTexVoronoi',voronoi_dimensions='3D',feature='F1'); vo.inputs['Scale'].default_value=1; ca=nodo(T,'ShaderNodeVectorMath',operation='MULTIPLY_ADD'); ca.name='caust'; ca.inputs[1].default_value=(.42,.42,0); L.new(sn.outputs[0],ca.inputs[0]); L.new(ca.outputs[0],vo.inputs['Vector']); p=nodo(T,'ShaderNodeMath',operation='POWER'); p.inputs[1].default_value=3; L.new(vo.outputs['Distance'],p.inputs[0]); ra=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(p.outputs[0],ra.inputs[0]); ra.inputs[1].default_value=3.6; ra.inputs[2].default_value=.42; em=nodo(T,'ShaderNodeEmission'); em.inputs[0].default_value=(*lin('#a6ecd0'),1); L.new(ra.outputs[0],em.inputs[1]); cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.inputs[1].default_value=-.045; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); e2=nodo(T,'ShaderNodeEmission'); L.new(acqua(T),e2.inputs[0]); mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(e2.outputs[0],mi.inputs[1]); L.new(em.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); me.materials.append(m); MAT.append(m)
    SUP.visible_shadow=False; SUP.visible_diffuse=False; SUP.visible_glossy=False
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=2; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def nascondi():
    for o in dunk_.o+[scor.o,PESCI,BOLLE,SCHE,SABB,SUP]+ANELLI: o.hide_render=True
def schegge(E,t):
    """E: (istante, punto, quante, forza): pezzetti di pelle, niente sangue"""
    P=np.zeros((200,3)); D=np.zeros(200); k=0
    for j,(t0,p,n,f) in enumerate(E):
        r=np.random.default_rng(70+j); n=min(n,200-k); e=t-t0-r.uniform(0,.1,n); v=r.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.3,1,n)[:,None]*f; ok=(e>0)&(e<1.5); e=np.clip(e,0,1.5); P[k:k+n]=np.array(p)+v*(1-np.exp(-2.6*e))[:,None]/2+[0,0,1]*(-.12*e*e)[:,None]; D[k:k+n]=np.where(ok,r.uniform(.04,.095,n)*np.clip((1.5-e)*2,0,1),0); k+=n
    SCHE.hide_render=not k; cubi(SCHE,P,D)
def sabbia(E,t):
    """E: (istante, punto, quante, forza, verso): nuvola di sabbia che si alza e resta sospesa"""
    P=np.zeros((420,3)); D=np.zeros(420); k=0
    for j,(t0,p,n,f,ver) in enumerate(E):
        r=np.random.default_rng(90+j); n=min(n,420-k); e=t-t0-r.uniform(0,.12,n); v=r.normal(0,1,(n,3)); v[:,2]=abs(v[:,2])*.75; v/=np.linalg.norm(v,axis=1)[:,None]; v=v*r.uniform(.25,1,n)[:,None]*f+np.array(ver); ok=(e>0)&(e<2.6); e=np.clip(e,0,2.6); P[k:k+n]=np.array(p)+v*(1-np.exp(-2.4*e))[:,None]/2+[0,0,1]*(.10*e-.07*e*e)[:,None]; D[k:k+n]=np.where(ok,r.uniform(.05,.15,n)*np.clip(e*14,0,1)*np.clip((2.6-e)*1.1,0,1),0); k+=n
    SABB.hide_render=not k; cubi(SABB,P,D)
def risucchio(t,bocca,av,forza):
    """particelle che corrono dentro la bocca: forza 0..1"""
    r=np.random.default_rng(33); n=260; f=U(*av); ph=(r.random(n)+t*r.uniform(1.3,2.1,n))%1.; R=r.uniform(1.6,3.6,n); a=r.uniform(-1,1,n)*.95; b=r.uniform(0,2*np.pi,n); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); d=np.cos(a)[:,None]*f+np.sin(a)[:,None]*(np.cos(b)[:,None]*l+np.sin(b)[:,None]*w); BOLLE.hide_render=forza<=0; q=1-ph**2; cubi(BOLLE,np.array(bocca)+d*(R*q)[:,None],forza*r.uniform(.035,.10,n)*np.clip(ph*5,0,1)*np.clip(q*6,0,1))
def camera(da,a,ang=36,fuoco=None,scossa=0,t=0,roll=0,f=1.1,luce=.9):
    da,a=np.array(da,float),np.array(a,float); mano=np.array([math.sin(t*1.3)*.05+math.sin(t*2.9)*.02,math.sin(t*1.1+1)*.05,math.sin(t*1.7+2)*.05]); da=da+mano; a=a+mano*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); L_=bpy.data.objects['riemp']; L_.data.energy=luce; L_.data.color=(1,.97,.93) if luce!=.9 else lin('#8fe0f0'); L_.rotation_euler=CAM.rotation_euler if luce!=.9 else (1.25,0,-.5); CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=fuoco or float(np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.12
def neve(c,t,corr=(0,0,0)):
    r=np.random.default_rng(1); D=np.array([9.,14,14]); p=r.uniform(0,1,(420,3))*D+np.array([.12*t,.05*t,-.10*t])+.06*np.sin(t*.8+r.uniform(0,6,(420,3))); c=np.array(c,float); p=(p-c+D/2)%D-D/2+c; d=np.linalg.norm(p-np.array(CAM.location),axis=1); cubi(NEVE,p,np.where(d<1.6,0,r.uniform(.012,.04,420)))
def bolle(E,t):
    """E: lista di (istante, punto, quante, forza)"""
    P=np.zeros((260,3)); D=np.zeros(260); k=0
    for j,(t0,p,n,f) in enumerate(E):
        r=np.random.default_rng(50+j); n=min(n,260-k); e=t-t0-r.uniform(0,.25 if f>1 else 1.2,n); v=r.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.3,1,n)[:,None]*f; ok=(e>0)&(e<3.2); e=np.clip(e,0,9)
        P[k:k+n]=np.array(p)+v*(1-np.exp(-3*e))[:,None]/1.6+np.stack([.08*np.sin(e*5+v[:,0]*9),.08*np.cos(e*4+v[:,1]*9),e*1.1+.2*e*e],1); D[k:k+n]=np.where(ok,r.uniform(.03,.13,n)*np.clip(e*8,0,1)*np.clip((3.2-e)*2,0,1),0); k+=n
    BOLLE.hide_render=not k; cubi(BOLLE,P,D)
def anello(i,c,av,raggio,spess=.07,n=150,arco=2*np.pi):
    o=ANELLI[i]; o.hide_render=False; f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); a=np.linspace(0,arco,n,endpoint=False); return np.array(c)+raggio*(np.cos(a)[:,None]*l+np.sin(a)[:,None]*w),np.full(n,spess)
def pesci(t,c,av=(1,0,0),largo=(2.2,1.6,1.3),vel=1.2,paura=None):
    PESCI.hide_render=False; r=np.random.default_rng(8); q=r.normal(0,.5,(46,3))*np.array(largo); f=U(*av); l=np.cross([0,0,1.],f); l/=np.linalg.norm(l); w=np.cross(f,l); M=np.stack([f,l,w],1); o=[]
    for i in range(46):
        p=np.array(c)+M@(q[i]+.12*np.sin(t*2+i))+f*vel*t; a=.25*np.sin(t*9+i*1.7); g=.075*r.uniform(.8,1.2); P=Pp.copy()*g; P[:,1]+=np.where(P[:,0]<0,-P[:,0]*a*1.6,0); 
        if paura is not None: d=p-np.array(paura); n_=np.linalg.norm(d); p=p+d/n_*np.clip(3.2-n_,0,3)
        o.append(P@M.T+p)
    v=np.concatenate(o); k=np.repeat([.075]*46,len(Pp)); cubi(PESCI,v,k)
def tempo(t):
    for m in MAT:
        n=m.node_tree.nodes.get('caust')
        if n: n.inputs[2].default_value=(0,0,t*.55)
