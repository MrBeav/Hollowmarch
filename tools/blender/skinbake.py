from common import *
from pose import *
import sys,time
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix,diags
SZ=int(sys.argv[1]) if len(sys.argv)>1 else 4096
r=Rig();reset();S=bpy.context.scene;nm=lambda v:v/np.linalg.norm(v)
u=np.load('uv.npz');J=r.J
lo=mesh('lo',r.V2,r.F2);lo.data.uv_layers.new(name='UVMap').data.foreach_set('uv',u['uv'].astype('f').ravel())
hi=mesh('hi',r.V3,r.F3);X=r.V3;W=r.W3;E=r.E3;N=len(X);A=coo_matrix((np.ones(len(E)*2),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),(N,N)).tocsr();A=diags(1/np.asarray(A.sum(1)).ravel())@A
def sm(w,k):
    for _ in range(k):w=.4*w+.6*(A@w)
    return w
NN=np.array([v.normal for v in hi.data.vertices]);ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
fs=['thumb','index','middle','ring','little'];nail=np.zeros(N);knk=np.zeros(N);tipm=np.zeros(N);dorsal=np.zeros(N)
handw=W[:,3:].sum(1);dn=np.repeat(r.n[None],N,0)
for i,f in enumerate(fs):
    p2,p3,pt=J[f+'2'],J[f+'3'],J[f+'t'];fd=nm(pt-p3);ln=r.nt if f=='thumb' else nm(r.n-fd*(fd@r.n));ln=nm(ln-fd*(fd@ln));la=np.cross(fd,ln);w=W[:,6+3*i];q=X-pt
    # the true nail normal: densest cluster of normals on the upper side of the fingertip
    nb=(np.linalg.norm(q,axis=1)<.012)&(NN@ln>.55)&(abs(q@la)<.004);cand=NN[nb][::3];k=max(cand,key=lambda d:(NN[nb]@d>.985).sum()) if len(cand) else ln;nl=nm(k-la*(k@la))
    s=q@fd;l=q@la;wd=.0068 if f=='thumb' else .0052 if f!='little' else .0043
    end=(X[w>.9]@fd).max()-pt@fd;len_=.0135 if f=='thumb' else .0105 if f!='little' else .009
    # the sculpted nail: find its base as the step in the dorsal profile, then a rounded box
    nail+=ss(.5,.72,NN@nl)*(w>.7)*(1-ss(wd*.92,wd*1.08,abs(l)))*ss(end-len_-.0006,end-len_+.0006,s-(l/wd)**2*.0014)
    for p,rad in((p2,.011),(p3,.008),(J[f+'1'],.013)):
        knk+=np.exp(-(np.linalg.norm(X-p-ln*rad*.7,axis=1)/rad)**2)
    tipm+=ss(end-.022,end-.002,s)*(w>.5)*(1-ss(-.1,.5,NN@ln));fw=W[:,4+3*i:7+3*i].sum(1);dn+=fw[:,None]*(ln-r.n)
dors=(NN*dn).sum(1);palm=sm(ss(.05,-.35,dors),6)*ss(-.012,.012,(X-J['wrist'])@r.a)
def attr(n,v): a=hi.data.attributes.new(n,'FLOAT','POINT');a.data.foreach_set('value',v.astype('f'))
attr('nail',np.clip(nail,0,1));attr('knk',np.clip(sm(knk,4),0,1));attr('tip',sm(tipm,3));attr('palm',palm);attr('hand',ss(.0,1,handw))
# veins: walk the surface between hand-placed points and store distance to the line
tree=cKDTree(X);outer=r.n
def surf(p,d): # nearest surface point roughly in direction d from the bone
    c=X[tree.query_ball_point(p,.05)];cn=NN[tree.query_ball_point(p,.05)];m=cn@nm(d)>.3;c=c[m];q=c-p;l=np.linalg.norm(q-np.outer(q@nm(d),nm(d)),axis=1);return c[l.argmin()]
