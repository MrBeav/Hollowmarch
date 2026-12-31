import * as T from 'three';

// Room dressing is a separate pass. Never consume the floor's random stream.
const roomsByType={
  library:['The Star Archive','The Chart Room'],
  treasure:['The Weigh House','The Mint'],
  shrine:['The Vigil','Chapel of Ash'],
  store:['The Rope Loft','The Bonded Store'],
  crypt:['The Ossuary','The Bone Choir'],
  hall:['The Processional','The Red Gallery'],
  boss:['The Warden’s Court'],exit:['The Descent'],start:['The Forecourt']
};
export function landmarks({depth,rooms,room,N,C,open,field,skies,add,at,bev,proto,light,skullGeo,decor}){
  const floor=(depth-1)%3,count={},pi=Math.PI;
  const parts=[];
  const put=(m,g,...args)=>parts.push({m,g:at(g,...args),s:.64});
  const flush=(x,y,z,angle=0)=>add(proto(parts.splice(0)),x,y,z,angle);
  const block=(m,w,h,d,x,y,z,turn=0)=>put(m,bev(w,h,d,Math.min(.022,.17*w,.17*h,.17*d)),x,y,z,0,0,turn);
  const ring=(m,r,w,x,y,z,rx=pi/2,ry=0)=>put(m,new T.TorusGeometry(r,w,7,36),x,y,z,rx,ry);
  const rod=(m,r,start,end)=>{
    const a=new T.Vector3(...start),b=new T.Vector3(...end),dir=b.clone().sub(a);
    const g=new T.CylinderGeometry(r,r,dir.length(),8);
    g.applyQuaternion(new T.Quaternion().setFromUnitVectors(new T.Vector3(0,1,0),dir.normalize()));
    put(m,g,...a.lerp(b,.5).toArray());
  };
  for(const o of rooms){
    const k=o.type,variant=count[k]||0;count[k]=variant+1;
    const names=roomsByType[k]||['The Undercroft'];
    o.landmark=o.belfry?'The Drowned Bell':o.mill?'The Tideworks':o.piece?.name||names[variant%names.length];
    if(!o.piece&&variant>=names.length)o.landmark+=' '+(variant+1);
    if(o.piece||o.mill||o.belfry)continue;
    const bone=k==='crypt',rich=k==='treasure'||k==='shrine'||k==='library',timber=k==='store';
    const facing=rich?'bronze':timber?'wood':'trim';
    // Recess each jamb against a solid return. Only frame one-cell doors.
    for(const [a,b] of [[1,0],[0,1],[-1,0],[0,-1]]){
      const len=a?o.d:o.w;
      for(let i=0;i<len;i++){
        const x=o.x+(a?(a>0?o.w-1:0):i),z=o.z+(b?(b>0?o.d-1:0):i);
        const u=x+a,v=z+b;
        if(!open(u,v)||room[v*N+u]>=0||open(u+b,v+a)||open(u-b,v-a))continue;
        if(field.k[z*N+x]!=='.'||field.k[v*N+u]!=='.')continue;
        const px=(x+.5+.5*a)*C,pz=(z+.5+.5*b)*C;
        for(const sign of [-1,1]){
          const dx=sign*1.44;
          if(timber){
            block('wood',.18,3.02,.28,dx,1.51,.09);
            block('wood',.15,.91,.2,sign*1.11,2.77,.09,-sign*.78);
          }else{
            for(let j=0;j<6;j++)block(j%2?'stone':'wall',.19,.36,.3,dx,.186+j*.37,.07);
            for(const y of [.14,2.16])block('trim',.32,.22,.39,dx,y,.08);
            block(facing,.058,1.78,.07,dx,1.16,.232);
          }
          for(const y of [.4,1.86,2.24])block('iron',.23,.064,.35,dx,y,.08);
        }
        if(timber)block('wood',3.08,.3,.35,0,3.07,.08);
        else{
          // Cut individual arch stones around an elliptical opening.
          for(let j=0;j<15;j++){
            const point=(i,h)=>{
              const t=i*pi/15;
              return [(1.29+h*.29)*Math.cos(t),2.21+(.78+h*.29)*Math.sin(t)];
            };
            const path=new T.Shape();
            path.moveTo(...point(j+.016,0));
            path.lineTo(...point(j+.984,0));path.lineTo(...point(j+.984,1));
            path.lineTo(...point(j+.016,1));path.closePath();
            put(j===7?facing:j%2?'sealDark':'trim',new T.ExtrudeGeometry(path,{depth:.29,bevelThickness:.008,bevelSize:.008,bevelSegments:1}),0,0,-.06);
          }
        }
        for(const side of [-1,1]){
          if(bone)put('bone',skullGeo(.114),0,3.08,.095+side*.19,0,side<0?pi:0);
          else block(rich?'sigil':'iron',.16,.16,.052,0,3.085,.09+side*.177,pi/4);
        }
        // Sculpt the room-facing side without narrowing the walkable opening.
        for(const sign of [-1,1]){
          const u=sign*1.43;
          if(floor===0){
            // Oxidised sluice gauge with a raised float and tick marks.
            block('bronze',.15,1.19,.05,u,1.19,.268);
            for(let j=0;j<7;j++)block('seal',j%3 ? .064:.125,.017,.028,u, .7+j*.16,.311);
            ring('bronze',.117,.025,u,1.94,.3,0);
            put('fungus',new T.OctahedronGeometry(.072),u,1.94,.31);
          }else if(floor===1){
            // Reliquary recess under a fan of ivory ribs.
            block('sealDark',.34,.84,.095,u,1.54,.29);
            for(let j=-2;j<=2;j++)block('bone',.036,.40,.041,u+j*.057,1.76,.351,-j*.18);
            put('bone',skullGeo(.151),u,1.45,.39,0,-sign*.21);
            block('bronze',.42,.06,.26,u,1.26,.36);
          }else{
            // Black iron lancets and ember-coloured enamel.
            for(let j=-1;j<=1;j++){
              const h=j===0?1.31:.87;
              block('iron',.083,h,.09,u+j*.09,1.23,.285);
              put('seal',new T.ConeGeometry(.064,.25,5),u+j*.09,1.355+h*.5,.285);
            }
            block('bronze',.27,.27,.065,u,1.33,.352,pi/4);
            block('char',.18,.18,.045,u,1.33,.404,pi/4);
          }
        }
        flush(px,0,pz,Math.atan2(-a,-b));
      }
    }
    if(o.mound||o.shape||k==='boss'||k==='exit'||k==='start')continue;
    // Pick an open roof bay, avoiding pillars, raised walks, cages and shafts.
    let bay=null;
    for(let i=1;i<o.w-1;i++)for(let j=1;j<o.d-1;j++){
      const x=(o.x+i+.5)*C,z=(o.z+j+.5)*C;
      if(field.k[(o.z+j)*N+o.x+i]!=='.'||field.at(x,z)>.12)continue;
      if(skies.some(([u,v])=>Math.max(Math.abs(x-u),Math.abs(z-v))<1.94)||
        o.columns.some(([u,v])=>Math.hypot(x-u,z-v)<1.88)||decor.some(q=>Math.hypot(x-q.x,z-q.z)<1.8))continue;
      const roof=o.vy(x,z),clear=Math.min(...[[1,0],[-1,0],[0,1],[0,-1]].map(([u,v])=>o.vy(x+u,z+v)));
      const score=roof-.35*Math.hypot(o.cx-o.x-i,o.cz-o.z-j);
      if(clear>4.16&&(!bay||bay.score<score))bay={x,z,roof,clear,score};
    }
    if(!bay)continue;
    const {x,z,roof,clear}=bay,y=Math.min(3.98,clear-.99,roof-.98);
    if(y<3.08)continue;
    const top=roof-y;
    rod('iron',.044,[0,.45,0],[0,top+.05,0]);
    for(let i=.55;i<top;i+=.23)ring('gold',.055,.012,0,i,0);
    if(k==='library'){
      // Armillary sphere. Each orbit and its planet share the same tilt.
      put('sigil',new T.IcosahedronGeometry(.174,2),0,0,0);
      rod('bronze',.025,[0,-.7,0],[0,.78,0]);
      for(let j=0;j<4;j++){
        const tilt=.23+j*.55,r=.41+j*.12;
        ring(j%2?'bronze':'gold',r,.019,0,0,0,tilt,0);
        const a=j*2.26;
        put(j%2?'iron':'seal',new T.SphereGeometry(.074,12,8),r*Math.cos(a),r*Math.sin(a)*Math.cos(tilt),r*Math.sin(a)*Math.sin(tilt));
      }
      light(x,y-.26,z,.83,[.25,.63,1],6);
    }else if(k==='treasure'){
      block('bronze',2.38,.11,.12,0,.438,0,.065);
      ring('gold',.18,.024,0,.44,0,0);
      for(const sign of [-1,1]){
        const dx=sign*1.02,h=-.34+sign*.067;
        for(let j=0;j<3;j++){
          const a=2*pi*j/3;
          rod('gold',.011,[dx,.43+sign*.067,0],[dx+.32*Math.cos(a),h,.32*Math.sin(a)]);
        }
        put('bronze',new T.CylinderGeometry(.34,.165,.13,24),dx,h-.058,0);
        ring('gold',.34,.017,dx,h,0);
        for(let j=0;j<(sign===1?4:11);j++)
          put('gold',new T.CylinderGeometry(.065,.065,.02,12),dx+.16*Math.sin(j*2.4),h+.012+j*.008,.145*Math.cos(j*2.4));
      }
      light(x,y-.46,z,.67,[1,.64,.24],6);
    }else if(timber){
      block('wood',2.73,.19,.24,0,.51,0);
      for(const sign of [-1,1]){
        const dx=sign*.91;
        ring('iron',.27,.038,dx,.12,0,0);
        rod('iron',.024,[dx,.48,0],[dx,.12,0]);
        for(let i=0;i<6;i++)ring('leather',.28,.018,dx,.12,(i-2.5)*.032,0);
        rod('leather',.021,[dx+sign*.28,.12,0],[dx+sign*.28,-.46,0]);
        ring('iron',.091,.021,dx+sign*.28,-.52,0,0);
      }
    }else{
      // A suspended funerary crown, shrine lantern or iron cresset.
      const radius=bone ? .79 : k==='shrine' ? .62 : 1.02;
      const count=bone?9:k==='shrine'?6:8;
      for(const h of [-.14,.06])ring(facing,radius,.046,0,h,0);
      for(let j=0;j<count;j++){
        const a=2*pi*j/count,dx=radius*Math.sin(a),dz=radius*Math.cos(a);
        if(j%2===0)rod('iron',.019,[0,.72,0],[dx,.04,dz]);
        rod('bronze',.024,[dx,-.17,dz],[dx,.16,dz]);
        if(bone)put('bone',skullGeo(.124),dx,.145,dz,0,a);
        else{
          put('wax',new T.CylinderGeometry(.042,.053,.19,10),dx,.19,dz);
          put(k==='shrine'?'fungus':'char',new T.OctahedronGeometry(.048).scale(.64,1.79,.64),dx,.335,dz);
        }
      }
      light(x,y-.23,z,.71,bone?[.49,.57,.8]:k==='shrine'?[.23,.8,.85]:[1,.47,.15],7);
    }
    flush(x,y,z,o.w>=o.d?0:pi/2);
  }
}
