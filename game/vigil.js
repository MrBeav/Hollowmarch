import * as T from 'three';

const clues=[
  ['Dawn wakes the tide. Night follows the water.',[0,1,2]],
  ['Night before dawn. The tide comes last.',[2,0,1]],
  ['The tide brings night. Dawn breaks the spell.',[1,2,0]]
];
const cycle=depth=>1+(Math.max(1,depth)-1)%3;
const titles=['The Tidebound','The Pale Sexton','The Kiln Knight'];
const names=['Sun','Wave','Moon'];
const brass=new T.MeshStandardMaterial({color:0xcd9454,metalness:.7,roughness:.37});
const dark=new T.MeshStandardMaterial({color:0x363334,roughness:.76});
const lit=new T.MeshBasicMaterial({color:0x79ffec});
const gold=new T.MeshBasicMaterial({color:0xffb757});
const disk=new T.CylinderGeometry(.63,.69,.065,48);
const hoop=new T.TorusGeometry(.54,.025,7,48);
const bead=new T.OctahedronGeometry(.041);
const halo=new T.RingGeometry(.965,1,96);
const arc=new T.TorusGeometry(.22,.032,8,36);
const moon=new T.TorusGeometry(.23,.045,8,32,4.4);
const ray=new T.BoxGeometry(.046,.11,.035);
const line=new T.TubeGeometry(new T.CatmullRomCurve3(Array.from({length:17},(_,i)=>new T.Vector3(i*.047-.376,.065*Math.sin(i*.55),0))),28,.028,6,false);
function add(root,g,m,x=0,y=0,z=0){
  const obj=new T.Mesh(g,m);obj.position.set(x,y,z);root.add(obj);return obj;
}
function plate(q,i,root){
  const g=q.root=new T.Group();root.add(g);g.position.set(q.x,q.y+.048,q.z);
  add(g,disk,dark);
  add(g,hoop,brass,0,.042).rotation.x=-Math.PI/2;
  for(let j=0;j<12;j++)add(g,bead,brass,.59*Math.cos(j*Math.PI/6),.049,.59*Math.sin(j*Math.PI/6));
  const icon=q.icon=new T.Group();g.add(icon);icon.position.y=.062;icon.rotation.x=-Math.PI/2;
  if(i===0){
    add(icon,arc,gold);
    for(let j=0;j<8;j++){
      const a=j*Math.PI/4;
      add(icon,ray,gold,.35*Math.sin(a),.35*Math.cos(a)).rotation.z=-a;
    }
  }else if(i===1){for(const y of [-.17,0,.17])add(icon,line,gold,0,y);}
  else add(icon,moon,gold).rotation.z=.94;
  q.name=names[i];q.id=i;
}
export function vigil(w,root,n,c){
  // Only use clear, level tiles in ordinary rooms. No extra collision bodies.
  const rooms=w.rooms.filter(r=>!r.piece&&!r.mound&&r!==w.start&&r!==w.exit)
    .sort((a,b)=>Number(!!a.shape)-Number(!!b.shape)||Number(!!a.patrol)-Number(!!b.patrol)||b.w*b.d-a.w*a.d);
  for(const r of rooms){
    const points=[];
    for(let i=r.x;i<r.x+r.w;i++)for(let j=r.z;j<r.z+r.d;j++){
      const x=(i+.5)*c,z=(j+.5)*c,y=w.fy(x,z);
      if(w.F.k[j*n+i]!=='.'||Math.abs(y)>.05||!w.open(i,j))continue;
      if(r.altar&&Math.hypot(r.altar.x-x,r.altar.z-z)<2)continue;
      if(w.solids.some(s=>Math.hypot(x-s.x,z-s.z)<s.r+1.05)||
        w.breakables.some(b=>Math.hypot(x-b.x,z-b.z)<1.3)||
        w.chests.some(b=>Math.hypot(x-b.x,z-b.z)<1.6)||
        w.traps.l.some(t=>Math.hypot(x-t.x,z-t.z)<2))continue;
      points.push({x,y,z});
    }
    if(points.length<4)continue;
    const spawn=points.splice(Math.floor(points.length/2),1)[0];
    const seals=[];
    for(let i=0;i<3;i++){
      const distance=q=>Math.min(...[spawn,...seals].map(p=>Math.hypot(p.x-q.x,p.z-q.z)));
      points.sort((a,b)=>distance(b)-distance(a));seals.push(points.shift());
    }
    seals.forEach((q,i)=>plate(q,i,root));
    const [clue,order]=clues[cycle(w.depth)-1];
    const warning=add(root,halo,gold);warning.rotation.x=-Math.PI/2;warning.visible=false;
    const inner=add(root,halo,lit);inner.rotation.x=-Math.PI/2;inner.visible=false;
    return {seals,spawn,clue,order,warning,inner,depth:cycle(w.depth),room:r.i,title:titles[cycle(w.depth)-1],progress:0,cleared:false};
  }
}
export function tune(v,progress){
  v.progress=progress;
  for(const q of v.seals){
    q.on=v.order.indexOf(q.id)<progress;
    for(const part of q.icon.children)part.material=q.on?lit:gold;
  }
}
export function omen(v,e,p,dt,fx){
  if(!e?.alive||!e.seen)return;
  if(!v.circle){
    if(!e.los||e.st==='rise'||Math.abs(e.y-p.gy)>1.2||Math.hypot(e.x-p.x,e.z-p.z)>12)return;
    e.rite=(e.rite??4)-dt;
    if(e.rite>0)return;
    const duration=v.depth===2?2.05:1.65;
    v.circle={x:p.x,z:p.z,y:p.gy,t:duration,duration};
    fx.warn();
  }
  const a=v.circle;
  a.t-=dt;
  const radius=(e.hp<e.max*.5?2.45:1.95)+(v.depth===2 ? .65:0);
  for(const ring of [v.warning,v.inner]){
    ring.visible=true;ring.position.set(a.x,a.y+.085,a.z);
    ring.scale.setScalar(radius*(ring===v.inner?Math.max(.03,a.t/a.duration):1));
  }
  if(a.t<=0){
    v.circle=null;v.inner.visible=v.warning.visible=false;
    if(v.depth===3&&!e.echo){e.echo=true;e.rite=.7;}
    else{e.echo=false;e.rite=e.hp<e.max*.5?5:7;}
    fx.blast(a,radius);
  }
}

// Shared forged plates follow the upper arms through wind-up and recoil.
const shell=new T.SphereGeometry(.235,18,10,0,Math.PI*2,0,1.74);
const edge=new T.TorusGeometry(.232,.015,6,24);
const tooth=new T.ConeGeometry(.045,.175,7);
const enamel=[0x22616d,0x8f856c,0x75291f].map(color=>new T.MeshStandardMaterial({color,metalness:.54,roughness:.39}));
export function regalia(e,floor){
  const depth=cycle(floor);
  for(const side of ['L','R']){
    const arm=e.bones['u'+side];
    if(!arm)continue;
    const cap=add(arm,shell,enamel[depth-1]||brass);
    cap.rotation.z=side==='L'?.24:-.24;
    add(cap,edge,brass,0,-.036).rotation.x=Math.PI/2;
    for(let i=0;i<depth+1;i++){
      const a=(i-depth*.5)*.48;
      add(cap,tooth,brass,0,.29*Math.cos(a),.29*Math.sin(a)).rotation.x=a;
    }
  }
}
