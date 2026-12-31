// North is -Z. Only use charted passable cells, including breached doorways.
const cells=[[1,0],[0,1],[-1,0],[0,-1]];
function route(world,known,n,start,end){
  const previous=new Int32Array(n*n).fill(-1), queue=[start];
  previous[start]=start;
  for(let i=0;i<queue.length;i++){
    const id=queue[i],x=id%n,z=Math.floor(id/n);
    if(id===end){
      const path=[end];
      while(path[0]!==start)path.unshift(previous[path[0]]);
      return path;
    }
    for(const [a,b] of cells){
      const xx=x+a,zz=z+b,next=zz*n+xx;
      if(!world.open(xx,zz)||!known[next]||previous[next]!==-1||!world.F.pass(x,z,xx,zz,true))continue;
      previous[next]=id;
      queue.push(next);
    }
  }
  return end==null?queue:[];
}

export function createChart(n,size){
  const dialog=document.createElement('dialog');
  dialog.id='dungeonChart';
  dialog.setAttribute('aria-labelledby','chartName');
  dialog.innerHTML=`
    <div class="chartSheet">
      <canvas width="1200" height="1200" aria-label="Explored rooms. Click a passage to mark a route."></canvas>
      <aside>
        <small id="chartFloor"></small><h2 id="chartName"></h2>
        <p id="chartGoal"></p>
        <div class="chartKey">
          <span style="color:#ffda82">▣ &nbsp; Treasure</span><span style="color:#8bdec7">✦ &nbsp; Shrine</span>
          <span style="color:#97cffe">⇩ &nbsp; Exit</span><span style="color:#edb9ff">◆ &nbsp; Waypoint</span>
          <span style="color:#a5ecfa">⚙ &nbsp; Sluice</span><span style="color:#fff3df">▲ &nbsp; You</span>
        </div>
        <p id="sealClue" hidden></p>
        <details id="dispatchLog"><summary style="cursor:pointer;color:#ffac94"></summary><div></div></details>
        <p id="chartStats"></p>
        <label for="routeRoom">Discovered rooms</label>
        <select id="routeRoom"></select>
        <p id="chartHelp" role="status"></p>
        <button id="unpin">Clear waypoint</button>
        <button id="closeChart">Return to game</button>
      </aside>
    </div>`;
  const style=document.createElement('style');
  style.textContent=`
    #dungeonChart{width:min(1120px,95vw);max-height:94dvh;overflow:auto;padding:0;color:#e7d6bc;
      background:radial-gradient(ellipse at 25% 50%,#25302e,#101718 56%,#120f0c);border:1px solid #aa844e;
      box-shadow:0 16px 90px black,inset 0 0 0 5px #121311,inset 0 0 0 6px #94734066}
    #dungeonChart::backdrop{background:#040607d9;backdrop-filter:blur(5px)}
    .chartSheet{display:grid;grid-template-columns:minmax(0,1fr) minmax(250px,29%);padding:clamp(16px,3vw,38px);gap:clamp(15px,3vw,40px);align-items:center}
    .chartSheet canvas{width:min(100%,78dvh);aspect-ratio:1;justify-self:center;cursor:crosshair;touch-action:manipulation}
    .chartSheet aside{font:18px/1.3 'Alegreya Sans',sans-serif}
    .chartSheet small{letter-spacing:.19em;color:#d4b079;font-size:13px;text-transform:uppercase}
    .chartSheet h2{font:600 clamp(31px,3vw,48px)/1.05 'Grenze Gotisch',Georgia,serif;margin:8px 0 16px;color:#ffe0a8}
    .chartSheet p{font:inherit;margin:14px 0;color:#d1c3b1}
    #routeRoom{display:block;width:100%;margin-top:6px;background:#211d1b;border:1px solid #ac905e;padding:8px;color:#ebd4a5;font:inherit}
    #routeRoom:focus-visible{outline:2px solid #edb9ff}
    .chartKey{display:grid;grid-template-columns:1fr 1fr;gap:9px;border-block:1px solid #bca17252;padding:17px 0;font-size:16px}
    #chartHelp{color:#edb9ff;min-height:2.7em}
    #dungeonChart button{width:100%;margin:4px 0;padding:10px;color:#ffedcd;border:1px solid #957547;background:#282017;font:600 17px Georgia;cursor:pointer}
    #dungeonChart button:hover{background:#493921}
    #dungeonChart button:disabled{opacity:.45;cursor:default}
    #dungeonChart #closeChart{color:#1f160c;background:#d6b37c}
    #chartTag{color:#cebb99;font-size:14px;display:block;margin-top:5px;letter-spacing:.04em}
    @media(max-width:690px){.chartSheet{grid-template-columns:1fr}.chartSheet canvas{width:min(100%,52dvh)}.chartSheet aside{font-size:16px}.chartSheet h2{font-size:30px}}
  `;
  document.head.append(style);document.body.append(dialog);
  const $=s=>dialog.querySelector(s), canvas=$('canvas'),ctx=canvas.getContext('2d');
  const tag=document.createElement('span');
  tag.id='chartTag';document.getElementById('goal').append(tag);
  const cell=p=>Math.floor(p.x/size)+Math.floor(p.z/size)*n;
  let world,player,known,loot,depart,left,top,scale,cache=null;
  function pinPath(w,p,seen){
    if(w.pin==null)return [];
    const start=cell(p);
    if(cache?.w!==w||cache.start!==start||cache.pin!==w.pin||cache.doors!==w.shut.size){
      cache={w,start,pin:w.pin,doors:w.shut.size,path:route(w,seen,n,start,w.pin)};
    }
    return cache.path;
  }
  const picker=$('#routeRoom');
  function destinations(){
    const start=cell(player),best=new Map();
    // One flood fill gives all reachable tiles, closest by travel distance first.
    for(const i of route(world,known,n,start,null)){
      const o=world.rooms[world.room[i]];
      if(!o?.landmark||i===start)continue;
      const score=(i%n-o.cx)**2+(Math.floor(i/n)-o.cz)**2+(world.F.k[i]==='.'?0:4);
      if(!best.has(o)||best.get(o).score>score)best.set(o,{i,score});
    }
    picker.replaceChildren(new Option(best.size?'Choose a destination…':'No routes yet',''));
    for(const [o,{i}] of best)picker.add(new Option(o.landmark+(o.patrol?.active?(o.patrol.left?' · ⚔ '+o.patrol.left:' · Cleared'):''),String(i)));
    if(world.vigil?.progress<3){
      for(const q of world.vigil.seals){
        const id=cell(q);
        if(!q.on&&known[id]&&id!==start&&route(world,known,n,start,id).length)
          picker.add(new Option('Seal · '+q.name,String(id)));
      }
    }
    picker.disabled=picker.options.length<2;
  }
  picker.onchange=()=>{
    world.pin=picker.value===''?null:Number(picker.value);
    cache=null;paint();
  };
  function paint(){
    picker.value=String(world.pin??'');
    if(picker.selectedIndex<0)picker.selectedIndex=0;
    const tiles=[];
    for(let i=0;i<known.length;i++)if(known[i]&&world.open(i%n,Math.floor(i/n)))tiles.push(i);
    const xx=tiles.map(i=>i%n),zz=tiles.map(i=>Math.floor(i/n));
    const minX=Math.min(player.x/size,...xx),maxX=Math.max(player.x/size,...xx)+1;
    const minZ=Math.min(player.z/size,...zz),maxZ=Math.max(player.z/size,...zz)+1;
    scale=1040/Math.max(11,maxX-minX,maxZ-minZ);
    left=600-scale*(minX+maxX)/2;top=600-scale*(minZ+maxZ)/2;
    const X=x=>left+x*scale,Z=z=>top+z*scale;
    const line=(a,b,c,d)=>{ctx.beginPath();ctx.moveTo(a,b);ctx.lineTo(c,d);ctx.stroke()};
    ctx.fillStyle='#0c1516';ctx.fillRect(0,0,1200,1200);
    ctx.strokeStyle='#a88a5366';ctx.lineWidth=2;ctx.strokeRect(4,4,1192,1192);ctx.strokeRect(15,15,1170,1170);
    ctx.strokeStyle='#a0b6a615';
    for(let i=40;i<1200;i+=40){line(i,16,i,1184);line(16,i,1184,i)}
    ctx.textAlign='center';ctx.textBaseline='middle';ctx.font='bold 28px Georgia';ctx.fillStyle='#dfc89d';ctx.fillText('N',600,42);
    for(const i of tiles){
      const x=i%n,z=Math.floor(i/n),k=world.F.k[i];
      ctx.fillStyle=k==='~'?'#295464':'xX=H'.includes(k)?'#342d29':world.room[i]<0?'#514936':(i%3?'#746146':'#705d43');
      ctx.fillRect(X(x),Z(z),scale+.5,scale+.5);
    }
    for(const i of tiles){
      const x=i%n,z=Math.floor(i/n);
      for(const [a,b] of cells){
        const u=x+a,v=z+b;
        if(world.open(u,v)&&known[v*n+u]&&world.F.pass(x,z,u,v,true))continue;
        ctx.strokeStyle=world.open(u,v)&&!known[v*n+u]?'#a09275':'#d2b784';ctx.lineWidth=3;
        const mx=X(x+.5+.5*a),my=Z(z+.5+.5*b);
        line(mx-b*scale/2,my-a*scale/2,mx+b*scale/2,my+a*scale/2);
      }
    }
    const path=pinPath(world,player,known);
    if(path.length){
      ctx.beginPath();ctx.moveTo(X(player.x/size),Z(player.z/size));
      for(const id of path.slice(1))ctx.lineTo(X(id%n+.5),Z(Math.floor(id/n)+.5));
      ctx.strokeStyle='#eeb5ff';ctx.lineWidth=6;ctx.lineJoin='round';ctx.setLineDash([12,7]);ctx.stroke();ctx.setLineDash([]);
    }
    function icon(p,glyph,color){
      if(!p||!known[cell(p)])return;
      const x=X(p.x/size),y=Z(p.z/size);
      ctx.font='bold 35px sans-serif';ctx.lineWidth=7;ctx.strokeStyle='#0c1516';ctx.strokeText(glyph,x,y);
      ctx.fillStyle=color;ctx.fillText(glyph,x,y);
    }
    const v=world.vigil,clue=$('#sealClue');
    clue.hidden=true;
    if(v&&v.seals.some(q=>known[cell(q)])){
      clue.hidden=false;
      clue.textContent=v.cleared?v.title+' defeated':v.progress===3?v.title+' awakened':'Seals '+v.progress+'/3 · '+v.clue;
      for(const q of v.seals)icon(q,['☀','≈','☽'][q.id],q.on?'#7effee':'#ffbb69');
      if(v.cleared)icon(v.spawn,'✧','#ffe398');
    }
    const letters=world.breakables.filter(b=>b.dispatch).sort((a,b)=>a.dispatch.number-b.dispatch.number);
    const journal=$('#dispatchLog'),pages=journal.querySelector('div');
    journal.hidden=!letters.length;
    pages.replaceChildren();
    const found=letters.filter(b=>!b.alive).length;
    journal.querySelector('summary').textContent='✉ Ferryman’s letters · '+found+'/'+letters.length;
    const tip=document.createElement('p');
    tip.textContent=found===3?'All three letters recovered':'Break red-sealed crates to recover letters.'+(letters.length===3?' All three earn 25 gold.':'');
    pages.append(tip);
    for(const b of letters){
      if(b.alive){icon(b,'✉','#ffac94');continue;}
      const entry=document.createElement('p');
      entry.textContent=b.dispatch.number+' · '+b.dispatch.text;
      pages.append(entry);
    }
    for(const c of loot)if(!c.open)icon(c,'▣','#ffda82');
    for(const room of world.rooms)if(room.altar&&!room.altar.used)icon(room.altar,'✦','#8bdec7');
    for(const v of world.works?.valves||[])if(!v.closed)icon(v,'⚙','#a5ecfa');
    icon(world.exitPos,'⇩','#97cffe');
    if(world.pin!=null)icon({x:(world.pin%n+.5)*size,z:(Math.floor(world.pin/n)+.5)*size},'◆','#edb9ff');
    ctx.save();ctx.translate(X(player.x/size),Z(player.z/size));ctx.rotate(-player.yaw);
    ctx.beginPath();ctx.moveTo(0,-24);ctx.lineTo(15,18);ctx.lineTo(0,10);ctx.lineTo(-15,18);ctx.closePath();
    ctx.strokeStyle='#19120a';ctx.lineWidth=6;ctx.stroke();ctx.fillStyle='#fff3df';ctx.fill();ctx.restore();
    $('#chartStats').textContent=tiles.length+' cells explored · '+world.secrets.filter(s=>s.gone).length+' hidden chambers found';
    $('#unpin').disabled=world.pin==null;
    $('#chartHelp').textContent=world.pin==null?'Click explored ground to place a waypoint.':path.length?'Waypoint set · Follow the violet trail on your minimap.':'No explored route. Try a nearer waypoint.';
  }
  canvas.onclick=e=>{
    const r=canvas.getBoundingClientRect(),x=Math.floor(((e.clientX-r.left)*1200/r.width-left)/scale),z=Math.floor(((e.clientY-r.top)*1200/r.height-top)/scale);
    if(!world.open(x,z)||!known[z*n+x]||!route(world,known,n,cell(player),z*n+x).length){
      $('#chartHelp').textContent='Choose a reachable part of the floor you have explored.';return;
    }
    world.pin=z*n+x;paint();
  };
  $('#unpin').onclick=()=>{world.pin=null;cache=null;paint()};
  function close(){
    if(!dialog.open)return;
    dialog.close();depart();world=player=known=loot=depart=null;
  }
  $('#closeChart').onclick=close;
  dialog.oncancel=e=>{e.preventDefault();close()};
  return {
    close,
    open(w,p,seen,chests,done){
      world=w;player=p;known=seen;loot=chests;depart=done;cache=null;
      $('#chartFloor').textContent='Floor '+p.depth+'  /  Dungeon map';
      $('#chartName').textContent=w.th.name;
      $('#chartGoal').textContent=document.querySelector('#goal span').textContent;
      destinations();paint();dialog.showModal();dialog.scrollTop=0;
    },
    trail(w,p,seen,dot,time){
      if(w.pin!=null&&w.pin===cell(p)){w.pin=null;cache=null;}
      const path=pinPath(w,p,seen);
      const here=w.rooms[w.room[cell(p)]]?.landmark;
      const label=path.length?'M · Map   /   ◆ '+(path.length-1)+' cells':here?'M · Map   /   '+here:'M · Map';
      if(tag.textContent!==label)tag.textContent=label;
      if(path.length<2){cache=null;return false}
      for(let j=1;j<Math.min(10,path.length);j++){
        const id=path[j];
        dot((id%n+.5)*size,(Math.floor(id/n)+.5)*size,'#edb9ff',id===w.pin?9:4+Math.sin(time*5-j));
      }
      return true;
    }
  };
}