w,e=J['wrist'],J['elbow'];n=r.n;U=r.u;lerp=lambda a,b,t:a+(b-a)*t;kn=lambda a,b,t:lerp(J[a+'1'],J[b+'1'],t)
lines=[]
def vein(pts): lines.append([surf(p,d) for p,d in pts])
vein([(kn('index','middle',.5),n),(lerp(kn('index','middle',.5),w,.45)+U*.004,n),(w+U*.018,n+U*.3),(lerp(w,e,.2),n+U*.9),(lerp(w,e,.45),n*.7+U),(lerp(w,e,.8),n*.2+U)])
vein([(kn('ring','little',.5),n),(lerp(kn('ring','little',.5),w,.5),n),(w-U*.012,n-U*.2),(lerp(w,e,.25),n-U*.5),(lerp(w,e,.6),n*.5-U*.8)])
vein([(kn('middle','ring',.5),n),(lerp(kn('middle','ring',.5),w,.4)-U*.003,n),(lerp(kn('ring','little',.5),w,.62),n)])
vein([(lerp(kn('index','middle',.5),w,.45)+U*.004,n),(lerp(kn('middle','ring',.5),w,.5),n),(lerp(kn('ring','little',.5),w,.62),n)])
vein([(lerp(w,e,.05),-n+U*.3),(lerp(w,e,.25),-n+U*.2),(lerp(w,e,.5),-n+U*.5),(lerp(w,e,.75),-n+U*.2)])
vein([(lerp(w,e,.3),n+U*.9),(lerp(w,e,.42),n+U*.1),(lerp(w,e,.6),n-U*.2),(lerp(w,e,.8),n*1.+U*.2)])
rng=np.random.default_rng(3);P=[];Q=[]
for L in lines:
    L=np.array(L);t=np.linspace(0,len(L)-1,len(L)*40);k=[np.interp(t,np.arange(len(L)),L[:,i]) for i in range(3)];c=np.stack(k,1)
    # smooth the polyline and add wander
    for _ in range(120):c[1:-1]=.5*c[1:-1]+.25*(c[2:]+c[:-2])
    ph=rng.uniform(0,6,4);tt=np.linspace(0,1,len(c));c+=np.outer(np.sin(tt*17+ph[0])*.0012+np.sin(tt*31+ph[1])*.0008,U)
    P.append(X[tree.query(c)[1]]*.5+c*.5);z=np.linspace(0,1,len(c));Q.append(np.minimum(1,np.minimum(z,1-z)*5)*(.75+.25*np.sin(z*9+ph[2])))
dv,iv=cKDTree(np.concatenate(P)).query(X);attr('vein',sm(np.exp(-(dv/.0018)**2)*np.concatenate(Q)[iv],4)*(1-palm))
arm=ss(.0,.06,(w-X)@nm(w-e));attr('inner',ss(.2,.9,NN@-n)*(1-handw))
M=bpy.data.materials.new('skin');M.use_nodes=True;nt=M.node_tree;nt.nodes.clear();T=nt.nodes;Lk=nt.links.new
def nd(t,**k):
    x=T.new('ShaderNode'+t)
    for a,b in k.items():
        if a[0]=='_':x.inputs[int(a[1:]) if a[1:].isdigit() else a[1:]].default_value=b
        else:setattr(x,a,b)
    return x
def link(s,x,i): Lk(s,x.inputs[i]);return x
def out(x,i=0):return x.outputs[i]
at=lambda n:out(nd('Attribute',attribute_name=n),2)
geo=nd('NewGeometry');pos=out(geo,0)
def mth(op,a,b=None,c=None,clamp=False):
    x=nd('Math',operation=op,use_clamp=clamp)
    for i,v in enumerate((a,b,c)):
        if v is None:continue
        if isinstance(v,(int,float)):x.inputs[i].default_value=v
        else:Lk(v,x.inputs[i])
    return out(x)
