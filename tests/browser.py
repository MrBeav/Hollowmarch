import sys,time,threading,http.server,functools,os
from playwright.sync_api import sync_playwright
H=functools.partial(http.server.SimpleHTTPRequestHandler,directory='game')
class Q(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k): super().__init__(*a,directory='game',**k)
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),Q);threading.Thread(target=srv.serve_forever,daemon=True).start()
def run(fn,w=960,h=540,q=1,tex=512):
    with sync_playwright() as p:
        b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
        pg=b.new_page(viewport={'width':w,'height':h})
        pg.on('console',lambda m:print('LOG',m.type,m.text[:1500]) if m.type in('error','warning') else None)
        pg.on('pageerror',lambda e:print('ERR',str(e)[:1500], (e.stack or '')[:600]))
        def r(route):
            u=route.request.url
            if 'three@0.180.0' in u: route.fulfill(path='node_modules/three/'+u.split('three@0.180.0/')[1],content_type='text/javascript')
            else: route.abort()
        pg.route('https://**',r)
        t=time.time();pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html?test=1&q={q}&tex={tex}')
        try: pg.wait_for_function('window.ready',timeout=240000)
        except Exception as e: print('not ready',pg.inner_text('#lt'))
        print('ready',round(time.time()-t,1));fn(pg);b.close()
def snap(pg,name,ui=True):
    if not ui: pg.evaluate("document.getElementById('hud').hidden=true")
    pg.screenshot(path=name,timeout=120000)
