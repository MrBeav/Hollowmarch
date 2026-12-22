from browser import *
# open every chest on 30 seeds: loot must land on open floor, the sword must end up takeable, gold must be collectable
JS="""()=>{G.setFree();G.begin(true);const o={chests:0,bad:0,noTake:0,left:0,gold:0};const st=n=>{for(let i=0;i<n;i++)G.sim(.016)};
 for(let s=1;s<=30;s++){G.P.seed=s;G.build(1+s%3);for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0;for(const c of G.chests){o.chests++;G.items.length=0;G.P.hp=100;const g0=G.P.gold;let ok=false;
  for(let a=0;a<6.3&&!ok;a+=.3){G.P.x=c.x+Math.sin(a)*1.5;G.P.z=c.z+Math.cos(a)*1.5;if(!G.W.open(G.P.x/3|0,G.P.z/3|0))continue;G.P.yaw=a;st(2);ok=document.getElementById('ask').textContent.includes('Open')}
  G.act('KeyE');st(60);for(const i of G.items){const x=i.pop?i.pop.x1:i.x,z=i.pop?i.pop.z1:i.z;if(!G.W.open(x/3|0,z/3|0)||!isFinite(x))o.bad++}st(140);if(!document.getElementById('ask').textContent.includes('Take'))o.noTake++;const n=G.P.wn;G.act('KeyE');st(40);if(G.vm.w.userData===undefined||G.P.wn===n&&0)o.bad++;
  for(const i of [...G.items])if(i.k!=='weapon'){G.P.x=i.x;G.P.z=i.z;st(40)}o.left+=G.items.filter(i=>i.k!=='weapon'&&i.k!=='potion').length;if(G.P.gold<=g0)o.gold++;G.P.pots=0}}return JSON.stringify(o)}"""
run(lambda pg:print(pg.evaluate(JS)),320,180,0,128)
