# contact sheet of the first-person hand animations: python3 tests/hands.py out.png
import sys,base64,io;sys.path.insert(0,'tests')
from browser import *
from PIL import Image,ImageDraw
J=[('drink',[.3,.48,.62,.8,1.0,1.18]),('reach',[.1,.3,.42,.6,.8,1.0]),('turn',[.3,.5,.65,.8,.95,1.1]),('tug',[.2,.34,.45,.6,.8,.95]),('pray',[.3,.6,1.0,1.4,1.8,2.15]),('turnover',[.5,1,1.6,2.3,3.1,4]),('flick',[.1,.2,.3,.4,.5,.65]),('lift',[.4,.9,1.5,2.1,2.7,3.3]),('RUN',[.2,.35,.5,.65,.8,.95]),('drinkR',[.3,.48,.62,.8,1.0,1.18])]
def f(pg):
    pg.evaluate("""()=>{G.setFree();G.S.auto=false;G.begin(true);for(const e of G.foes)G.scene.remove(e.mesh);G.foes.length=0;for(let i=0;i<70;i++)G.sim(.016);document.getElementById('hud').hidden=true;
    window.go=(n,ts)=>{const o=[];const R=n==='RUN';if(n==='drinkR'){G.arms.L.load({s:1});G.hands.start('drink',()=>{},'R')}else if(R){G.K.add('KeyW');G.K.add('ShiftLeft')}else G.hands.start(n,()=>{});let t=0;for(const q of ts){while(t<q-1e-6){const x=G.P.x,z=G.P.z;G.sim(1/60);t+=1/60;if(R){G.P.x=x;G.P.z=z;G.P.st=90}}G.post.cut=true;G.post.render(G.scene,G.cam);G.renderer.getContext().finish();o.push(G.renderer.domElement.toDataURL('image/jpeg',.9))}G.K.clear();G.hands.end();return o}}""")
    W,H=320,200;s=Image.new('RGB',(W*6,(H+14)*len(J)));d=ImageDraw.Draw(s)
    for i,(n,ts) in enumerate(J):
        d.text((4,i*(H+14)+1),n,fill='white')
        for j,u in enumerate(pg.evaluate("([n,t])=>go(n,t)",[n,ts])):s.paste(Image.open(io.BytesIO(base64.b64decode(u.split(',')[1]))).resize((W,H)),(j*W,i*(H+14)+14))
    s.save(sys.argv[1])
run(f,640,400,1)
