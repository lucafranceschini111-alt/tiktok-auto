import bpy,sys,os,json,math; QUI=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,QUI); from animali import *; import abissi; from abissi import *; from mathutils import Vector,Matrix
from bpy_extras.object_utils import world_to_camera_view as wcv
FPS=30; J=json.load(open(QUI+'/tempi.json')); FINE=J[-1]['b']; NF=int(round(FINE*FPS))
U=lambda *a:(lambda v:v/np.linalg.norm(v))(np.array(a,float))
ls=lambda x,a,b:(lambda t:t*t*(3-2*t))(min(1,max(0,(x-a)/(b-a)))); mix=lambda a,b,k:a+(b-a)*k
def nodo(T,t,**k):
    n=T.nodes.new(t)
    for q,v in k.items(): setattr(n,q,v)
    return n
def acqua(T):
    """colore dell'acqua nella direzione di vista: chiaro verso la superficie, buio sotto"""
    g=nodo(T,'ShaderNodeNewGeometry'); s=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(g.outputs['Incoming'],s.inputs[0]); m=nodo(T,'ShaderNodeMapRange'); m.inputs[1].default_value=1; m.inputs[2].default_value=-1; T.links.new(s.outputs[2],m.inputs[0]); r=nodo(T,'ShaderNodeValToRGB'); e=r.color_ramp.elements
    r.name='acqua'; e[0].position=0; e[0].color=(*lin('#020a1c'),1); e[1].position=1; e[1].color=(*lin('#4fc3e0'),1)
    for p,c in((.32,'#041a3c'),(.5,'#0a3f73'),(.66,'#0f6397'),(.82,'#1f8fbd')): q=e.new(p); q.color=(*lin(c),1)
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
        k=nodo(T,'ShaderNodeMath',operation='MULTIPLY_ADD'); L.new(mu.outputs[0],k.inputs[0]); k.inputs[1].default_value=0; k.inputs[2].default_value=1.; vm=nodo(T,'ShaderNodeVectorMath',operation='SCALE'); L.new(c,vm.inputs[0]); L.new(k.outputs[0],vm.inputs['Scale']); L.new(vm.outputs[0],b.inputs['Base Color'])
        b.inputs['Emission Color'].default_value=(*lin('#ffe27a'),1); L.new(lu.outputs[0],b.inputs['Emission Strength'])
    cd=nodo(T,'ShaderNodeCameraData'); e=nodo(T,'ShaderNodeMath',operation='MULTIPLY'); e.inputs[1].default_value=-.034*nebbia; L.new(cd.outputs['View Distance'],e.inputs[0]); x=nodo(T,'ShaderNodeMath',operation='EXPONENT'); L.new(e.outputs[0],x.inputs[0]); em=nodo(T,'ShaderNodeEmission'); em.name='neb'; L.new(acqua(T),em.inputs[0]); mi=nodo(T,'ShaderNodeMixShader'); L.new(x.outputs[0],mi.inputs[0]); L.new(em.outputs[0],mi.inputs[1]); L.new(b.outputs[0],mi.inputs[2]); L.new(mi.outputs[0],o.inputs[0]); MAT.append(m); return m
CFl=[len(f) for f in CF]; CFi=np.concatenate([np.array(f) for f in CF]); NL=len(CFi)
def rete(n,mat,nome):
    """maglia di n cubetti, coordinate da riempire a ogni fotogramma"""
    me=bpy.data.meshes.new(nome); me.vertices.add(n*24); me.loops.add(n*NL); me.polygons.add(n*len(CF)); me.loops.foreach_set('vertex_index',(CFi[None]+np.arange(n)[:,None]*24).ravel().astype(np.int32)); ls_=np.concatenate([[0],np.cumsum(CFl)[:-1]]); me.polygons.foreach_set('loop_start',(ls_[None]+np.arange(n)[:,None]*NL).ravel().astype(np.int32)); me.update(calc_edges=True); me.attributes.new('col','FLOAT_COLOR','POINT'); me.materials.append(mat); o=bpy.data.objects.new(nome,me); bpy.context.scene.collection.objects.link(o); return o
