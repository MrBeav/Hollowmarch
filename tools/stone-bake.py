# Poly Haven scans -> game textures: colour matched to the reference tiles, height stretched, maps packed.  c: colour   n: normal x, normal y, height   r: occlusion, roughness
import cv2,numpy as np,os,glob
U='/mnt/user-data/uploads/'; s3=cv2.imread(U+'c616d665-image.webp'); s1=cv2.imread(U+'26fedfe9-image.webp')
R={'wall':s3[30:484,30:484],'floor':s3[30:484,541:994],'stone':s3[620:900,60:460],'wood':s1[380:645,380:645]}
lab=lambda b:cv2.cvtColor(b.astype(np.float32)/255,cv2.COLOR_BGR2LAB)
rd=lambda n,k,f=1:cv2.imread(glob.glob(f'src/{n}_{k}.*')[0],f)
#        source, size, reference, brightness, colour kept from the scan
VAR={'wall':(6.5,.92),'floor':(3.2,.9),'drum':(4.5,.9)}
import sys
J={'wall':(sys.argv[1] if len(sys.argv)>1 else 'rough_block_wall',4096,'wall',1.0,.55),'floor':('japanese_stone_wall',4096,'floor',1.0,.7),'cobble':('mossy_cobblestone',2048,'floor',.95,.6),'vault':('castle_brick_01',2048,'wall',.92,.5),'drum':('medieval_blocks_03',2048,'stone',.92,.7),'carved':('rock_surface',2048,'stone',.95,.7),'wood':('medieval_wood',2048,'wood',1.0,.5)}
for k,(n,S,rf,br,keep) in J.items():
    c,nm,arm=[cv2.resize(rd(n,q),(S,S),interpolation=cv2.INTER_AREA) for q in 'cnr'];h=rd(n,'h',cv2.IMREAD_UNCHANGED);h=h if h.ndim==2 else h[...,0];h=cv2.resize(h.astype(np.float32),(S,S),interpolation=cv2.INTER_AREA)
    if k=='wood':
        c,arm,h=[np.rot90(q).copy() for q in(c,arm,h)];nm=np.rot90(nm).copy();x,y=nm[...,2].copy(),nm[...,1].copy();nm[...,2]=255-y;nm[...,1]=x
    
    if h[::8,::8].std()<1e-3: # no height supplied: joints are where occlusion gathers, plus a little grain from the colour
        ao=cv2.GaussianBlur(arm[...,2].astype(np.float32),(0,0),3);g=cv2.cvtColor(c,cv2.COLOR_BGR2GRAY).astype(np.float32);h=ao*1.0+(g-cv2.GaussianBlur(g,(0,0),24))*.5
    a,b=np.percentile(h[::8,::8],[.7,99.5]);h=np.clip((h-a)/(b-a),0,1);hh=.08+.9*h
    L=lab(c);T=lab(cv2.resize(R[rf],(512,512)));Lm=cv2.resize(L,(512,512),interpolation=cv2.INTER_AREA)
    big=cv2.resize(cv2.GaussianBlur(np.tile(Lm,(3,3,1)),(0,0),70)[512:1024,512:1024],(S,S)); L=L-(big-Lm.mean((0,1)))*.45 # even out light and dark areas so the repeat is hard to spot
    for i in range(3):
        m,s=Lm[...,i].mean(),Lm[...,i].std()+1e-3;tm,ts=T[...,i].mean(),T[...,i].std();g=np.clip(ts/s,.7,1.5) if i==0 else np.clip(ts/s,.25,1.3);g=g*(1-keep*.35)+keep*.35;L[...,i]=(L[...,i]-m)*g+(tm*br if i==0 else tm)
    if k in VAR: # every stone its own shade, as in the reference
        z=1024;q=cv2.resize(h,(z,z),interpolation=cv2.INTER_AREA);q=cv2.GaussianBlur(q,(0,0),1.5);lo=cv2.GaussianBlur(np.tile(q,(3,3)),(0,0),38)[z:2*z,z:2*z];m=((q>lo*VAR[k][1])&(q>.18)).astype(np.uint8);m=cv2.erode(m,np.ones((5,5),np.uint8),iterations=2);nl,lb=cv2.connectedComponents(m)
        d,ix=cv2.distanceTransformWithLabels(1-m,cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_CCOMP);f=np.zeros(ix.max()+1,int);f[ix[m>0]]=lb[m>0]
        for side in range(2): # stones that run over the edge keep one shade
            a0,b0=(lb[0],lb[-1]) if side==0 else (lb[:,0],lb[:,-1])
            for p,r_ in zip(a0,b0):
                if p and r_ and p!=r_:lb[lb==r_]=p;f[f==r_]=p
        F=f[ix];rg=np.random.default_rng(4);T3=np.stack([rg.normal(0,VAR[k][0],nl+1),rg.normal(0,VAR[k][0]*.12,nl+1),rg.normal(-.3,VAR[k][0]*.3,nl+1)],1);sh=cv2.GaussianBlur(T3[F].astype(np.float32),(0,0),2.5);L+=cv2.resize(sh,(S,S));print(k,'stones',nl)
    # grime sits low, wear shows high
    L[...,0]*=.62+.38*np.clip(hh/.55,0,1)**.8;L[...,0]=np.clip(L[...,0],1,70);o=np.clip(cv2.cvtColor(L.astype(np.float32),cv2.COLOR_LAB2BGR)*255,0,255).astype(np.uint8)
    N=np.dstack([(hh*255).astype(np.uint8),nm[...,1],nm[...,2]]);A=np.dstack([np.zeros((S,S),np.uint8),arm[...,1],arm[...,2]])
    for z in ([4096,2048] if S==4096 else [2048]):
        t='4' if z==4096 else '';q=lambda i:i if z==S else cv2.resize(i,(z,z),interpolation=cv2.INTER_AREA)
        cv2.imwrite(f'out/{k}{t}_c.webp',q(o),[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite(f'out/{k}{t}_n.webp',q(N),[cv2.IMWRITE_WEBP_QUALITY,84]);
        if z==2048:cv2.imwrite(f'out/{k}_r.webp',cv2.resize(A,(1024,1024),interpolation=cv2.INTER_AREA),[cv2.IMWRITE_WEBP_QUALITY,80])
    cv2.imwrite(f'out/p_{k}.jpg',cv2.resize(np.hstack([o,o]),(620,310),interpolation=cv2.INTER_AREA))
P=[cv2.imread(f'out/p_{k}.jpg') for k in J]+[cv2.resize(np.hstack([R['wall'],R['floor'][:454,:454]]),(620,310)),np.zeros((310,620,3),np.uint8)]
cv2.imwrite('/tmp/p.png',np.vstack([np.hstack(P[i:i+3]) for i in(0,3,6)]))
