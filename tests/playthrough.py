from browser import *
JS="""()=>{G.setFree();const out=[];G.begin(true);const P=G.P;P.hp=P.max=1e5;const step=n=>{for(let i=0;i<n;i++)G.sim(.016)};
 const kill=e=>{let k=0;while(e.alive&&k++<400){const a=k*.8;P.x=e.x+Math.sin(e.yaw)*1.4;P.z=e.z+Math.cos(e.yaw)*1.4;P.yaw=Math.atan2(-(e.x-P.x),-(e.z-P.z));P.st=100;if(G.anim().st==='idle')G.swing(k%3===0);step(5);if(G.state==='perk')(document.querySelector('#cards button').click(),document.getElementById('yes').click())}return k};
 for(let floor=1;floor<=3;floor++){const h0=P.hp;let ks=[];for(const e of [...G.foes]){ks.push(e.kind[0]+kill(e));if(G.state!=='play')out.push('state '+G.state)}out.push({floor,name:G.W.th.name,foes:ks.join(' '),taken:Math.round(h0-P.hp),lvl:P.lvl,items:G.items.map(i=>i.k).join()});
  if(floor<3){const k=G.items.find(i=>i.k==='key');if(k){P.x=k.x;P.z=k.z;step(40)}const e=G.W.exitPos;P.x=e.x+Math.sin(e.ry)*.8;P.z=e.z+Math.cos(e.ry)*.8;P.yaw=e.ry;step(3);out.push({key:P.key,ask:document.getElementById('ask').textContent});G.build(floor+1);P.depth=floor+1}}
 // idle damage test: stand still near an enemy, no block
 G.build(1);P.depth=1;P.hp=P.max=100;const e=G.foes.find(e=>e.kind==='skeleton');for(const o of G.foes)if(o!==e){o.x=6;o.z=6}for(const [i,j] of [[1.5,0],[-1.5,0],[0,1.5],[0,-1.5]])if(G.W.open((e.x+i*1.3)/3|0,(e.z+j*1.3)/3|0)){P.x=e.x+i;P.z=e.z+j;break}let t=0;while(P.hp>0&&t<60&&G.state==='play'){step(6);t+=.1}out.push('one skeleton kills an idle player in '+t.toFixed(1)+'s '+G.state);
 // seeds: every room reachable, exit reachable, key exists
 let bad=0;for(let s=1;s<=40;s++){G.P.seed=s;G.build(1+s%3);const W=G.W,f=W.flow(W.start.cx,W.start.cz);if(W.rooms.some(r=>f[r.cz*40+r.cx]<0))bad++;if(!W.boss&&(!G.foes.some(e=>e.kind==='keeper')||f[(W.exitPos.z/3|0)*40+(W.exitPos.x/3|0)]<0))bad++;if(W.boss&&!G.foes.some(e=>e.kind==='boss'))bad++}out.push('bad seeds of 40: '+bad);return JSON.stringify(out,null,1)}"""
run(lambda pg:print(pg.evaluate(JS)),320,180,0,128)
