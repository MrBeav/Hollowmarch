import sys,json,numpy as np,mujoco
sys.path.insert(0,'.')
from myo_sim.build.compose import build_spec
m=build_spec('myofullbody')
m=m.compile() if hasattr(m,'compile') else m
d=mujoco.MjData(m);mujoco.mj_forward(m,d)
out={}
for g in range(m.ngeom):
    if m.geom_type[g]!=mujoco.mjtGeom.mjGEOM_MESH: continue
    k=m.geom_dataid[g];n=m.mesh(k).name
    if any(w in n for w in('logo','scene','corner','pyramid')):continue
    v=m.mesh_vert[m.mesh_vertadr[k]:m.mesh_vertadr[k]+m.mesh_vertnum[k]]@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g]
    f=m.mesh_face[m.mesh_faceadr[k]:m.mesh_faceadr[k]+m.mesh_facenum[k]]
    b=m.body(m.geom_bodyid[g]).name
    out[f'{b}|{n}|{g}']=(v.astype(np.float32),f.copy())
    print(b,n,len(v),v.min(0).round(2),v.max(0).round(2))
np.save('/home/claude/art/bones.npy',out,allow_pickle=True)
J={m.joint(i).name:(m.body(m.jnt_bodyid[i]).name,d.xanchor[i].tolist()) for i in range(m.njnt)}
json.dump({'joints':J,'bodies':{m.body(i).name:d.xpos[i].tolist() for i in range(m.nbody)}},open('/home/claude/art/joints.json','w'))
