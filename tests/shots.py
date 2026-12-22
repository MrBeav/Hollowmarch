# retakes the loading-screen pictures: python3 tests/shots.py name depth seed room kind,variant,clip
import sys,base64,io,re;sys.path.insert(0,'tests')
from browser import *
from PIL import Image
name,depth,seed,room,who=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
JS=open('tests/preview.js').read();JS=JS[JS.index('// lay('):]
def f(pg):
    pg.evaluate('()=>{'+JS+'}');print(pg.evaluate(f"()=>JSON.stringify(lay({depth},{seed}))"))
    u=pg.evaluate("""([i,who])=>{const r=G.post.render;G.post.render=()=>{};look(i,1,0,.07);G.post.render=r;for(const k of 'RL'){G.vm[k].visible=true;G.arms[k].group.visible=true}const P=G.P,a=P.yaw;who.forEach(([k,v,c,d,s,y],n)=>{const e=G.makeEnemy(k,+v,1);e.x=P.x-Math.sin(a+ +s)*d;e.z=P.z-Math.cos(a+ +s)*d;e.y=G.W.fy(e.x,e.z);e.yaw=a+ +y-3.05;e.home=[e.x,e.z];e.mesh.position.set(e.x,e.y,e.z);e.mesh.rotation.y=e.yaw;e.mesh.userData.lod(1);G.scene.add(e.mesh);if(c)G.clip(e,c,60);for(let j=0;j<70;j++)G.pose(e,.03)});
     const x=P.x,z=P.z;for(let j=0;j<6;j++){Object.assign(P,{x,z,yaw:a,pitch:.07,vx:0,vz:0});G.sim(.016);G.beams(.016);if(j===0)G.post.cut=true;G.post.render(G.scene,G.cam);G.renderer.getContext().finish()}return G.renderer.domElement.toDataURL('image/png')}""",[room,[w.split(':') for w in who.split(',')] if who!='-' else []])
    Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).convert('RGB').resize((1600,900),Image.LANCZOS).save(f'game/shots/{name}.webp',quality=84);print(name)
run(f,1280,720,2,1024,768)
