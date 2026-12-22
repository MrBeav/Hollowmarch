# do the dead keep busy, stay on solid ground, keep out of traps, and wake up properly?
import sys;sys.path.insert(0,'tests')
from browser import *
JS="""()=>{G.setFree();const o=[];for(const d of [1,2,3])for(const seed of [11,222,3333]){G.begin(true);G.P.seed=seed;G.build(d);const n={},F=G.foes,h=F.map(e=>[e.x,e.z,e.hp]);let far=0,walk=0,sit=0,chat=0,act=0,talk=0,smp=0,nan=0,seen=0,falls=0,ms=0;
 for(let i=0;i<5400;i++){const t0=performance.now();G.sim(1/60);ms+=performance.now()-t0;G.P.hp=G.P.max;if(i%30===0)for(const e of F){if(e.seen||!e.alive)continue;if(0)continue;smp++;const c=e.clip?.n||e.trick?.n;if(c){n[c]=(n[c]||0)+1;act++}if(e.im?.k==='walk')walk++;if(e.clip&&G.CLIPS[e.clip.n].seat)sit++;if(e.im?.chat)chat++;if(e.im?.k==='walk'&&e.im.go)talk++;if(!isFinite(e.bones.hips.position.y+e.x))nan++;if(e.y<-1)falls++}}
 F.forEach((e,i)=>{if(e.seen)seen++;else{far=Math.max(far,Math.hypot(e.x-e.home[0],e.z-e.home[1]));if(e.hp<h[i][2])o.push('hurt idle '+e.kind)}});
 o.push([d,seed,F.length+' foes','busy '+(act/smp*100|0)+'%','walk '+(walk/smp*100|0)+'%','sit '+(sit/smp*100|0)+'%','chat '+(chat/smp*100|0)+'%','kinds '+Object.keys(n).length,'saw you '+seen,'strayed '+far.toFixed(1),'nan '+nan,'falls '+falls,(ms/5400).toFixed(2)+' ms'].join(', '))}
 // waking
 for(const seat of [0,1]){G.begin(true);const P=G.P;for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0;const e=G.makeEnemy('skeleton',1,1);e.x=P.x-Math.sin(P.yaw)*5;e.z=P.z-Math.cos(P.yaw)*5;e.home=[e.x,e.z];e.y=0;e.safe=[e.x,e.z];G.scene.add(e.mesh);G.foes.push(e);if(seat){G.clip(e,'doze',60);e.im={t:0,k:'stand'};for(let i=0;i<99;i++)G.pose(e,1/60)}let t=0,log=[],last='';while(t<9){G.sim(1/60);t+=1/60;P.hp=100;if(e.st!==last)log.push((last=e.st)+'@'+t.toFixed(2)+(e.clip?'/'+e.clip.n:''))}o.push((seat?'dozing: ':'standing: ')+log.slice(0,6).join(' '))}
 return o.join('\\n')}"""
run(lambda pg:print(pg.evaluate(JS)),320,180,0,128)
