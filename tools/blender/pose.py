import numpy as np,pickle
def rot(ax,t):
    x,y,z=ax;c,s=np.cos(t),np.sin(t);C=1-c;return np.array([[c+x*x*C,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,c+y*y*C,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,c+z*z*C]])
class Rig:
    def __init__(s): s.__dict__.update(pickle.load(open('/home/claude/art/rig.pkl','rb')))
    def mats(s,loc): # loc: bone name -> 3x3 local rotation (rest axes = model axes)
        M=[];
        for i,b in enumerate(s.BN):
            R=loc.get(b,np.eye(3));p=s.PAR[i];h=s.HEAD[i]
            if p<0:M.append((R,h-R@h))
            else:
                PR,Pt=M[p];M.append((PR@R,PR@(h-R@h)+Pt))
        return M
    def skin(s,X,W,M):
        o=np.zeros_like(X)
        for i,(R,t) in enumerate(M):
            w=W[:,i]
            if w.max()>0:o+=w[:,None]*(X@R.T+t)
        return o
    def curl(s,ang): # ang: finger->(mcp,pip,dip,spread) radians
        L={}
        for f,v in ang.items():
            for i in range(3):L[f+str(i+1)]=rot(s.AX[f],v[i])
            if len(v)>3:L[f+'1']=rot(s.n if f!='thumb' else s.a,v[3])@L[f+'1']
            if len(v)>4:L[f+'1']=rot(s.n,v[4])@L[f+'1']
        return L