def noise(sc,det=3,rough=.5,dist=0.):x=nd('TexNoise',_Scale=sc,_Detail=float(det),_Roughness=rough,_Distortion=dist);Lk(pos,x.inputs['Vector']);return out(x,0)
def rng_(v,a,b,c=0.,d=1.):x=nd('MapRange',interpolation_type='SMOOTHSTEP');Lk(v,x.inputs[0]);[setattr(x.inputs[i+1],'default_value',q) for i,q in enumerate((a,b,c,d))];return out(x,0)
def warp(sc,am):
    n_=nd('TexNoise',_Scale=sc,_Detail=2.);Lk(pos,n_.inputs['Vector']);s_=nd('VectorMath',operation='SUBTRACT');Lk(out(n_,1),s_.inputs[0]);s_.inputs[1].default_value=(.5,)*3
    m=nd('VectorMath',operation='SCALE');Lk(out(s_),m.inputs[0]);m.inputs['Scale'].default_value=am;a=nd('VectorMath',operation='ADD');Lk(pos,a.inputs[0]);Lk(out(m),a.inputs[1]);return out(a)
def cells(sc,vec,edge=True,st=None):
    if st is not None:
        mp=nd('Mapping',vector_type='POINT');Lk(vec,mp.inputs[0]);mp.inputs['Rotation'].default_value=st[0];mp.inputs['Scale'].default_value=st[1];vec=out(mp)
    x=nd('TexVoronoi',feature='DISTANCE_TO_EDGE' if edge else 'F1');x.inputs['Scale'].default_value=sc;Lk(vec,x.inputs['Vector']);return out(x,0)
def mix(f,a,b,mode='MIX'):
    x=nd('Mix',data_type='RGBA',blend_type=mode,clamp_factor=True)
    if isinstance(f,(int,float)):x.inputs[0].default_value=f
    else:Lk(f,x.inputs[0])
    for i,v in((6,a),(7,b)):
        if isinstance(v,tuple):x.inputs[i].default_value=(*v,1)
        else:Lk(v,x.inputs[i])
    return x.outputs[2]