def colora(o,c): o.data.attributes['col'].data.foreach_set('color',np.repeat(np.c_[c,np.ones(len(c))],24,0).ravel().astype(np.float32))
def riempi(o,v): o.data.vertices.foreach_set('co',np.asarray(v,np.float32).ravel()); o.data.update()
def cubi(o,P,sc): sc=np.asarray(sc,float).reshape(-1,1,1) if np.ndim(sc) else sc; riempi(o,(P[:,None]+CV[None]*sc))
class Animale:
    def __init__(s,f,tipo,n):
        s.P,c,s.parte,s.sz,L=f(); s.L=L*V; s.tipo=tipo; s.P=s.P*V; s.P[:,0]+=s.L*.45; s.o=[]
        for k in range(n): m=materiale(f'{tipo}{k}',rug=.48,spec=.45); o=rete(len(s.P),m,f'{tipo}{k}'); colora(o,c); s.o.append(o)
        x0=s.L*.45; s.chiave=dict(naso=(x0,0,.15),fronte=(x0-.6,0,.95),sotto=(x0-1.4,0,ZT),mand=(x0-1.2,0,ZT-.10),mandp=(x0-.55,0,ZT-.12),occhio=(x0-2.86,-.56,ZT+.17),occhio2=(x0-2.86,.56,ZT+.17),testa=(x0-1.6,0,.5),dorso=(0,0,.8),coda=(x0-8.45,0,.09),centro=(0,0,0))
    def posa(s,k,loc,av,rollio=0,fase=0,amp=1,piega=0,piegav=0,bocca=0,ali=0,sc=1.,luce=0):
        o=s.o[k]; o.hide_render=False; o.active_material.node_tree.nodes['luce'].outputs[0].default_value=luce
        n=81; S=np.linspace(-.72*s.L,.56*s.L,n); u=np.clip(((.10 if s.tipo=='capo' else .38)*s.L-S)/((.72 if s.tipo=='capo' else .95)*s.L),0,1.15); env=(.03 if s.tipo=='capo' else .10)+.9*u**1.9; kk=2*np.pi/(s.L*(1.05 if s.tipo=='squalo' else 1.45)); A=amp*(.42 if s.tipo=='squalo' else .55); d=A*env*np.sin(kk*S+fase); a1=np.arctan(np.gradient(d,S)); th=piega*S/s.L; ph=piegav*S/s.L
        if s.tipo=='squalo': th=th+a1
        else: ph=ph+a1
        T=np.stack([np.cos(ph)*np.cos(th),np.cos(ph)*np.sin(th),np.sin(ph)],1); N=np.stack([-np.sin(th),np.cos(th),0*th],1); B=np.cross(T,N); C=np.zeros((n,3)); C[1:]=np.cumsum((T[1:]+T[:-1])/2*np.diff(S)[:,None],0); i0=np.argmin(abs(S)); C-=C[i0]; C[:,1 if s.tipo=='squalo' else 2]+=d[i0]
        def tutto(c,off):
            c=c.copy(); off=off.copy(); h=np.array([s.L*.45-CERN,0,ZT-.06]); m=s_parte==1
            if m.any() and bocca:
                ca,sa=math.cos(bocca),math.sin(bocca); q=c[m]-h; c[m]=np.stack([q[:,0]*ca+q[:,2]*sa,q[:,1],-q[:,0]*sa+q[:,2]*ca],1)+h; q=off[m]; off[m]=np.stack([q[...,0]*ca+q[...,2]*sa,q[...,1],-q[...,0]*sa+q[...,2]*ca],-1)
            for pp,sg in((2,1),(3,-1)):
                m=s_parte==pp
                if m.any() and ali:
                    r=np.array([0,sg*.50,-.46]); ca,sa=math.cos(ali*sg),math.sin(ali*sg); q=c[m]-r; q[:,0]=c[m][:,0]; c[m]=np.stack([q[:,0],q[:,1]*ca-q[:,2]*sa+r[1],q[:,1]*sa+q[:,2]*ca+r[2]],1); q=off[m]; off[m]=np.stack([q[...,0],q[...,1]*ca-q[...,2]*sa,q[...,1]*sa+q[...,2]*ca],-1)
            x=c[:,0]; I=lambda M:np.stack([np.interp(x,S,M[:,j]) for j in range(3)],1); Cc,Tt,Nn,Bb=I(C),I(T),I(N),I(B)
            return Cc[:,None]+off[...,0:1]*Tt[:,None]+(c[:,None,1:2]+off[...,1:2])*Nn[:,None]+(c[:,None,2:3]+off[...,2:3])*Bb[:,None]
        f=U(*av); su=np.array([0,0,1.]) if abs(f[2])<.97 else np.array([1.,0,0]); l=np.cross(su,f); l/=np.linalg.norm(l); w=np.cross(f,l); cr,sr=math.cos(rollio),math.sin(rollio); l2=l*cr+w*sr; w2=w*cr-l*sr; M=np.stack([f,l2,w2],1)*sc
        s_parte=s.parte; v=tutto(s.P,CV[None]*V*s.sz[:,None,None]); riempi(o,v.reshape(-1,3)@M.T+np.array(loc,float))
        K_=np.array(list(s.chiave.values())); s_parte=np.where(np.char.startswith(np.array(list(s.chiave)),'mand'),1,0); q=tutto(K_,np.zeros((len(K_),1,3)))[:,0]@M.T+np.array(loc,float)
        def mappa(p,mand=0):
            nonlocal s_parte
            p=np.asarray(p,float); f_=p.reshape(-1,3); s_parte=np.full(len(f_),mand); return (tutto(f_,np.zeros((len(f_),1,3)))[:,0]@M.T+np.array(loc,float)).reshape(p.shape)
        s.mappa=mappa; s.M=M/sc; return dict(zip(s.chiave,q))
