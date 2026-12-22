// Generates every surface texture on the graphics card at load time.
// Each surface is two packed maps:  A = albedo.rgb + height   B = normal.xy + roughness + occlusion
import * as THREE from 'three';
export const KIND = { wall:0, floor:1, cobble:2, wood:3, iron:4, bone:5, carved:6, cloth:7, steel:8, vault:9, drum:10 };
// these surfaces are real scanned stone and wood (Poly Haven), recoloured by tools/stone-bake.py. 4: a 4K version for Ultra
const SCAN = { wall: 4, floor: 4, cobble: 2, wood: 2, carved: 2, vault: 2, drum: 2 };
const PACK = `precision highp float; in vec2 vUv; layout(location=0) out vec4 A; layout(location=1) out vec4 B; uniform sampler2D tC,tN,tR;
void main(){vec3 n=texture(tN,vUv).rgb;vec2 r=texture(tR,vUv).rg;A=vec4(texture(tC,vUv).rgb,n.b);B=vec4(n.rg,clamp(r.g,.05,1.),r.r);}`;

const NOISE = /* glsl */`
precision highp float; precision highp int;
uvec2 pcg(uvec2 v){v=v*1664525u+1013904223u;v.x+=v.y*1664525u;v.y+=v.x*1664525u;v^=v>>16u;v.x+=v.y*1664525u;v.y+=v.x*1664525u;v^=v>>16u;return v;}
vec2 h2(vec2 p,vec2 per,float s){p=mod(p,per);return vec2(pcg(uvec2(p)+uvec2(uint(s)*37u,uint(s)*91u)))/4294967295.;}
float vn(vec2 p,vec2 per,float s){vec2 i=floor(p),f=p-i;f=f*f*f*(f*(f*6.-15.)+10.);
 return mix(mix(h2(i,per,s).x,h2(i+vec2(1,0),per,s).x,f.x),mix(h2(i+vec2(0,1),per,s).x,h2(i+1.,per,s).x,f.x),f.y);}
float fbm(vec2 u,vec2 per,int o,float s){float a=.5,r=0.,t=0.;for(int i=0;i<o;i++){r+=a*vn(u*per,per,s+float(i));t+=a;a*=.5;per*=2.;}return r/t;}
float ridge(vec2 u,vec2 per,int o,float s){float a=.5,r=0.,t=0.;for(int i=0;i<o;i++){r+=a*(1.-abs(2.*vn(u*per,per,s+float(i))-1.));t+=a;a*=.5;per*=2.;}return r/t;}
vec4 voro(vec2 u,vec2 per,float s){vec2 p=u*per,i=floor(p),f=p-i;float a=9.,b=9.;vec2 id=vec2(0);
 for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 g=vec2(x,y),h=h2(i+g,per,s);vec2 d=g+.12+.76*h-f;float l=length(d);if(l<a){b=a;a=l;id=h2(i+g,per,s+7.);}else if(l<b)b=l;}
 return vec4(a,b,id);}
`;
const HEIGHT = NOISE + /* glsl */`
in vec2 vUv; out vec4 o; const int kind=KIND_;
// courses of cut stone: x = distance to the joint (0..1), yz = stone id
vec3 courses(vec2 u,float rows,float lo,float hi,float gap,float s){
 u+= (vec2(fbm(u,vec2(9),3,s),fbm(u,vec2(9),3,s+20.))-.5)*.022;
 float y=u.y*rows,r=mod(floor(y),rows);vec2 h=h2(vec2(r,3.),vec2(64),s);
 float n=floor(mix(lo,hi+.99,h.x));float x=u.x*n+h.y;float c=mod(floor(x),n);
 float jl=(h2(vec2(c,r),vec2(64),s+1.).x-.5)*.35,jr=(h2(vec2(mod(c+1.,n),r),vec2(64),s+1.).x-.5)*.35;
 float fx=fract(x);vec2 id=h2(vec2(c,r),vec2(64),s+2.);
 if(fx<jl){float p=mod(c-1.+n,n);id=h2(vec2(p,r),vec2(64),s+2.);fx=fx-jl;} else if(fx>1.+jr){id=h2(vec2(mod(c+1.,n),r),vec2(64),s+2.);fx=fx-1.-jr;}
 else fx=min(fx-jl,1.+jr-fx);
 float dx=abs(fx)/n,dy=min(fract(y),1.-fract(y))/rows;
 float k=.0065;float d=-k*log(exp(-dx/k)+exp(-dy/k));
 return vec3(smoothstep(gap,gap+.013,d),id);}
void main(){vec2 u=vUv;float h=0.,m=1.,e=0.;vec2 id=vec2(.5);
 float fine=fbm(u,vec2(48),OCT_,50.),mid=fbm(u,vec2(12),5,60.);
 if(kind==0){vec3 c=courses(u,8.,3.,5.,.007,1.);m=c.x;id=c.yz;
  float chip=smoothstep(.52,.72,fbm(u,vec2(14),4,70.)+(1.-m)*.25);
  float cr=smoothstep(.93,.99,ridge(u+mid*.05,vec2(5),4,80.));
  h=m*(.62+.2*(id.x-.5))+m*(mid-.5)*.34+(fine-.5)*.16-chip*.16*m-cr*.2*m+(1.-m)*(.14+.2*fine);e=max(chip*.45,cr);
  h+=.05*m*(vn(u*vec2(170,60),vec2(170,60),5.)-.5);}
 else if(kind==1){vec3 c=courses(u,4.,3.,4.,.006,11.);m=c.x;id=c.yz;
  vec4 v=voro(u+(mid-.5)*.05,vec2(5),31.);float cr=(1.-smoothstep(.0,.035,v.y-v.x))*step(.62,id.y);
  float wear=smoothstep(.35,.7,fbm(u,vec2(4),4,33.));
  h=m*(.68+.13*(id.x-.5))+m*(mid-.5)*mix(.3,.12,wear)+(fine-.5)*.1-cr*.3*m+(1.-m)*.12*fine;e=cr;}
 else if(kind==2){vec2 w=u+(vec2(mid,fbm(u,vec2(12),4,90.))-.5)*.03;vec4 v=voro(w,vec2(9),21.);id=v.zw;
  m=smoothstep(.02,.3,v.y-v.x);h=m*(.45+.3*id.x)+m*(1.-v.x)*.18+(mid-.5)*.25+(fine-.5)*.15;}
 else if(kind==3){float n=6.;float y=u.y*n,r=mod(floor(y),n);id=h2(vec2(r,1.),vec2(64),41.);float d=min(fract(y),1.-fract(y));
  m=smoothstep(.015,.07,d);vec2 g=vec2(u.x+id.x,u.y);float warp=fbm(g,vec2(3,18),4,42.);
  float gr=vn(vec2(g.x*6.,(g.y+warp*.035)*120.),vec2(6,120),43.),gf=vn(vec2(g.x*14.,(g.y+warp*.03)*300.),vec2(14,300),44.);
  float crk=.6*smoothstep(.8,.92,vn(vec2(g.x*4.,(g.y+warp*.02)*70.),vec2(4,70),45.));
  h=m*(.62+.16*(id.y-.5))+m*((gr-.5)*.22+(gf-.5)*.12)-crk*.28*m;e=crk;
  vec2 q=vec2(fract(u.x*2.)-.06,fract(y)-.5);q.x/=2.;q.y=(abs(q.y)-.25)/n;float nail=smoothstep(.011,.007,length(q));h=mix(h,.8,nail);id.x=mix(id.x,2.,nail);}
 else if(kind==4){vec4 v=voro(u+(mid-.5)*.03,vec2(16),51.);float rust=smoothstep(.46,.62,fbm(u,vec2(5),6,52.));
  float scr=smoothstep(.8,.95,vn(u*vec2(20,340),vec2(20,340),53.))*.5;
  h=.6-v.x*.12+(fine-.5)*mix(.05,.3,rust)-scr*.05+rust*.06;e=rust;id=vec2(scr,v.z);}
 else if(kind==5){float pit=smoothstep(.62,.8,fbm(u,vec2(60),3,61.));float cr=smoothstep(.93,.985,ridge(u+mid*.08,vec2(6),4,62.));
  h=.6+(mid-.5)*.25-pit*.12-cr*.2+(fine-.5)*.08;e=max(cr,pit*.6);}
 else if(kind==6){float pit=smoothstep(.62,.78,fbm(u,vec2(34),4,71.));float chip=smoothstep(.6,.7,fbm(u,vec2(9),5,72.));
  float cr=smoothstep(.95,.99,ridge(u+mid*.06,vec2(4),4,73.));
  h=.68+(mid-.5)*.14+(fine-.5)*.13-pit*.08-chip*.07-cr*.22;e=max(cr,chip*.12);}
 else if(kind==8){float br=vn(u*vec2(420,9),vec2(420,9),91.);float nick=smoothstep(.76,.86,fbm(u,vec2(30),3,92.));float scr=smoothstep(.965,.995,ridge(u+mid*.02,vec2(7),2,93.));
  h=.62+(br-.5)*.05+(mid-.5)*.08-nick*.12-scr*.1;e=max(nick*.8,smoothstep(.56,.74,fbm(u,vec2(8),5,94.))*.55);id=vec2(br,scr);}
 else{vec2 w=u*110.;float t=max(abs(sin(w.x*3.14159)),abs(sin(w.y*3.14159)));float fold=fbm(u,vec2(6,2),4,81.);
  h=.4+t*.14+(fold-.5)*.5+(fine-.5)*.1;e=smoothstep(.6,.75,fbm(u,vec2(8),4,82.));}
 o=vec4(clamp(h,0.,1.),id.x,m,e);}`;
