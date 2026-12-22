from browser import *
# menu -> opening -> floor 1; skipping it; Orrun falls -> the town again -> deeper. Everything must hand over cleanly
def f(pg):
    pg.set_default_timeout(280000);st=lambda:pg.evaluate("()=>[G.state,!!G.tale,G.W.depth,!!G.W.town,G.scene.children.filter(o=>o===G.W.group).length,G.renderer.info.memory.textures,G.renderer.info.memory.geometries,+G.post.fin.uniforms.uFade.value.toFixed(2),document.getElementById('skip').hidden]")
    run_=lambda:pg.evaluate("()=>{let n=0;const r=G.post.render;G.post.render=()=>{};while(G.tale&&!G.tale.over&&n++<4000){G.draw(1/30);if(n%25===0){G.renderer.setRenderTarget(null);const g=G.renderer.getContext();g.readPixels(0,0,1,1,g.RGBA,g.UNSIGNED_BYTE,new Uint8Array(4))}}G.post.render=r;G.draw(1/60);return n}")
    if part=='open':
        pg.evaluate("()=>{G.setFree();G.newRun()}");pg.wait_for_function("G.state==='tale'");print('opening',st());print('frames',run_());pg.wait_for_function("G.state==='play'");print('floor 1',st(),pg.evaluate("[G.P.wn,G.P.hp,G.vm.R.visible,G.foes.length,G.W.breakables.length>0,!!G.phys.w]"));pg.evaluate("()=>{for(let i=0;i<90;i++)G.sim(.016)}")
    if part=='skip':
        pg.evaluate("()=>{G.setFree();G.newRun()}");pg.wait_for_function("G.state==='tale'");time.sleep(1);pg.keyboard.press('Space');pg.wait_for_function("G.state==='play'");print('skipped',st())
    if part=='end':
        pg.evaluate("()=>{G.setFree();G.begin(true);G.P.depth=3;G.P.seed=5;G.build(3);const b=G.foes.find(e=>e.kind==='boss');G.damage(b,99999,{x:0,z:1},false,1);G.sim(.016)}");print('boss dead',st())
        pg.wait_for_function("G.state==='tale'");print('ending',st());run_();pg.wait_for_function("G.state==='end'");print('end screen',st(),pg.is_visible('#deeper'));pg.evaluate("()=>{G.draw(.016);G.P.depth=4;G.build(4);G.draw(.016)}");print('floor 4',st())
import sys
for part in (sys.argv[1:] or ['open','skip','end']): run(f,320,180,0,64,64)
