"""Scan the assembled preview meshes. Requires numpy, python-fcl and Node.js."""
import json, subprocess, sys
from pathlib import Path
from collections import Counter
import fcl
import numpy as np

src=Path(__file__).resolve().parent
folder=Path(sys.argv[1])
html=(folder/'index.html').read_text(encoding='utf-8')
params=json.JSONDecoder().raw_decode(html.rsplit('const P=',1)[1])[0]
data=json.JSONDecoder().raw_decode(html.split(', meshes=',1)[1])[0]
frames=json.loads(subprocess.check_output(['node',str(src/'travel.js'),*sys.argv[2:],*(['--fit'] if params.get('fitted') else [])]))
groups=list(frames[0]['M'])
names=[]; objects=[]; bounds=[]; parents=[]; joints=[]
for i,(group,name,c,v,f,*tail) in enumerate(data):
    if name.endswith('_fov') or name=='tread':continue
    if name=='tire':
        # Enclose every tread phase with an outer swept annulus, including tread corners.
        n=96; t=np.arange(n)*2*np.pi/n
        radius=np.hypot(params['radius'],3)/np.cos(np.pi/n)
        v=np.concatenate([np.column_stack((r*np.cos(t),np.full(n,y),r*np.sin(t)))
                          for y in (-params['tireWidth']/2,params['tireWidth']/2)
                          for r in (params['radius']-10,radius)])
        f=[]
        for l,r in [(0,1),(1,3),(3,2),(2,0)]:
            for k in range(n):
                j=(k+1)%n
                f.extend([[l*n+k,l*n+j,r*n+j],[l*n+k,r*n+j,r*n+k]])
        name='wheel_sweep'
    if tail:
        transform=np.asarray(f).reshape(4,4)
        v,f=params['oem'][v]
        v=np.asarray(v).reshape(-1,3)@transform[:3,:3].T+transform[:3,3]
    else:
        v=np.asarray(v,dtype='d').reshape(-1,3)
    f=np.asarray(f,dtype=np.int32).reshape(-1,3)
    m=fcl.BVHModel()
    m.beginModel(len(f),len(v));m.addSubModel(v,f);m.endModel()
    names.append(f'{group}.{name}.{i}')
    joints.append(tail[0] if tail else '')
    parents.append(groups.index(group))
    objects.append(fcl.CollisionObject(m))
    bounds.append([v.min(0),v.max(0)])
bounds=np.array(bounds);center=bounds.mean(1);half=(bounds[:,1]-bounds[:,0])/2
parents=np.asarray(parents)
# Precompute pairs for each group, broad phase in the first group's coordinates.
indices=[np.where(parents==g)[0] for g in range(len(groups))]
pairs=[]
for a,A in enumerate(indices):
    for b,B in enumerate(indices[a:],a):
        ii,jj=np.repeat(A,len(B)),np.tile(B,len(A))
        keep=[i<j if a==b else True for i,j in zip(ii,jj)]
        keep=np.array(keep)&np.array([not (joints[i] and joints[i]==joints[j]) for i,j in zip(ii,jj)])
        if keep.any(): pairs.append((a,b,ii[keep],jj[keep],B))
req=fcl.CollisionRequest(num_max_contacts=1)
cache={}; hits=Counter()
# Rigid group boxes in world coordinates exclude distant pairs cheaply.
group_lo=np.array([bounds[I,0].min(0) for I in indices])
group_hi=np.array([bounds[I,1].max(0) for I in indices])
gc=(group_lo+group_hi)/2; gh=(group_hi-group_lo)/2

def scan(state):
    M=np.array([state['M'][g] for g in groups]).reshape(-1,4,4)
    for o,g in zip(objects,parents):
        o.setTransform(fcl.Transform(M[g,:3,:3],M[g,:3,3]))
    world=(M[:,:3,:3]@gc[...,None])[...,0]+M[:,:3,3]
    span=(np.abs(M[:,:3,:3])@gh[...,None])[...,0]
    near=(np.abs(world[:,None]-world[None,:]) <= span[:,None]+span[None,:]).all(2)
    contacts=[]
    for a,b,ii,jj,B in pairs:
        if not near[a,b]:continue
        R=M[a,:3,:3].T@M[b,:3,:3]
        T=M[a,:3,:3].T@(M[b,:3,3]-M[a,:3,3])
        key=(a,b,np.round(np.column_stack((R,T)),8).tobytes())
        if key not in cache:
            lo=center[B]@R.T+T; ext=half[B]@np.abs(R.T)
            # Touching faces may be reported. Confirm suspect contacts with solid geometry.
            left=np.empty_like(center);right=np.empty_like(center)
            left[B]=lo-ext;right[B]=lo+ext
            keep=((bounds[ii,1]-left[jj]>.001)&(right[jj]-bounds[ii,0]>.001)).all(axis=1)
            events=[]
            for i,j in zip(ii[keep],jj[keep]):
                if fcl.collide(objects[i],objects[j],req,fcl.CollisionResult()):
                    events.append((names[i],names[j]))
            cache[key]=events
        if a!=b:contacts.extend(cache[key])
        elif k==0:static.extend(cache[key])
    return contacts

static=[]
for k,frame in enumerate(frames):
    if 'M' not in frame:continue
    frame['contacts']=scan(frame)
    hits.update(frame['contacts'])
    del frame['M']
    if k%200==0:print(k,len(cache),flush=True)
out=folder/('axes' if '--axes' in sys.argv else ('presets' if '--presets' in sys.argv else 'sweep'))
out.with_suffix('.static.tsv').write_text(''.join(f'{i}\t{j}\n' for i,j in static),encoding='utf-8')
out.with_suffix('.json').write_text(json.dumps(frames,separators=(',',':')),encoding='utf-8')
out.with_suffix('.tsv').write_text(''.join(f'{n}\t{i}\t{j}\n' for (i,j),n in hits.most_common()),encoding='utf-8')
print('contacts',len(hits))
