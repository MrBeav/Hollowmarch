from browser import *
# every floor must be walkable from start to exit, with nothing important out of reach
JS="""()=>{G.setFree();G.begin(true);const o={floors:0,bad:[],pieces:{},shapes:{},secrets:0,traps:{},flood:0,noKeeper:0,ms:0,lost:0};
 for(let s=1;s<=N;s++){G.P.seed=s;const t=performance.now();G.build(1+s%3);o.ms+=performance.now()-t;const W=G.W,F=W.F,id=W.id;o.floors++;
  // two-way walk from the start
  const seen=new Set([id(W.start.cx,W.start.cz)]),q=[[W.start.cx,W.start.cz]];while(q.length){const [x,z]=q.pop();for(const [a,b] of [[1,0],[-1,0],[0,1],[0,-1]]){const X=x+a,Z=z+b;if(!W.open(X,Z)||seen.has(id(X,Z))||!F.pass(x,z,X,Z)||!F.pass(X,Z,x,z))continue;seen.add(id(X,Z));q.push([X,Z])}}
  const need=(n,x,z)=>{if(!seen.has(id(x/3|0,z/3|0)))o.bad.push(s+':'+n)};if(W.exitPos)need('exit',W.exitPos.x,W.exitPos.z);else need('boss',W.exit.cx*3+1.5,W.exit.cz*3+1.5);
  for(const r of W.rooms){if(r.altar)need('altar',r.altar.x,r.altar.z);if(r.piece)o.pieces[r.piece.name]=(o.pieces[r.piece.name]||0)+1;if(r.shape)o.shapes[r.shape]=(o.shapes[r.shape]||0)+1}
  const sc=new Set(W.secrets.flatMap(q=>q.cells));for(const c of G.chests)if(!sc.has(id(c.x/3|0,c.z/3|0)))need('chest',c.x,c.z);for(const e of G.foes){need(e.kind,e.x,e.z);if(e.y<-1)o.bad.push(s+':'+e.kind+' in pit')}
  if(!W.boss&&!G.foes.some(e=>e.kind==='keeper'))o.noKeeper++;o.secrets+=W.secrets.length;for(const t of W.traps.l)o.traps[t.k]=(o.traps[t.k]||0)+1;o.flood+=F.k.filter(k=>k==='~').length>0?1:0}
 o.ms=Math.round(o.ms/N);return JSON.stringify(o,null,1)}"""
import sys
run(lambda pg:(pg.set_default_timeout(900000),print(pg.evaluate(JS.replace('N;',(sys.argv[1] if len(sys.argv)>1 else '45')+';').replace('/N',"/"+(sys.argv[1] if len(sys.argv)>1 else '45'))))),320,180,0,128)
