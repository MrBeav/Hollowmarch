# pictures of the biggest rooms: python3 tests/look.py out.png depth seed [quality] [rooms, such as 0,1,3] [hands 1/0]
import sys,base64,io;sys.path.insert(0,'tests')
from browser import *
from PIL import Image
a=sys.argv;out,depth,seed=a[1],int(a[2]),int(a[3]);q=int(a[4]) if len(a)>4 else 2;ids=[int(i) for i in (a[5] if len(a)>5 else '0,1,2,3').split(',')];hands=len(a)>6 and a[6]=='1'
def f(pg):
    pg.evaluate(f"()=>{{G.setFree();G.S.auto=false;G.begin(true);G.P.seed={seed};G.build({depth});document.getElementById('hud').hidden=true;G.P.hp=1e6;for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0}}")
    r=[]
    for i in ids:
        t,u=pg.evaluate("""([i,hands])=>{const W=G.W,l=W.rooms.filter(o=>o.w*o.d>8).sort((a,b)=>b.w*b.d-a.w*a.d),R=l[i];let best=null;for(let gx=0;gx<R.w;gx++)for(let gz=0;gz<R.d;gz++)for(let k=0;k<16;k++){const a=k/16*6.283+.11,x=(R.x+gx+.5)*3+.9*Math.sin(a),z=(R.z+gz+.5)*3+.9*Math.cos(a);if(!W.open(x/3|0,z/3|0)||W.fy(x,z)<-.5||W.solids.some(s=>Math.hypot(s.x-x,s.z-z)<s.r+.7)||W.flames.some(f=>Math.hypot(f[0]-x,f[2]-z)<1.6))continue;const inR=(X,Z)=>X>R.x*3&&Z>R.z*3&&X<(R.x+R.w)*3&&Z<(R.z+R.d)*3;let d=0;while(d<26&&inR(x-Math.sin(a)*d,z-Math.cos(a)*d))d+=.5;let sc=d+(W.fy(x,z)>.5?2:0);for(const s of W.solids){const dx=s.x-x,dz=s.z-z,L=Math.hypot(dx,dz);if(L<4&&(dx*-Math.sin(a)+dz*-Math.cos(a))/L>.85)sc-=4}if(!best||sc>best.d)best={d:sc,x,z,a}}
        const p=()=>Object.assign(G.P,{x:best.x,z:best.z,yaw:best.a,pitch:.13,gy:W.fy(best.x,best.z),vx:0,vz:0,vy:0});for(let j=0;j<3;j++){p();G.sim(.05)}G.cull(W,best.x,best.z);for(let j=0;j<8;j++){p();G.sim(.016);if(!hands){for(const k of 'RL'){G.vm[k].visible=false;G.arms[k].group.visible=false}G.post.lens=1}G.beams(.016);G.post.render(G.scene,G.cam);G.renderer.getContext().finish()}
        return [R.type+' '+(R.piece?.name||'')+R.w+'x'+R.d+' cols'+(R.columns?.length||0)+' h'+R.h+(R.mound?' mound':''),G.renderer.domElement.toDataURL('image/jpeg',.93)]}""",[i,hands]);r.append((t,Image.open(io.BytesIO(base64.b64decode(u.split(',')[1])))))
    if len(r)==1:S=r[0][1]
    else:
        S=Image.new('RGB',(1920,540*((len(r)+1)//2)))
        for i,(t,u) in enumerate(r):S.paste(u.resize((960,540)),(i%2*960,i//2*540))
    print([t for t,_ in r]);S.save(out)
W,H=(1280,720) if len(ids)==1 else (960,540)
run(f,W,H,q,1024,1024 if len(ids)>1 else 2048)