class Calamaro:
    def __init__(s,n=1):
        s.f=Forma_(); s.o=[]
        for k in range(n): o=rete(s.f.tot,materiale(f'cal{k}',rug=.34,spec=.6),f'cal{k}'); colora(o,s.f.col); s.o.append(o)
    def posa(s,k,loc,av,rollio=0.,t=0.,sc=1.,luce=0.,presa=None,kp=0.,puls=1.,pinne=1.,guarda=(0.,0.),**br):
        """loc = punto tra testa e mantello; av = verso delle braccia; presa=(C,N) linee nel mondo, kp quanto (0-1 o per braccio)"""
        f=s.f; o=s.o[k]; o.hide_render=False; o.active_material.node_tree.nodes['luce'].outputs[0].default_value=luce; M=base(av,rollio)*sc; loc=np.array(loc,float); P=f.P.copy(); g=1+.055*puls*math.sin(t*4.2); m=(f.F<2)&(P[:,0]<.02); P[m,1]*=np.where(f.F[m]==1,1,g); P[m,2]*=np.where(f.F[m]==1,1,g)
        m=f.F==1; P[m,2]+=pinne*.20*np.sin(t*5.+P[m,0]*3.2)*np.clip(abs(P[m,1])/.8,0,1)**1.2; q=P[:,0]<0; P[q,2]+=.05*np.sin(t*2.1+P[q,0]*1.7)*np.clip(-P[q,0]/2.3,0,1)
        v1=(P[:,None]+CV[None]*f.S[:,None,None]).reshape(-1,3)@M.T+loc; C,N=braccia(f,t,**br); C=C@M.T+loc; N=N@(M/sc).T
        if presa is not None: kp=np.broadcast_to(np.asarray(kp,float),(10,))[:,None,None]; C=C*(1-kp)+presa[0]*kp; N=N*(1-kp)+presa[1]*kp
        T,N,B=linee(C,N); x=f.U*(NB-1); i=np.minimum(x.astype(int),NB-2); w=(x-i)[:,None]; I=lambda A:A[f.J,i]*(1-w)+A[f.J,i+1]*w; c,t_,n_,b_=I(C),I(T),I(N),I(B); c=c+(n_*f.O[:,:1]+b_*f.O[:,1:])*sc; E=CV[None]*(f.Z*sc)[:,None,None]; v2=c[:,None]+E[...,0:1]*t_[:,None]+E[...,1:2]*b_[:,None]+E[...,2:3]*n_[:,None]
        riempi(o,np.concatenate([v1,v2.reshape(-1,3)])); W_=lambda p:np.array(p,float)@M.T+loc; s.C=C; return dict(testa=W_((.27,0,0)),occhio=W_((.27,-.40,0)),occhio2=W_((.27,.40,0)),punta=W_((-2.35,0,0)),becco=W_((.7,0,0)),centro=W_((-.5,0,0)),br=C[2,-1],tent=C[8,-1],tent2=C[9,-1])
