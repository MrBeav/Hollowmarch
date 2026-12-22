import sys,time
from browser import *
# the real buttons: menu -> loading screen -> floor, descend, change quality from the pause menu
def f(pg):
    pg.set_default_timeout(280000);T=lambda:(pg.is_visible('#trip'),pg.evaluate('G.state'),pg.inner_text('#th'),pg.inner_text('#tf'),pg.inner_text('#tt')[:60])
    pg.evaluate("()=>{const t=document.getElementById('trip');window.seen=[];new MutationObserver(()=>window.seen.push([t.hidden,G.state])).observe(t,{attributes:true})}")
    pg.click('#go',no_wait_after=True);time.sleep(1.5);pg.screenshot(path='/tmp/trip.png');print(T())
    pg.wait_for_function("G.state==='play'");print('floor',pg.evaluate('[G.W.depth,document.getElementById("trip").hidden,!document.getElementById("hud").hidden,G.warm.ms|0]'))
    pg.evaluate("()=>{const e=G.W.exitPos;G.P.key=true;G.P.x=e.x+Math.sin(e.ry)*.8;G.P.z=e.z+Math.cos(e.ry)*.8;G.P.yaw=e.ry;G.foes.length=0;for(let i=0;i<3;i++)G.sim(.016);G.act('KeyE');for(let i=0;i<80;i++)G.state==='play'&&G.sim(.016)}")
    pg.wait_for_function("G.state==='travel'");time.sleep(1.2);print(T());pg.wait_for_function("G.state==='play'");print('floor',pg.evaluate('[G.W.depth,document.getElementById("trip").hidden,G.P.depth,G.warm.ms|0,JSON.parse(localStorage.getItem("hm.run")).depth,G.post.fin.uniforms.uFade.value]'))
    pg.evaluate("()=>G.act('Escape')");pg.click('#opt2',no_wait_after=True);pg.select_option('#q','1');pg.click('#back',no_wait_after=True);pg.click('#res',no_wait_after=True);time.sleep(1);print('after quality change',T());pg.wait_for_function("G.state==='play'");print('back',pg.evaluate('[G.W.depth,G.state]'))
run(f,int(sys.argv[1]) if len(sys.argv)>1 else 640,int(sys.argv[2]) if len(sys.argv)>2 else 360,0,128)
