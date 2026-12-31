// Contracts attach to native spawn slots. Never add spawns or consume floor RNG.
const orders=[
  ['Gilt Watch','Kill the captain first'],
  ['Ash Company','Finish within 20 seconds of the first kill'],
  ['Iron Choir','Take no damage from this patrol']
];
export function assignPatrols(w,foes,cell){
  const groups=new Map();
  for(const e of foes){
    const room=w.rooms[w.room[cell(e)]];
    if(!room||room.piece||room===w.start||room===w.exit||e.frostwatch||e.kind==='keeper'||e.kind==='boss')continue;
    if(!groups.has(room))groups.set(room,[]);
    groups.get(room).push(e);
  }
  w.patrols=[];
  const candidates=[...groups].filter(([,l])=>l.length>=2&&l.some(e=>e.K.human));
  candidates.sort((a,b)=>b[1].length-a[1].length);
  for(const [room,list] of candidates.slice(0,3)){
    const id=w.patrols.length,[name,order]=orders[id];
    const leader=list.filter(e=>e.K.human).sort((a,b)=>b.max-a.max)[0];
    const squad={id,name,order,room:room.i,total:list.length,left:list.length,time:null,failed:false,active:false};
    room.patrol=squad;w.patrols.push(squad);
    for(const e of list){e.squad=squad;e.captain=e===leader;}
  }
}
export function savePatrols(w){
  return w.patrols.map(({active,time,failed})=>({active,time,failed}));
}
export function restorePatrols(w,foes,saved){
  for(const s of w.patrols){
    s.left=foes.filter(e=>e.squad===s).length;
    const data=saved?.[s.id];
    if(data)Object.assign(s,{active:data.active,time:data.time,failed:data.failed});
    else if(s.left<s.total){s.active=true;s.failed=true;}
  }
}
export function brief(s){
  if(!s.left)return s.failed?'Cleared':'Cleared with bonus';
  const goal=s.failed?'Bonus lost':s.time==null?s.order:Math.ceil(s.time)+'s left';
  return s.left+'/'+s.total+' left · '+goal;
}
export function engage(s,log){
  if(!s||s.active)return;
  s.active=true;
  log(s.name+' · '+s.order+' for +15 gold');
}
export function casualty(e,foes,p,log,snd){
  const s=e.squad;
  if(!s||!s.left)return;
  engage(s,log);
  if(s.id===0&&s.left===s.total&&!e.captain)s.failed=true;
  if(s.id===1&&s.time==null)s.time=20;
  s.left--;
  if(!s.left){
    const pay=s.failed?10:25;
    p.gold+=pay;snd.play('gold');
    log(s.name+' cleared · +'+pay+' gold');
  }else{
    if(e.captain)for(const o of foes){
      if(o.squad!==s||!o.alive||!o.seen||o.st==='strike')continue;
      o.cd=Math.max(o.cd||0,1.8);
      if(o.st==='wind'||o.st==='chase'){o.st='stagger';o.t=0;o.sg=.86;o.frostAim=null;}
    }
    log((e.captain?'Captain down · ':s.name+' · ')+brief(s));
  }
}

// Let the front rank engage while others circle. Check footpaths and traps
// before leaving pursuit. Archers get a bounded wait if a doorway is crowded.
export function tactics(e,foes,d,dx,dz,way,dt){
  if(!e.los||d<.1||d>16||e.kind==='boss'||e.lockkeeper||e.frostwatch)return null;
  const ranged=e.K.ranged;
  if(!ranged&&(e.K.heavy||!e.way||d<e.K.reach||d>6))return null;
  const x=dx/d,z=dz/d;
  let blocker=null;
  for(const o of foes){
    if(o===e||!o.alive||Math.abs(o.y-e.y)>1.3)continue;
    const u=o.x-e.x,v=o.z-e.z,a=u*x+v*z;
    if(a>.18&&a<d-.38&&Math.abs(u*z-v*x)<o.K.r+(ranged ? .16:.88)){blocker=o;break;}
  }
  if(!blocker){e.waitShot=0;return null;}
  if(ranged){
    e.waitShot=(e.waitShot||0)+dt;
    if(e.waitShot>1.35)return null;
  }
  const side=(blocker.x-e.x)*z-(blocker.z-e.z)*x>=0?1:-1;
  for(const turn of [side,-side]){
    const f=ranged?(d<4?-.42:0):.55;
    const u=x*f-z*turn,v=z*f+x*turn;
    if(way(e.x,e.z,e.x+u*1.25,e.z+v*1.25))return [u,v];
  }
  return null;
}