nail_,palm_,knk_,tip_,vein_,hand_,inner_=[at(k) for k in('nail','palm','knk','tip','vein','hand','inner')]
no_nail=mth('SUBTRACT',1.,nail_)
wv=warp(700,.0008);rot_=mathutils.Vector(e-w).to_track_quat('Z','Y').inverted().to_euler()
c1=rng_(cells(1050,wv,st=(rot_,(1,1,.62))),.0,.16);c2=rng_(cells(2300,wv),.0,.2);fold=rng_(noise(260,4,.55,1.2),.35,.65)
# palms have ridged flow lines instead of cells
wa=nd('TexWave',wave_type='BANDS',bands_direction='DIAGONAL');Lk(warp(60,.012),wa.inputs[0]);wa.inputs['Scale'].default_value=520;wa.inputs['Distortion'].default_value=1.5;ridge=out(wa,1)
kf=mth('MULTIPLY',knk_,rng_(noise(900,2,.5,2.5),.42,.6))
h_back=mth('ADD',mth('MULTIPLY',c1,.62),mth('MULTIPLY',c2,.3));h_back=mth('SUBTRACT',h_back,mth('MULTIPLY',kf,.5));h_palm=mth('ADD',mth('MULTIPLY',ridge,.28),mth('MULTIPLY',c1,.45))
m1=nd('Mix',data_type='FLOAT');Lk(palm_,m1.inputs[0]);Lk(h_back,m1.inputs[2]);Lk(h_palm,m1.inputs[3]);h=mth('ADD',mth('MULTIPLY',m1.outputs[0],no_nail),mth('MULTIPLY',fold,.16))
h=mth('ADD',h,mth('MULTIPLY',vein_,2.3)) # veins stand proud (x .00022 m)
b=nd('Bump');b.inputs['Strength'].default_value=1.;b.inputs['Distance'].default_value=.00016;Lk(h,b.inputs['Height'])
ao=nd('AmbientOcclusion',samples=24);ao.inputs['Distance'].default_value=.012;aof=out(ao,1);crease=rng_(aof,.35,.85)
# colour (linear)
base=mix(rng_(noise(38,3,.6),.3,.7),(.42,.215,.135),(.52,.30,.205));base=mix(mth('MULTIPLY',rng_(noise(150,3,.65),.45,.75),.4),base,(.50,.19,.135))
base=mix(mth('MULTIPLY',rng_(noise(300,2,.6),.6,.72),.45),base,(.27,.125,.075)) # freckles
base=mix(mth('MULTIPLY',inner_,.4),base,(.58,.37,.27))
base=mix(mth('MULTIPLY',palm_,.6),base,(.60,.31,.235));base=mix(mth('MULTIPLY',tip_,.45),base,(.60,.22,.17))
base=mix(mth('MULTIPLY',mth('MULTIPLY',knk_,no_nail),.42),base,(.46,.15,.105));base=mix(mth('MULTIPLY',vein_,.30),base,(.27,.21,.19))
base=mix(mth('MULTIPLY',mth('SUBTRACT',1.,c1),.2),base,(.30,.12,.075),'MIX')
nc=mix(rng_(noise(700,2),.3,.7),(.58,.32,.25),(.66,.42,.34));base=mix(nail_,base,nc)
# rim of the nail and dirt worked into creases and folds
rim=mth('MULTIPLY',mth('MULTIPLY',nail_,no_nail),4.);dirt=mth('MULTIPLY',mth('SUBTRACT',1.,crease),.8);dirt=mth('MAXIMUM',dirt,mth('MULTIPLY',rim,.75))
gr=mth('MULTIPLY',rng_(noise(26,5,.62),.5,.72),rng_(noise(220,4,.7),.35,.65));dirt=mth('MAXIMUM',dirt,mth('MULTIPLY',gr,.55));dirt=mth('MAXIMUM',dirt,mth('MULTIPLY',mth('MULTIPLY',mth('SUBTRACT',1.,c1),hand_),.16))
col=mix(dirt,base,(.075,.045,.028))
rough=mth('ADD',mth('ADD',.44,mth('MULTIPLY',mth('SUBTRACT',1.,c1),.12)),mth('MULTIPLY',rng_(noise(90,3),.3,.7),.12));rough=mth('SUBTRACT',rough,mth('MULTIPLY',nail_,.2));rough=mth('ADD',rough,mth('MULTIPLY',dirt,.3),None,True)
em=nd('Emission');bs=nd('BsdfDiffuse');Lk(out(b),bs.inputs['Normal']);mo=nd('OutputMaterial')
cmb=nd('CombineColor');Lk(aof,cmb.inputs[0]);Lk(rough,cmb.inputs[1]);Lk(h,cmb.inputs[2])
hi.data.materials.append(M)
S.render.engine='CYCLES';S.cycles.samples=1;S.cycles.use_denoising=False;S.render.bake.use_selected_to_active=True;S.render.bake.cage_extrusion=.0025;S.render.bake.max_ray_distance=.006;S.render.bake.margin=12
lm=bpy.data.materials.new('lo');lm.use_nodes=True;lo.data.materials.append(lm)
bpy.ops.object.select_all(action='DESELECT');hi.select_set(True);lo.select_set(True);bpy.context.view_layer.objects.active=lo
def bake(name,kind,sp,non=True):
    im=bpy.data.images.new(name,SZ,SZ);im.colorspace_settings.name='Non-Color' if non else 'sRGB';x=lm.node_tree.nodes.new('ShaderNodeTexImage');x.image=im;lm.node_tree.nodes.active=x;S.cycles.samples=sp;t=time.time()
    bpy.ops.object.bake(type=kind);im.filepath_raw=f'/home/claude/art/skin_{name}.png';im.file_format='PNG';im.save();print(name,round(time.time()-t))
Lk(out(bs),mo.inputs[0]);bake('n','NORMAL',4)
Lk(col,em.inputs[0]);Lk(out(em),mo.inputs[0]);bake('c','EMIT',3,False);Lk(out(cmb),em.inputs[0]);bake('r','EMIT',4)
# keep a preview blend
Lk(out(bs),mo.inputs[0])