def tabella(P,C,D,nome,mat):
    o=rete(len(P),mat,nome); colora(o,np.clip(np.asarray(C),0,1)); cubi(o,np.asarray(P,float),np.asarray(D,float)); return o
def prepara(w=1080,h=1920,camp=16,fili=4):
    global S_,capo,cal,NEVE,BOLLE,ANELLI,CAM,FONDO,INCH,MED,SOM,FASCI,VEN,SCHE,rec_
    bpy.ops.wm.read_factory_settings(use_empty=True); S_=s=bpy.context.scene; MAT.clear(); rec_={}
    W=bpy.data.worlds.new('w'); s.world=W; W.use_nodes=True; T=W.node_tree; bg=T.nodes['Background']; T.links.new(acqua(T),bg.inputs[0]); lp=nodo(T,'ShaderNodeLightPath'); mr=nodo(T,'ShaderNodeMapRange'); mr.name='forza'; mr.inputs[3].default_value=2.3; mr.inputs[4].default_value=1.0; T.links.new(lp.outputs['Is Camera Ray'],mr.inputs[0]); T.links.new(mr.outputs[0],bg.inputs[1])
    for nome,e,col,rot,ang in(('sole',3.3,'#cfeeff',(.45,-.35,0),.05),('riemp',.9,'#ffe9d2',(1.25,0,-.5),.6),('contro',3.0,'#39c8ff',(-1.15,.45,0),.08)):
        l=bpy.data.lights.new(nome,'SUN'); l.energy=e; l.color=lin(col); l.angle=ang; o=bpy.data.objects.new(nome,l); o.rotation_euler=rot; s.collection.objects.link(o)
    c=bpy.data.cameras.new('c'); CAM=bpy.data.objects.new('c',c); s.collection.objects.link(CAM); s.camera=CAM; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=300; c.dof.use_dof=True; c.dof.aperture_fstop=1.1
    capo=Animale(capodoglio,'capo',1); cal=Calamaro(1)
    NEVE=rete(420,materiale('neve','#bfe9ff',emis=.75,nebbia=1.4),'neve'); BOLLE=rete(260,materiale('bolle','#dffbff',emis=.8,nebbia=1.),'bolle'); ANELLI=[rete(150,materiale(f'an{i}',c_,emis=2.4,nebbia=.3),f'an{i}') for i,c_ in enumerate(('#7ff6ff','#ffe14a'))]
    r=np.random.default_rng(4); c_=.30; g=np.arange(-52,52); X,Y=np.meshgrid(g,g,indexing='ij'); H=(rumore(X*.09+9,Y*.09,0)*6.5+rumore(X*.3+9,Y*.3,5)*2.0); Hq=np.round(H/.8)*.8*c_; P=np.stack([X*c_,Y*c_,Hq],-1).reshape(-1,3); q=r.uniform(.8,1.1,len(P))[:,None]; k=np.clip(H.ravel()/9,0,1)[:,None]; C=(lin('#33506e')*(1-k)+lin('#6f8fa6')*k)*q; Ps=[P,P-[0,0,c_]]; Cs=[C,C*.7]; Ds=[np.full(len(P),c_)]*2
    for k in range(30):
        x,y=r.uniform(-14,14,2); z=Hq[int(np.clip(x/c_+52,0,103)),int(np.clip(y/c_+52,0,103))]; R=r.uniform(.6,1.8); a=np.stack(np.meshgrid(*[np.arange(-7,8)*.24]*3,indexing='ij'),-1).reshape(-1,3); m=np.linalg.norm(a*[1,1,1.0],axis=1)<R*(.7+.6*rumore(a[:,0]*2+k,a[:,1]*2,a[:,2]*2)); m&=np.linalg.norm(a,axis=1)>R*.5; a=a[m]; Ps.append(a+[x,y,z]); Cs.append(lin('#3c5670')*r.uniform(.7,1.2,len(a))[:,None]); Ds.append(np.full(len(a),.24))
    FONDO=tabella(np.concatenate(Ps),np.concatenate(Cs),np.concatenate(Ds),'fondo',materiale('fondo',rug=.9,spec=.1))
    # inchiostro
    INCH=rete(900,materiale('inchiostro',rug=.7,spec=.25,nebbia=.55),'inchiostro'); q=r.normal(0,1,(900,3)); q/=np.linalg.norm(q,axis=1)[:,None]; q*=r.uniform(0,1,900)[:,None]**.42; rec_['inc']=(q,r.uniform(.6,1.35,900),r.uniform(0,6.28,900)); f=np.clip(r.uniform(0,1,900)*.6+.4*np.linalg.norm(q,axis=1),0,1)[:,None]; colora(INCH,lin('#0a0614')*(1-f)+lin('#4a2a78')*f*.75)
    # meduse che brillano
    G=[];CG=[];I=[];U_=[]
    for a in range(16):
        for u in np.linspace(0,1,8): an=a*2*np.pi/16; R=math.sin(u*1.62); G.append((R*math.cos(an),R*math.sin(an),math.cos(u*1.62)*.85)); CG.append(.55+.45*u); I.append(0); U_.append(u)
    for a in range(8):
        for k in range(15): an=a*2*np.pi/8; R=.78-.025*k; G.append((R*math.cos(an),R*math.sin(an),-.06-k*.17)); CG.append(1.-.055*k); I.append(1); U_.append(k/15)
    rec_['med']=(np.array(G),np.array(I),np.array(U_)); nm=10; TI=['#5ff0ff','#ff7ad8','#8f8bff','#6affc0','#ffb05e']; MED=rete(len(G)*nm,materiale('meduse',emis=.85,nebbia=1.25),'meduse'); colora(MED,np.concatenate([lin(TI[i%5])*np.array(CG)[:,None] for i in range(nm)]))
    # sottomarino giallo
    v=.075; g=np.arange(-26,27)*v; X,Y,Z=np.meshgrid(g,np.arange(-12,13)*v,np.arange(-12,17)*v,indexing='ij'); d=((abs(X)/1.35)**2.6+(abs(Y)/.66)**2.6+(abs(Z)/.66)**2.6)**(1/2.6); on=d<1; tor=(abs(X+.15)<.36)&(abs(Y)<.27)&(Z>.5)&(Z<.98); per=(abs(X-.0)<v*.7)&(abs(Y)<v*.7)&(Z>.9)&(Z<1.25); al=(X<-1.15)&(X>-1.62)&((abs(Y)<v*.6)&(abs(Z)<.60)|(abs(Z)<v*.6)&(abs(Y)<.60)); on|=tor|per|al; p=np.pad(on,1); vis=on&~(p[2:,1:-1,1:-1]&p[:-2,1:-1,1:-1]&p[1:-1,2:,1:-1]&p[1:-1,:-2,1:-1]&p[1:-1,1:-1,2:]&p[1:-1,1:-1,:-2])
    C=np.tile(lin('#ffc21f'),(*X.shape,1)); C[al|per]=lin('#e8542f'); C[(abs(Z)<v*.8)&(d>.86)]=lin('#e8542f'); ob=(np.hypot(Y,Z-.05)<.40)&(X>1.0); C[ob]=lin('#bff4ff')*1.; C[(np.hypot(Y,Z-.05)>=.40)&(np.hypot(Y,Z-.05)<.50)&(X>.95)]=lin('#3a3f4a')
    for x in(-.55,-.02,.50): dd=np.hypot(X-x,Z-.10); C[(dd<.20)&(abs(Y)>.4)]=lin('#3a3f4a'); C[(dd<.135)&(abs(Y)>.4)]=lin('#bff4ff')
    SOM=rete(int(vis.sum()),materiale('sotto',rug=.35,spec=.5),'sotto'); colora(SOM,np.clip(C[vis]*r.uniform(.88,1.06,vis.sum())[:,None],0,1)); rec_['som']=np.stack([X[vis],Y[vis],Z[vis]],1)
    me=bpy.data.meshes.new('fascio'); n=28; vv=[(0,0,0)]+[(1,math.cos(a),math.sin(a)) for a in np.linspace(0,2*np.pi,n,endpoint=False)]; me.from_pydata(vv,[],[(0,1+i,1+(i+1)%n) for i in range(n)]); m=bpy.data.materials.new('fascio'); m.use_nodes=True; T=m.node_tree; o_=T.nodes['Material Output']; em=nodo(T,'ShaderNodeEmission'); em.inputs[0].default_value=(*lin('#fff3b8'),1); em.inputs[1].default_value=1.; tr=nodo(T,'ShaderNodeBsdfTransparent'); mi=nodo(T,'ShaderNodeMixShader'); tc=nodo(T,'ShaderNodeTexCoord'); sp=nodo(T,'ShaderNodeSeparateXYZ'); T.links.new(tc.outputs['Object'],sp.inputs[0]); mp=nodo(T,'ShaderNodeMapRange'); mp.inputs[1].default_value=0; mp.inputs[2].default_value=1; mp.inputs[3].default_value=.30; mp.inputs[4].default_value=0; T.links.new(sp.outputs[0],mp.inputs[0]); T.links.new(mp.outputs[0],mi.inputs[0]); T.links.new(tr.outputs[0],mi.inputs[1]); T.links.new(em.outputs[0],mi.inputs[2]); T.links.new(mi.outputs[0],o_.inputs[0]); me.materials.append(m); FASCI=bpy.data.objects.new('fascio',me); s.collection.objects.link(FASCI); FASCI.visible_shadow=FASCI.visible_diffuse=FASCI.visible_glossy=False
    # ventose viste da vicino: un pezzo di tentacolo con due file di coppe dentate
    P=[];C=[];D=[];Q=[]; v=.036; R=.62; m_=int(6.4/ v/1.0)
    for a in range(0,m_,1):
        x=a*v-3.2; nn=int(2*np.pi*R/v)
        for b in range(nn):
            an=2*np.pi*b/nn
            if math.sin(an)<-.35: continue
            p=(x,R*math.cos(an)*1.15,R*math.sin(an)*.72-.44); top=math.sin(an)>.35; P.append(p); D.append(v*1.04); Q.append(-1); f=.74+.5*r.random(); C.append((lin('#ffb49a') if top else lin('#d8402f'))*f)
    cen=[(-2.75+k*.62+(.31 if sg>0 else 0),sg*.36) for k in range(10) for sg in(-1,1)]
    for i_,(x,y) in enumerate(cen):
        for h_ in range(6):
            Rk=.215+.008*h_; nn=int(2*np.pi*Rk/ .032)
            for b in range(nn): an=2*np.pi*b/nn; P.append((x+Rk*math.cos(an),y+Rk*math.sin(an),-.02+h_*.032)); D.append(.036); Q.append(i_); C.append(lin('#ffe6d6' if h_>3 else '#ff9d86')*r.uniform(.86,1.05))
        for b in range(-6,7):
            for a in range(-6,7):
                if math.hypot(a,b)*.032<.20: P.append((x+a*.032,y+b*.032,.01)); D.append(.034); Q.append(i_); C.append(lin('#7a1a26')*r.uniform(.7,1.2))
        for b in range(14):
            an=2*np.pi*b/14
            for k,(rr_,h_,w_) in enumerate(((.200,.172,2),(.178,.186,2),(.155,.196,1),(.134,.200,1))):
                for e in range(w_): da=(e-(w_-1)/2)*.10; P.append((x+rr_*math.cos(an+da),y+rr_*math.sin(an+da),h_)); D.append(.024); Q.append(i_); C.append(lin('#fffdf2')*(1-.03*k))
    rec_['ven']=(np.array(P),np.array(D),np.array(Q),np.array(cen)); VEN=rete(len(P),materiale('ventose',rug=.3,spec=.6),'ventose'); colora(VEN,np.clip(np.array(C),0,1))
    SCHE=rete(200,materiale('schegge',rug=.6),'schegge'); q=r.random(200)[:,None]; colora(SCHE,np.where(q<.45,lin('#8a8c92'),np.where(q<.8,lin('#ff9d86'),lin('#ffe6d6'))))
    s.render.engine='CYCLES'; y=s.cycles; y.samples=camp; y.use_adaptive_sampling=False; y.use_denoising=True; y.max_bounces=4; y.transparent_max_bounces=6; y.diffuse_bounces=1; y.glossy_bounces=1; y.caustics_reflective=y.caustics_refractive=False; s.render.threads_mode='FIXED'; s.render.threads=fili; s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.view_transform='Standard'; s.render.image_settings.color_mode='RGB'; s.render.image_settings.compression=30