const FINAL = NOISE + /* glsl */`
in vec2 vUv; layout(location=0) out vec4 A; layout(location=1) out vec4 B; uniform sampler2D tH; const int kind=KIND_; uniform float size,bump;
void main(){vec2 u=vUv;vec4 t=texture(tH,u);float h=t.x,id=t.y,m=t.z,e=t.w,p=1./size;
 vec2 px=vec2(p,0.); // one-texel slope, so bigger maps really carry finer relief
 float dx=texture(tH,u+px.xy).x-texture(tH,u-px.xy).x,dy=texture(tH,u+px.yx).x-texture(tH,u-px.yx).x;
 vec3 n=normalize(vec3(-vec2(dx,dy)/(2.*px.x)*bump,1.));
 float ao=0.;for(int i=0;i<24;i++){float a=float(i)*2.39996,r=sqrt(float(i)+.5)/4.9*.03;ao+=max(0.,texture(tH,u+vec2(cos(a),sin(a))*r).x-h-.02);}
 ao=clamp(1.-ao/24.*4.2,0.,1.);
 float mid=fbm(u,vec2(12),5,60.),big=fbm(u,vec2(3),5,99.),fine=fbm(u,vec2(48),4,50.);
 vec3 c;float r=.85;
 if(kind==0||kind==1||kind==2||kind==6){
  vec3 a=vec3(.235,.215,.19),b=vec3(.33,.30,.26),d=vec3(.17,.17,.175);
  c=mix(a,b,id);c=mix(c,d,smoothstep(.45,.75,big));c*=.72+.56*mid;c*=.86+.28*fine;
  c=mix(c,c*1.28+.012,smoothstep(.62,.95,h));                   // worn, paler high spots
  c=mix(vec3(.075,.062,.05)*(.7+.6*fine),c,smoothstep(.0,.8,m)); // dirt in the joints
  c*=1.-.45*e; c=mix(c,vec3(.36,.35,.32),smoothstep(.66,.8,fbm(u,vec2(20),4,120.))*.25);
  r=mix(.96,.74,smoothstep(.4,.9,h)*m)+(fine-.5)*.16; if(kind==1)r-=.16*smoothstep(.55,.85,h)*m;
 }else if(kind==3){float nail=step(1.2,id);float gr=vn(vec2(u.x*6.,u.y*160.),vec2(6,160),143.);
  c=mix(vec3(.13,.075,.04),vec3(.26,.16,.09),clamp(id,0.,1.)*.6+gr*.4);c*=.55+.75*h;c*=.75+.5*mid;c=mix(c,vec3(.17,.155,.14),.35*big);c*=mix(.3,1.,m)*(1.-.45*e);
  r=.82-.15*gr; c=mix(c,vec3(.09,.07,.06),nail);r=mix(r,.5,nail);
 }else if(kind==4){vec3 st=vec3(.42,.41,.40)*(.7+.5*mid)+id*.18;vec3 ru=mix(vec3(.17,.065,.025),vec3(.30,.13,.045),fine)*(.6+.8*mid);
  c=mix(st,ru,e);r=mix(.34+.22*mid-id*.1,.93,e);
 }else if(kind==5){c=mix(vec3(.42,.35,.24),vec3(.62,.55,.42),h*1.2-.1);c*=.7+.5*mid;c=mix(c,vec3(.15,.09,.05),e*.75);c=mix(c,vec3(.25,.18,.10),smoothstep(.5,.75,big)*.6);r=.62+.25*e;
 }else if(kind==8){c=vec3(.56,.55,.53)*(.8+.3*mid)+id*.05;c=mix(c,vec3(.14,.10,.075)*(.7+.6*fine),e);r=.27+.16*mid+.1*id+.32*e;
 }else{c=vec3(.34)*(.55+.7*h)*(.75+.5*mid);c=mix(c,vec3(.09,.075,.06),e*.65);r=.95;}
 A=vec4(max(c,0.),h);B=vec4(n.xy*.5+.5,clamp(r,.05,1.),ao);}`;
