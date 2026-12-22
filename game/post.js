// Frame pipeline: HDR scene (MSAA) -> half-res lit fog + contact shadow -> bloom chain -> film composite
import * as THREE from 'three';
import { U } from './materials.js';
const V = `varying vec2 vUv;void main(){vUv=uv;gl_Position=vec4(position.xy,0.,1.);}`;
const mk = (f, u, d) => new THREE.ShaderMaterial({ vertexShader: V, fragmentShader: 'varying vec2 vUv;\n' + f, uniforms: u, defines: d || {}, depthTest: false, depthWrite: false });
export class Post {
  constructor(r) {
    this.r = r; this.q = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.q.frustumCulled = false; this.s = new THREE.Scene(); this.s.add(this.q); this.c = new THREE.Camera();
    const u = v => ({ value: v }), nd = new Uint8Array(32768); let sd = 9; for (let i = 0; i < nd.length; i++) { sd = Math.imul(sd ^ sd >>> 15, sd | 1); sd ^= sd + Math.imul(sd ^ sd >>> 7, sd | 61); nd[i] = Math.imul(sd ^ i * 2654435761, 1597334677) >>> 24; } // drifting mist, looked up instead of worked out
    const tN = new THREE.Data3DTexture(nd, 32, 32, 32); tN.format = THREE.RedFormat; tN.minFilter = tN.magFilter = THREE.LinearFilter; tN.wrapS = tN.wrapT = tN.wrapR = THREE.RepeatWrapping; tN.unpackAlignment = 1; tN.needsUpdate = true;
    this.fx = { tN:u(tN), tD:u(null), uIP:u(new THREE.Matrix4()), uCW:u(new THREE.Matrix4()), uP:u(new THREE.Matrix4()), uPL:u(new THREE.Vector3()), uPC:u(new THREE.Vector3()), uRes:u(new THREE.Vector2()), uDens:u(.03), uFar:u(60), uL0:U.uL0, uL2:U.uL2, uGI:U.uGI, uTime:U.uTime };
    this.vol = mk(/* glsl */`
      uniform sampler2D tD,uL0,uL2; uniform mat4 uIP,uCW,uP; uniform vec3 uPL,uPC; uniform vec2 uRes; uniform float uDens,uGI,uTime,uFar;
      vec3 vp(vec2 u){vec4 p=uIP*vec4(vec3(u,textureLod(tD,u,0.).x)*2.-1.,1.);return p.xyz/p.w;}
      uniform highp sampler3D tN;
      float n3(vec3 x){vec3 i=floor(x),f=x-i;f=f*f*(3.-2.*f);return textureLod(tN,(i+f+.5)/32.,0.).r;}
      void main(){vec3 P=vp(vUv);float L=min(length(P),uFar);vec2 q=mod(floor(gl_FragCoord.xy),4.);float j=fract((q.x+q.y*4.)*.4375+.03);
       vec3 o=uCW[3].xyz,d=normalize((uCW*vec4(P,0.)).xyz);vec3 acc=vec3(0);float T=1.,st=L/float(STEPS);
       for(int i=0;i<STEPS;i++){vec3 p=o+d*(float(i)+j)*st;vec2 g=p.xz*uGI;float dn=uDens*(1.35-.22*p.y)*(.45+1.1*n3(p*.55+vec3(uTime*.12,-uTime*.05,uTime*.07)));dn=max(dn,.004)*exp(min(p.y+.5,0.)*1.6);
        vec3 c=textureLod(uL0,g,0.).rgb*.13+textureLod(uL2,g,0.).rgb*.38;vec3 w=p-uPL;c+=uPC/(dot(w,w)+1.2)*.10;float a=exp(-dn*st);acc+=T*(1.-a)*c;T*=a;}
       float ao=1.;
       #ifdef AO
        if(L<30.){vec3 N=normalize(cross(dFdx(P),dFdy(P)));float R=.55,s=0.;float sc=R*uP[1][1]*.5/-P.z;float ph=j*6.283;
         for(int i=0;i<10;i++){float a=ph+float(i)*2.39996,r=sqrt((float(i)+.5)/10.);vec2 u=vUv+vec2(cos(a)*uRes.y/uRes.x,sin(a))*r*min(sc,.25);vec3 v=vp(u)-P;float l=length(v)+1e-4;s+=max(0.,dot(v/l,N)-.12)*smoothstep(R*1.6,R*.3,l);}
         ao=clamp(1.-s/10.*2.1,0.,1.);}
       #endif
       gl_FragColor=vec4(acc,T);aoOut}`.replace('aoOut', 'gl_FragColor.a=floor(T*63.+.5)+ao*.98;'), this.fx, { STEPS: 20, AO: 1 });
    this.blur = mk(/* glsl */`uniform sampler2D t,tD;uniform vec2 px;uniform float uN,uF;float ld(vec2 u){float z=textureLod(tD,u,0.).x;return uN*uF/(uF-z*(uF-uN));}
      void main(){float d0=ld(vUv),W=0.,T=0.,A=0.;vec3 c=vec3(0);for(int y=-2;y<2;y++)for(int x=-2;x<2;x++){vec2 u=vUv+(vec2(x,y)+.5)*px;vec4 s=textureLod(t,u,0.);float w=1./(.02+abs(ld(u)-d0)/d0*4.);W+=w;c+=s.rgb*w;T+=floor(s.a)/63.*w;A+=fract(s.a)/.98*w;}
      gl_FragColor=vec4(c/W,floor(T/W*63.+.5)+clamp(A/W,0.,1.)*.98);}`, { t:u(null), tD:u(null), px:u(new THREE.Vector2()), uN:u(.05), uF:u(60) });
    this.mix = mk(/* glsl */`uniform mat4 uIP,uP;uniform vec3 uUp;uniform float uTime;uniform sampler2D t,tF,tD;uniform vec2 px;uniform float uN,uF;float ld(float z){return uN*uF/(uF-z*(uF-uN));}
      #ifdef SSR
      vec3 vp(vec2 u){vec4 p=uIP*vec4(vec3(u,textureLod(tD,u,0.).x)*2.-1.,1.);return p.xyz/p.w;}
      vec3 mirror(vec3 c,float k){vec3 P=vp(vUv),V=normalize(P);vec3 N=normalize(uUp+vec3(sin(P.x*9.+uTime*1.3),0.,cos(P.z*8.-uTime*1.1))*.006);vec3 R=reflect(V,N);float F=clamp((.05+.95*pow(1.-max(dot(-V,N),0.),5.))*2.,0.,.9);
       float j=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715)))),s=.12*(.8+.4*j),pr=0.;vec3 hit=vec3(0);float ok=0.;
       for(int i=0;i<34;i++){vec3 q=P+R*s;if(q.z>-.06)break;vec4 h=uP*vec4(q,1.);vec2 u=h.xy/h.w*.5+.5;if(u.x<0.||u.y<0.||u.x>1.||u.y>1.)break;float sz=vp(u).z,dz=sz-q.z;if(sz>-1.05)dz=-1.;
        if(dz>0.&&dz<.35+s*.18){float a=pr,b=s;for(int m=0;m<5;m++){float w=(a+b)*.5;vec3 g=P+R*w;vec4 e=uP*vec4(g,1.);vec2 v=e.xy/e.w*.5+.5;if(vp(v).z>g.z)b=w;else a=w;u=v;}
         vec2 e=smoothstep(vec2(0.),vec2(.12),u)*smoothstep(vec2(1.),vec2(.88),u);ok=e.x*e.y;hit=min(textureLod(t,u,0.).rgb,vec3(3.5));break;}pr=s;s*=1.17;s+=.05;}
       return c+hit*F*ok*k;}
      #endif
      void main(){vec4 c=textureLod(t,vUv,0.);
       #ifdef SSR
        if(c.a<.97&&c.a>=0.)c.rgb=mirror(c.rgb,1.-c.a);
       #endif
       float d0=ld(textureLod(tD,vUv,0.).x),W=0.,T=0.,A=0.;vec3 f=vec3(0);vec2 b=floor(vUv/px-.5);vec2 fr=vUv/px-.5-b;
       for(int y=0;y<2;y++)for(int x=0;x<2;x++){vec2 o=vec2(x,y),u=(b+o+.5)*px;vec4 s=textureLod(tF,u,0.);float w=(x==0?1.-fr.x:fr.x)*(y==0?1.-fr.y:fr.y)+.001;w/=.02+abs(ld(textureLod(tD,u,0.).x)-d0)/d0;W+=w;f+=s.rgb*w;T+=floor(s.a)/63.*w;A+=fract(s.a)/.98*w;}
       A=mix(A/W,1.,smoothstep(1.5,6.,dot(c.rgb,vec3(.33))));gl_FragColor=vec4(min(c.rgb*A*(T/W)+f/W,vec3(60.)),1.);}`, { t:u(null), tF:u(null), tD:u(null), px:u(new THREE.Vector2()), uN:u(.05), uF:u(60), uIP:this.fx.uIP, uP:this.fx.uP, uUp:u(new THREE.Vector3()), uTime:U.uTime });
    this.down = mk(/* glsl */`uniform sampler2D t;uniform vec2 px;uniform float k;void main(){vec3 c=vec3(0);float W=0.;for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec3 s=texture2D(t,vUv+vec2(x,y)*px).rgb;float w=(2.-abs(float(x)))*(2.-abs(float(y)));if(k>.5){w/=1.+dot(s,vec3(.33));s*=smoothstep(.7,2.4,dot(s,vec3(.33)));}c+=s*w;W+=w;}gl_FragColor=vec4(c/W,1.);}`, { t:u(null), px:u(new THREE.Vector2()), k:u(0) });
    this.up = mk(/* glsl */`uniform sampler2D t;uniform vec2 px;void main(){vec3 c=vec3(0);for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++)c+=texture2D(t,vUv+vec2(x,y)*px).rgb*(2.-abs(float(x)))*(2.-abs(float(y)));gl_FragColor=vec4(c/16.*.82,1.);}`, { t:u(null), px:u(new THREE.Vector2()) });
    this.up.blending = THREE.AdditiveBlending;
    this.fin = mk(/* glsl */`uniform sampler2D t,tB;uniform vec2 px;uniform float uTime,uHurt,uLow,uExp,uSharp,uFade;
      vec3 aces(vec3 x){x*=.62;mat3 a=mat3(.59719,.076,.0284,.35458,.90834,.13383,.04823,.01566,.83777),b=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602);x=a*x;x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.432951)+.238081);return clamp(b*x,0.,1.);}
      vec3 tm(vec2 u){return aces((texture2D(t,u).rgb+texture2D(tB,u).rgb*.10)*uExp);}
      void main(){vec2 c=vUv-.5;float r=dot(c,c);vec3 o=tm(vUv);
       vec2 ca=c*r*.006*(1.+uHurt*5.);o.r=tm(vUv+ca).r;o.b=tm(vUv-ca).b;
       vec3 nb=(tm(vUv+vec2(px.x,0))+tm(vUv-vec2(px.x,0))+tm(vUv+vec2(0,px.y))+tm(vUv-vec2(0,px.y)))*.25;o=clamp(o+(o-nb)*uSharp,0.,1.);
       o*=1.-r*.75;float g=dot(o,vec3(.3,.6,.1));o=mix(o,g*vec3(1.05,.55,.5),uLow*.55);o+=vec3(.5,.02,.0)*(uHurt*.9+uLow*.18)*smoothstep(.08,.55,r);
       o=mix(12.92*o,1.055*pow(max(o,vec3(1e-5)),vec3(1./2.4))-.055,step(.0031308,o));
       float n=fract(sin(dot(gl_FragCoord.xy+fract(uTime)*61.,vec2(12.9898,78.233)))*43758.5453);o+=(n-.5)*.022;gl_FragColor=vec4(o*uFade,1.);}`,
      { t:u(null), tB:u(null), px:u(new THREE.Vector2()), uTime:U.uTime, uHurt:u(0), uLow:u(0), uExp:u(1), uSharp:u(.35), uFade:u(1) });
    this.rts = [];
  }
  size(w, h, msaa) {
    this.rts.forEach(t => { t.depthTexture?.dispose(); t.dispose(); }); this.rts = [];
    const rt = (a, b, o) => { const t = new THREE.WebGLRenderTarget(Math.max(1, a | 0), Math.max(1, b | 0), { type: THREE.HalfFloatType, depthBuffer: false, ...o }); this.rts.push(t); return t; };
    this.main = rt(w, h, { depthBuffer: true, samples: msaa }); this.main.depthTexture = new THREE.DepthTexture(w, h, THREE.UnsignedIntType);
    this.main.depthTexture.minFilter = this.main.depthTexture.magFilter = THREE.NearestFilter;
    const n = { minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }; this.f0 = rt(w / 2, h / 2, n); this.f1 = rt(w / 2, h / 2, n); this.hdr = rt(w, h);
    this.b = []; for (let i = 1; i <= 6; i++) this.b.push(rt(w >> i, h >> i));
    this.w = w; this.h = h;
  }
  pass(m, t, clear = true) { this.q.material = m; this.r.setRenderTarget(t); const a = this.r.autoClear; this.r.autoClear = clear; this.r.render(this.s, this.c); this.r.autoClear = a; }
  render(scene, cam) {
    const r = this.r, D = this.main.depthTexture; r.setRenderTarget(this.main); r.render(scene, cam);
    const f = this.fx; f.tD.value = D; f.uIP.value.copy(cam.projectionMatrixInverse); f.uCW.value.copy(cam.matrixWorld); f.uP.value.copy(cam.projectionMatrix); f.uRes.value.set(this.w, this.h);
    this.pass(this.vol, this.f0);
    let u = this.blur.uniforms; u.t.value = this.f0.texture; u.tD.value = D; u.px.value.set(1 / this.f0.width, 1 / this.f0.height); this.pass(this.blur, this.f1);
    u = this.mix.uniforms; u.uUp.value.set(0, 1, 0).transformDirection(cam.matrixWorldInverse); u.t.value = this.main.texture; u.tF.value = this.f1.texture; u.tD.value = D; u.px.value.set(1 / this.f0.width, 1 / this.f0.height); this.pass(this.mix, this.hdr);
    let src = this.hdr; for (let i = 0; i < 6; i++) { u = this.down.uniforms; u.t.value = src.texture; u.px.value.set(1 / src.width, 1 / src.height); u.k.value = i ? 0 : 1; this.pass(this.down, this.b[i]); src = this.b[i]; }
    for (let i = 5; i > 0; i--) { u = this.up.uniforms; u.t.value = this.b[i].texture; u.px.value.set(1 / this.b[i].width, 1 / this.b[i].height); this.pass(this.up, this.b[i - 1], false); }
    u = this.fin.uniforms; u.t.value = this.hdr.texture; u.tB.value = this.b[0].texture; u.px.value.set(1 / this.w, 1 / this.h); this.pass(this.fin, null);
  }
}