def nascondi():
    for o in capo.o+cal.o+ANELLI+[FONDO,INCH,MED,SOM,FASCI,VEN,SCHE,BOLLE]: o.hide_render=True
def fondo(z): FONDO.hide_render=False; FONDO.location=(0,0,z)
def inchiostro(t,c,R=2.2,vel=1.,deriva=(0,0,0)):
    """nuvola che si gonfia da c; t secondi dallo spruzzo"""
    if t<=0: return
    q,z,f=rec_['inc']; INCH.hide_render=False; k=1-math.exp(-t*1.9*vel); p=q*R*(.12+.88*k)*np.array([1.15,1.,.92])+.16*R*k*np.stack([np.sin(q[:,1]*4+t*.9+f*.2),np.sin(q[:,2]*4+t*.7),np.sin(q[:,0]*4+t*.8)],1); n=np.linalg.norm(q,axis=1); a=np.clip(t*7-n*2.0,0,1); cubi(INCH,p+np.array(c,float)+np.array(deriva,float)*t,.40*(R/2.2)*z*a*(1-.55*n**2.5)*np.clip(1.15-.05*t,0,1))
def meduse(t,L):
    """L: [(punto, raggio)]"""
    G,I,U_=rec_['med']; MED.hide_render=False; o=[];d=[]
    for i in range(10):
        if i>=len(L): o.append(np.zeros((len(G),3))); d.append(np.zeros(len(G))); continue
        p,R=L[i]; b=math.sin(t*2.0+i*1.3); q=G.copy(); k=1+.16*b*np.where(I==0,U_,1.); q[:,0]*=k; q[:,1]*=k; q[:,2]*=1-.10*b*(I==0); m=I==1; q[m,0]+=.22*np.sin(t*1.6+U_[m]*5+i)*U_[m]; q[m,1]+=.18*np.cos(t*1.3+U_[m]*4+i)*U_[m]; o.append(q*R+np.array(p,float)+[.10*math.sin(t*.4+i),0,.10*b]); d.append(np.where(I==0,.25,.11)*R*np.where(I==0,1,1-.5*U_))
    cubi(MED,np.concatenate(o),np.concatenate(d))
