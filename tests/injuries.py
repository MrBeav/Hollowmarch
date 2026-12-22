import sys;sys.path.insert(0,'tests')
from browser import *
JS="""()=>{G.setFree();const o={},st=n=>{for(let i=0;i<n;i++)G.sim(.016)};
 let lost=0,fing=0,cuts=0,nan=0,N=60;for(let r=0;r<N;r++){G.begin(true);const P=G.P;for(const e of G.foes){G.scene.remove(e.mesh)}G.foes.length=0;let k=0;while(P.hp>0&&k++<40){G.hitPlayer(9+Math.random()*12,P.x+Math.random()*2-1,P.z+Math.random()*2-1,null,Math.random()<.35);st(1);G.anim().inv=0}const d=G.arms.L.dump(),e=G.arms.R.dump();lost+=d.s?1:0;fing+=d.f.length+e.f.length;cuts+=[...d.c,...e.c].filter(c=>c[0]>0).length;if(r%10===0)G.S.gore=2}
 o.deaths=N;o.handLost=lost;o.fingers=fing;o.cutsPerRun=(cuts/N).toFixed(1);
 G.begin(true);const P=G.P;P.hp=P.max=1e4;for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0;G.drop('weapon',P.x-Math.sin(P.yaw)*1.2,P.z-Math.cos(P.yaw)*1.2);st(5);const it=G.items[0],nm=it.n,old=P.wn;const m0=G.vm.w.userData;G.act('KeyE');st(60);o.pickup=[nm,P.wn,'dropped '+it.n,m0.shape+'/'+m0.make+' -> '+G.vm.w.userData.shape+'/'+G.vm.w.userData.make];
 G.arms.R.open(.9);G.arms.L.finger('ring');G.loseHand(1,0);st(20);o.stage1=G.arms.L.stage;st(420);o.stage2=G.arms.L.stage;G.keep();const sv=JSON.parse(localStorage.getItem('hm.run'));o.saved=[sv.wn,sv.inj.L.s,sv.inj.L.f,sv.inj.R.c.filter(c=>c[0]).length];G.begin(false);st(2);o.restored=[G.P.wn,G.vm.w.userData.shape+'/'+G.vm.w.userData.make,G.arms.L.stage,[...G.arms.L.lost]];
 G.P.hp=20;G.P.pots=5;for(let i=0;i<5;i++){G.P.hp=20;G.act('KeyQ');st(110)}st(200);o.cutsAfterPotions=G.arms.R.cuts.filter(c=>c.to>0).length;
 G.S.gore=0;G.begin(true);G.foes.length=0;for(let i=0;i<4;i++){G.hitPlayer(10,G.P.x+1,G.P.z,null,true);G.anim().inv=0}o.goreOff=G.arms.R.cuts.concat(G.arms.L.cuts).filter(c=>c.to>0).length;
 for(const a of ['R','L'])for(const b of G.arms[a].bones)if(b.matrixWorld.elements.some(v=>!isFinite(v)))nan++;o.nan=nan;return JSON.stringify(o,null,1)}"""
run(lambda pg:print(pg.evaluate(JS)),320,180,0,128)
