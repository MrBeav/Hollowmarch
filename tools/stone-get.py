import json,urllib.request,concurrent.futures as cf,os
J={'rough_block_wall':'4k','sandstone_blocks_08':'2k','large_sandstone_blocks_01':'2k'}
def one(a):
    u,f=a
    if os.path.exists(f):return f
    d=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'hollowmarch'}),timeout=300).read();open(f,'wb').write(d);return f+' '+str(len(d)>>20)
T=[]
for n,r in J.items():
    f=json.load(urllib.request.urlopen(urllib.request.Request(f'https://api.polyhaven.com/files/{n}',headers={'User-Agent':'hollowmarch'})))
    for k,o in (('Diffuse','c'),('nor_gl','n'),('arm','r'),('Displacement','h')):
        q=f.get(k) or f.get({'arm':'ARM'}.get(k,k))
        if not q:print('no',n,k,list(f));continue
        x=q[r].get('png' if k in('nor_gl','Displacement') and r=='2k' else 'jpg') or q[r]['png'];T.append((x['url'],f'src/{n}_{o}.'+x['url'].split('.')[-1]))
for r in cf.ThreadPoolExecutor(6).map(one,T):print(r,end=' | ')