def sommergibile(t,p,yaw=0.,giu=0.,sc=1.,fascio=5.):
    q=rec_['som']; SOM.hide_render=False; c,s=math.cos(yaw),math.sin(yaw); a,b=math.cos(giu),math.sin(giu); M=np.array([[c,-s,0],[s,c,0],[0,0,1]])@np.array([[a,0,b],[0,1,0],[-b,0,a]]); p=np.array(p,float); v=(q[:,None]+CV[None]*.078)*sc; riempi(SOM,v.reshape(-1,3)@M.T+p)
    if fascio: FASCI.hide_render=False; m=Matrix(M.tolist()).to_4x4(); m.translation=Vector(p+M@np.array([1.2*sc,0,-.05])); FASCI.matrix_world=m@Matrix.Diagonal((fascio,fascio*.30,fascio*.30,1))
    return p+M@np.array([1.2*sc,0,0])
def ventose(t,p,giro,apre=0.,sc=1.):
    """pezzo di tentacolo: si flette e le coppe si stringono"""
    P,D,Q,cen=rec_['ven']; VEN.hide_render=False; o=P.copy(); m=Q>=0; c=cen[Q[m]]; k=1-.16*(.5+.5*np.sin(t*3.2-Q[m]*.55)); den=D[m]<.03; o[m,:2]=c+(o[m,:2]-c)*k[:,None]; o[m,2]+=.05*np.sin(t*3.2-Q[m]*.55); a=.16*math.sin(t*1.1)+.05; x=o[:,0]; th=a*x+.05*np.sin(x*1.8+t*1.7); X=np.sin(a*x)/a if abs(a)>1e-3 else x; Zb=-a*x*x/2+.05*np.sin(x*1.7+t*1.8); q=np.stack([x,o[:,1],o[:,2]+Zb],1); cubi(VEN,q@np.asarray(giro).T*sc+np.array(p,float),D*sc)
