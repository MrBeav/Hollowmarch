# a worn heraldic banner painted on scanned hessian -> game/assets/mat/banner_{c,n,r}.webp (1 wide, 2 tall)
import cv2,numpy as np
A='game/assets/mat/';rd=lambda k:cv2.imread(A+f'hessian_{k}.webp');W,H=1024,2048;rg=np.random.default_rng(3)
def tile(k):t=cv2.resize(rd(k),(1024,1024),interpolation=cv2.INTER_AREA);return np.vstack([t,t])
def nz(f,s):
    o=np.zeros((H,W),np.float32);a=1
    for i in range(5):o+=a*cv2.resize(np.random.default_rng(s+i).random((int(f*2*2**i)+2,int(f*2**i)+2)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC);a*=.5
    return (o-o.min())/(o.max()-o.min())
c=tile('c').astype(np.float32)/255;g=c.mean(2,keepdims=True);g=g/g.mean();base=np.array([.27,.37,.45],np.float32)*(.55+.45*g) # BGR sackcloth
S=4;m=np.zeros((H//1,W,3),np.float32);k=np.zeros((H,W),np.float32)
def paint(fn,col):
    q=np.zeros((H,W),np.uint8);fn(q);q=cv2.GaussianBlur(q,(0,0),1.6).astype(np.float32)/255;m[:]=m*(1-q[...,None])+np.array(col,np.float32)*q[...,None];k[:]=np.maximum(k,q)
red=(.13,.11,.36);gold=(.17,.42,.60);dk=(.10,.09,.13)
paint(lambda q:(cv2.rectangle(q,(0,0),(120,H),255,-1),cv2.rectangle(q,(W-120,0),(W,H),255,-1)),red);paint(lambda q:(cv2.rectangle(q,(136,0),(148,H),255,-1),cv2.rectangle(q,(W-148,0),(W-136,H),255,-1)),gold)
t=np.linspace(0,1,40);X0,X1,Y0,Y1=230,W-230,470,1290;cx=W//2;R=[(X1-(X1-cx)*(max(0,(v-.45)/.55)**2.1),Y0+(Y1-Y0)*v) for v in t];P=np.array([(X0,Y0),(X1,Y0)]+R[1:]+[(2*cx-x,y) for x,y in R[::-1]],np.int32)
sh=np.zeros((H,W),np.uint8);cv2.fillPoly(sh,[P],255,cv2.LINE_AA);my=Y0+360
def quad(x0,y0,x1,y1):
    def f(q):cv2.rectangle(q,(x0,y0),(x1,y1),255,-1);q[:]=np.minimum(q,sh)
    return f
paint(quad(X0,Y0,cx,my),red);paint(quad(cx,my,X1,Y1),red);paint(quad(cx,Y0,X1,my),gold);paint(quad(X0,my,cx,Y1),gold);paint(lambda q:cv2.polylines(q,[P],True,255,14,cv2.LINE_AA),dk);paint(lambda q:(cv2.line(q,(cx,Y0),(cx,Y1),255,9),cv2.line(q,(X0,my),(X1,my),255,9)),dk)
def horn(q,x,y,s): # Orrun's horned helm, the mark of the castle
    cv2.ellipse(q,(x,y),(int(42*s),int(54*s)),0,0,360,255,-1,cv2.LINE_AA);cv2.rectangle(q,(int(x-34*s),y),(int(x+34*s),int(y+66*s)),255,-1)
    for d in(-1,1):cv2.ellipse(q,(int(x+d*62*s),int(y-34*s)),(int(46*s),int(58*s)),0,*((60,250) if d>0 else (-70,120)),255,int(17*s),cv2.LINE_AA)
    cv2.rectangle(q,(int(x-26*s),int(y+2*s)),(int(x+26*s),int(y+14*s)),0,-1);cv2.rectangle(q,(int(x-4*s),int(y+14*s)),(int(x+4*s),int(y+52*s)),0,-1)
qx=(X0+cx)//2,(X1+cx)//2;paint(lambda q:(horn(q,qx[0],Y0+190,1.15),horn(q,qx[1]-22,my+150,1.0)),gold);paint(lambda q:(horn(q,qx[1],Y0+190,1.15),horn(q,qx[0]+22,my+150,1.0)),red)
wear=np.clip((nz(6,1)-.30)*2.4,0,1)*np.clip(1.25-(g[...,0]-1)*1.6,.2,1);a=(k*wear*.86)[...,None];o=base*(1-a)+(m*(.55+.45*g))*a
st=np.clip((nz(3,20)-.50)*3,0,1);dr=np.clip((cv2.resize(rg.random((3,90)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC)-.6)*2.2,0,1)*np.linspace(1,.3,H)[:,None]
o*=(1-.55*st-.32*dr)[...,None];o*=(.72+.28*np.clip(np.linspace(2.4,.3,H),0,1))[:,None,None]*(.8+.4*nz(4,40))[...,None]
cv2.imwrite(A+'banner_c.webp',np.clip(o*255,0,255).astype(np.uint8),[1,82] and [cv2.IMWRITE_WEBP_QUALITY,82]);cv2.imwrite(A+'banner_n.webp',tile('n'),[cv2.IMWRITE_WEBP_QUALITY,80]);cv2.imwrite(A+'banner_r.webp',cv2.resize(tile('r'),(512,1024)),[cv2.IMWRITE_WEBP_QUALITY,78]);cv2.imwrite('/tmp/b.jpg',cv2.resize(np.clip(o*255*1.0,0,255).astype(np.uint8),(512,1024)))
