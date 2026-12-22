# contact sheet of every idle clip: python3 tests/clips.py out.png [name ...]
import sys,base64,io,math;sys.path.insert(0,'tests')
from browser import *
from PIL import Image,ImageDraw
out=sys.argv[1];only=sys.argv[2:]
SETUP="""async()=>{const I=await import('./idle.js');window.I=I;G.S.auto=false;for(const e of G.foes)e.mesh.visible=false;const s=G.W.start,x=s.cx*3+1.5,z=s.cz*3+1.5;window.at=[x,z];document.getElementById('menu').hidden=true;
 window.shot=(name,kind,v,ts,side)=>{const e=G.makeEnemy(kind,v,1);e.x=at[0];e.z=at[1];e.home=[...at];e.yaw=0;e.mesh.position.set(at[0],0,at[1]);G.scene.add(e.mesh);e.mesh.userData.lod(1);if(name)kind==='spider'?e.trick={n:name,t:0,d:3}:I.clip(e,name);const S=e.K.scale,o=[];let t=0;const C=G.cam;G.vm.R.visible=G.vm.L.visible=G.arms.R.group.visible=G.arms.L.group.visible=false;
  for(const q of ts){while(t<q){G.pose(e,1/60);t+=1/60}e.mesh.updateMatrixWorld(true);C.position.set(at[0]+1.3*S*side,1.25*S,at[1]+2.35*S);C.fov=52;C.aspect=.8;C.updateProjectionMatrix();C.lookAt(at[0],.88*S,at[1]);C.updateMatrixWorld(true);G.torch.position.set(at[0]+1.6,2.3,at[1]+2.2);G.torch.intensity=60;G.post.cut=true;G.post.render(G.scene,C);const g=G.renderer.getContext();g.finish();o.push(G.renderer.domElement.toDataURL('image/jpeg',.9))}
  G.scene.remove(e.mesh);e.mesh.skeleton.dispose();return o}}"""
def f(pg):
    pg.evaluate(SETUP);C=pg.evaluate("()=>Object.entries(I.CLIPS).map(([n,c])=>[n,c.d,!!c.bow,!!c.cast,!!c.heavy,!!c.shield,!!c.staff])")
    J=[('spider '+n,n,'spider',0,3) for n in('groom','rear','wag')]
    for n,d,bow,cast,heavy,sh,staff in C:
        kind,v=('archer',0) if bow else ('cultist',0) if cast or staff else ('brute',0) if heavy else ('boss',0) if n=='vigil' else ('skeleton',0 if sh else 1);J.append((f'{n} ({kind})',n,kind,v,min(d,7)))
    if only:J=[j for j in J if j[1] in only]
    W,H=192,240;cols=5;sheet=Image.new('RGB',(W*cols*2,(H+16)*math.ceil(len(J)/2)));dr=ImageDraw.Draw(sheet)
    for i,(t,n,k,v,d) in enumerate(J):
        r=pg.evaluate("([n,k,v,ts])=>shot(n,k,v,ts,.9)",[n,k,v,[d*q for q in(.16,.33,.5,.67,.84)]])
        X=(i%2)*W*cols;Y=(i//2)*(H+16);dr.text((X+4,Y+2),t,fill='white')
        for j,u in enumerate(r):sheet.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((W,H)),(X+j*W,Y+16))
    sheet.save(out)
run(f,384,480,1)