def schegge(E,t):
    """E: (istante, punto, quante, forza): pezzetti di pelle, niente sangue"""
    P=np.zeros((200,3)); D=np.zeros(200); k=0
    for j,(t0,p,n,f) in enumerate(E):
        r=np.random.default_rng(70+j); n=min(n,200-k); e=t-t0-r.uniform(0,.1,n); v=r.normal(0,1,(n,3)); v/=np.linalg.norm(v,axis=1)[:,None]; v*=r.uniform(.3,1,n)[:,None]*f; ok=(e>0)&(e<1.5); e=np.clip(e,0,1.5); P[k:k+n]=np.array(p)+v*(1-np.exp(-2.6*e))[:,None]/2+[0,0,1]*(-.12*e*e)[:,None]; D[k:k+n]=np.where(ok,r.uniform(.04,.095,n)*np.clip((1.5-e)*2,0,1),0); k+=n
    SCHE.hide_render=not k; cubi(SCHE,P,D)
def camera(da,a,ang=36,fuoco=None,scossa=0,t=0,roll=0,f=1.1,luce=.9):
    da,a=np.array(da,float),np.array(a,float); mano=np.array([math.sin(t*1.3)*.05+math.sin(t*2.9)*.02,math.sin(t*1.1+1)*.05,math.sin(t*1.7+2)*.05]); da=da+mano; a=a+mano*.5
    if scossa: a=a+scossa*np.array([math.sin(t*71),math.sin(t*83+1),math.sin(t*97+2)])
    CAM.location=da; q=Vector(a-da).to_track_quat('-Z','Y'); CAM.rotation_euler=(q.to_matrix()@Matrix.Rotation(roll,3,'Z')).to_euler(); L_=bpy.data.objects['riemp']; L_.data.energy=luce; L_.rotation_euler=(CAM.rotation_euler.to_matrix()@Matrix.Rotation(-.30,3,'X')@Matrix.Rotation(.25,3,'Y')).to_euler(); L2=bpy.data.objects['contro']; L2.rotation_euler=(CAM.rotation_euler.to_matrix()@Matrix.Rotation(2.45,3,'X')).to_euler(); CAM.data.angle_y=2*math.atan(math.tan(math.radians(ang)/2)*16/9); CAM.data.dof.focus_distance=fuoco or float(np.linalg.norm(a-da)); CAM.data.dof.aperture_fstop=f*.12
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
