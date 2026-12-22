# contact sheet of the player's body: python3 tests/body.py out.png [set]   sets: look, walk, third, hurt, odd
import sys,base64,io;sys.path.insert(0,'tests')
from browser import *
from PIL import Image,ImageDraw
which=sys.argv[2] if len(sys.argv)>2 else 'look';Q=int(sys.argv[3]) if len(sys.argv)>3 else 1
SET={'look':[('pitch 0',{}),('-.45',dict(p=-.45)),('-.8',dict(p=-.8)),('-1.1',dict(p=-1.1)),('-1.45',dict(p=-1.45)),('-1.45 turned',dict(p=-1.45,turn=.6))],
'walk':[(f'walk {i}',dict(p=-1.15,key=['KeyW'],n=60+i*5)) for i in range(4)]+[(f'run {i}',dict(p=-1.15,key=['KeyW','ShiftLeft'],n=60+i*5)) for i in range(4)]+[('left',dict(p=-1.2,key=['KeyD'],n=70)),('back',dict(p=-1.2,key=['KeyS'],n=70)),('swing',dict(p=-1.0,act='swing',n=12)),('block',dict(p=-1.0,act='block',n=30))],
'third':[(f'{n} {i}',dict(cam=c,key=k,n=60+i*6)) for n,k in(('stand',[]),('walk',['KeyW']),('run',['KeyW','ShiftLeft'])) for i,c in enumerate([.6,1.57,2.6,4.2])],
'hurt':[('hurt',dict(p=-1.0,hurt=6)),('hurt',dict(p=-1.4,hurt=9)),('hurt cam',dict(cam=2.9,hurt=10)),('hurt cam',dict(cam=3.6,hurt=10))],
'odd':[('drink',dict(p=-1.0,act='drink',n=25)),('drink late',dict(p=-1.35,act='drink',n=60)),('dodge',dict(p=-1.0,key=['KeyW'],act='dash',n=8)),('reach',dict(p=-1.0,act='take',n=14)),('lost hand',dict(p=-1.0,act='lose',n=60)),('lost hand down',dict(p=-1.45,act='still',n=400)),('heavy',dict(p=-1.2,act='heavy',n=22)),('swing down',dict(p=-1.45,act='swing',n=14)),('swing down 2',dict(p=-1.45,act='swing',n=22)),('looking up',dict(p=1.2)),('pitch -.95',dict(p=-.95)),('pitch -1.25',dict(p=-1.25))]}[which]
def f(pg):
    pg.evaluate("""()=>{G.setFree();G.S.auto=false;G.begin(true);for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0;document.getElementById('hud').hidden=true;const P=G.P;window.hx=P.x;window.hz=P.z;window.hy=P.yaw;for(let i=0;i<30;i++)G.sim(.016);
    window.shot=o=>{const P=G.P;G.K.clear();P.x=hx;P.z=hz;P.yaw=hy+(o.turn||0);P.pitch=o.p||0;P.vx=P.vz=0;P.hp=P.max;P.st=100;G.anim().inv=0;for(const k of o.key||[])G.K.add(k);if(o.hurt){for(let i=0;i<o.hurt;i++)G.body.cut(.95,['legs','belly','chest'][i%3],i%2?1:-1)}const n=o.n||40;if(o.act==='block')G.mouse([0,1]);for(let i=0;i<n;i++){if(i===0){const A=G.act;if(o.act==='swing')G.swing(false);if(o.act==='heavy')G.swing(true);if(o.act==='drink'){P.hp=20;P.pots=3;A('KeyQ')}if(o.act==='dash')A('Space');if(o.act==='take'){G.drop('potion',P.x-Math.sin(P.yaw)*.9,P.z-Math.cos(P.yaw)*.9);A('KeyE')}if(o.act==='lose')G.loseHand(1,0)}const x=P.x,z=P.z;G.sim(1/60);if(o.key){P.x=x;P.z=z;const b=G.body;for(const k of 'LR'){}b.lx=x;b.lz=z}}
     G.mouse([0,0]);const c=G.cam;if(o.cam!==undefined){for(const k of 'RL'){}const a=P.yaw+o.cam;c.position.set(P.x+Math.sin(a)*2.5,1.25,P.z+Math.cos(a)*2.5);c.rotation.set(-.12,a,0);G.scene.attach(G.rig);c.updateMatrixWorld(true);G.torch.position.set(P.x+Math.sin(a+.6)*1.9,2.2,P.z+Math.cos(a+.6)*1.9);G.torch.intensity=45;G.body.shade.forEach(m=>{m.visible=false})}
     for(let i=0;i<2;i++){G.post.cut=true;G.beams(.016);G.post.render(G.scene,c);G.renderer.getContext().finish()}const u=G.renderer.domElement.toDataURL('image/jpeg',.92);if(o.cam!==undefined){c.add(G.rig);G.rig.position.set(0,0,0);G.rig.quaternion.identity()}return u}}""")
    W,H=640,400;c=3 if which=='look' else 4;W=int(1920/c);H=int(W*.625);S=Image.new('RGB',(1920,(H+14)*((len(SET)+c-1)//c)));d=ImageDraw.Draw(S)
    for i,(t,o) in enumerate(SET):
        im=Image.open(io.BytesIO(base64.b64decode(pg.evaluate('o=>shot(o)',o).split(',')[1]))).resize((W,H));x,y=i%c*W,i//c*(H+14);S.paste(im,(x,y+14));d.text((x+3,y+1),t,fill='white')
    S.save(sys.argv[1])
run(f,768,480,Q,1024,512)