const BIG = new Set(['wall', 'floor', 'cobble', 'carved', 'wood']); // the surfaces you stand close to
const VERT = `out vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;

export async function makeTextures(renderer, max, aniso, onStep) {
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); quad.frustumCulled = false;
  const scene = new THREE.Scene(), cam = new THREE.Camera(); scene.add(quad);
  const mk = (fs, k, size) => new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: fs.replace('KIND_', k).replace('OCT_', size > 2048 ? 7 : size > 1024 ? 6 : 5), depthTest: false, depthWrite: false,
    uniforms: { tH: { value: null }, size: { value: size }, bump: { value: 1 } } });
  const hrts = {}, heights = z => hrts[z] ||= new THREE.WebGLRenderTarget(z, z, { type: THREE.FloatType, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, depthBuffer: false, wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping });
  // 4K maps are drawn in tiles, so no single job is long enough for the driver to give up on
  const tiled = (t, z) => { const n = z > 2048 ? 2 : 1, q = z / n; t.scissorTest = n > 1; for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { t.scissor.set(x * q, y * q, q, q); renderer.setRenderTarget(t); renderer.render(scene, cam); } };
  const out = {}, bump = { wall: .085, floor: .07, cobble: .1, wood: .05, iron: .03, bone: .05, carved: .06, cloth: .05, steel: .02 };
  const names = Object.keys(KIND), T = new THREE.TextureLoader(), at = f => T.loadAsync(new URL(`./assets/stone/${f}.webp`, import.meta.url).href), scans = {};
  for (const k in SCAN) { const f = k + (SCAN[k] === 4 && max > 2048 ? '4' : ''); scans[k] = Promise.all([at(f + '_c'), at(f + '_n'), at(k + '_r')]); scans[k].catch(() => {}); }
  for (let i = 0; i < names.length; i++) {
    const k = names[i]; onStep(k, i / names.length); await new Promise(r => setTimeout(r));
    const size = SCAN[k] ? Math.min(max, SCAN[k] * 1024) : BIG.has(k) ? max : Math.min(max, 2048), hrt = SCAN[k] ? null : heights(size), rt = new THREE.WebGLRenderTarget(size, size, { count: 2, depthBuffer: false, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter,
      wrapS: THREE.RepeatWrapping, wrapT: THREE.RepeatWrapping, anisotropy: aniso });
    rt.textures[0].colorSpace = THREE.SRGBColorSpace;
    if (SCAN[k]) { const [c, n, q] = await scans[k]; c.colorSpace = THREE.SRGBColorSpace; for (const t of [c, n, q]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 1; } const m = new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: PACK, depthTest: false, depthWrite: false, uniforms: { tC: { value: c }, tN: { value: n }, tR: { value: q } } }); quad.material = m; tiled(rt, size); renderer.setRenderTarget(null); m.dispose(); c.dispose(); n.dispose(); q.dispose(); out[k] = { a: rt.textures[0], b: rt.textures[1], rt }; continue; }
    const mh = mk(HEIGHT, KIND[k], size), mf = mk(FINAL, KIND[k], size); // one small shader per surface compiles far faster than one big one
    quad.material = mh; tiled(hrt, size);
    mf.uniforms.tH.value = hrt.texture; mf.uniforms.bump.value = bump[k];
    quad.material = mf; tiled(rt, size); renderer.setRenderTarget(null);
    mh.dispose(); mf.dispose();
    out[k] = { a: rt.textures[0], b: rt.textures[1], rt };
  }
  renderer.setRenderTarget(null); Object.values(hrts).forEach(h => h.dispose());
  return out;
}
