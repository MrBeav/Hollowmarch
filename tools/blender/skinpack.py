import cv2,numpy as np,sys
O='/home/claude/hollowmarch/game/assets/arms/'
c=cv2.imread('skin_c.png')[:,:,:3];n=cv2.imread('skin_n.png')[:,:,:3];r=cv2.imread('skin_r.png')[:,:,:3];h=cv2.imread('hair.png',cv2.IMREAD_UNCHANGED);print(c.shape,h.shape)
if h.shape[0]!=c.shape[0]:h=cv2.resize(h,(c.shape[1],c.shape[0]),interpolation=cv2.INTER_AREA)
# hair.png was drawn top-down like the bake (row 0 = v 1); premultiplied
al=h[:,:,3:]/255.;sm=lambda x:np.where(x<=.0031308,x*12.92,1.055*x**(1/2.4)-.055);k=(sm(np.array([.022,.035,.055]))*255)
c=(c*(1-al)+k*al).astype(np.uint8);r[:,:,0]=0
# hide the empty space so mipmaps do not bleed black at the seams
m=(c.sum(2)==0);c[m]=np.median(c[~m],axis=0)
f=lambda n_,im,q:cv2.imwrite(O+n_,im,[cv2.IMWRITE_WEBP_QUALITY,q])
f('skin_c.webp',c,90);f('skin_n.webp',n,90);f('skin_r.webp',r,86)
w=cv2.imread('wound.png');f('wound.webp',w,92);cv2.imwrite(O+'woundid.png',cv2.imread('woundid.png',0))
