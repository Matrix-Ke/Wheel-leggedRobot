"""Use the original HX-08LCM B-reps as shared STEP instances and viewer meshes."""
import hashlib, os, shutil, tempfile
import json
from pathlib import Path
import cadquery as cq
from OCP.gp import gp_Trsf


def _import_step(source: Path):
    """Import STEP robustly on Windows even when parent folders contain non-ASCII characters."""
    try:
        rel = os.path.relpath(source)
        if rel.isascii() and Path(rel).is_file():
            return cq.importers.importStep(rel)
    except ValueError:
        pass
    path_str = str(source)
    if path_str.isascii():
        return cq.importers.importStep(path_str)
    with tempfile.TemporaryDirectory(prefix='hx08_') as tmp:
        tmp_step = Path(tmp) / 'HX-08LCM.stp'
        shutil.copyfile(source, tmp_step)
        return cq.importers.importStep(str(tmp_step))


def matrix(loc):
    t = loc.wrapped.Transformation()
    return [t.Value(i,j) for i in range(1,4) for j in range(1,5)] + [0,0,0,1]


def _export_step(asm, dest_path: Path):
    """Export STEP robustly on Windows even when parent folders contain non-ASCII characters."""
    try:
        rel = os.path.relpath(dest_path)
        if rel.isascii():
            asm.export(rel)
            return
    except ValueError:
        pass
    path_str = str(dest_path)
    if path_str.isascii():
        asm.export(path_str)
        return
    with tempfile.TemporaryDirectory(prefix='hx08_out_') as tmp:
        tmp_step = Path(tmp) / dest_path.name
        asm.export(str(tmp_step))
        shutil.copyfile(tmp_step, dest_path)


def generate(path, dest, mounts, parts, states, meshes):
    source = Path(path)
    digest = hashlib.sha256(source.read_bytes()).hexdigest()
    if digest != '5316d73fc874acca399bdc2ac98f18ce36c7543775c663183b97381596be50d7':
        raise ValueError('Check STEP revision, datum and solid order before substitution')
    solids = _import_step(source).val().Solids()
    assert len(solids) == 28 and len(mounts) in (15, 19)
    # Use the original assembly coordinates without baking transforms into its surfaces.
    a, b = [solids[i].BoundingBox() for i in (25,27)]
    assert abs(a.center.x-b.center.x)<1e-5 and abs(a.center.y-b.center.y)<1e-5
    z = (solids[2].BoundingBox().center.z+solids[5].BoundingBox().center.z)/2
    origin = cq.Location(cq.Vector(-a.center.x,-a.center.y,-z))
    palette = [('case',[0,1,15],'353e48'), ('insert',list(range(2,10)),'c0955e'),
               ('bolt',list(range(10,14)),'abb4bc'), ('motor',[14],'949fa9'),
               ('board',[16],'236252'), ('socket',list(range(17,25)),'e4e2da'),
               ('rear',[25],'f27c26'), ('bearing',[26],'abb4bc'), ('output',[27],'f27c26')]
    assert sorted(i for _,ids,_ in palette for i in ids)==list(range(28))
    geometry = {}
    instances = []
    for label,ids,color in palette:
        shape = cq.Compound.makeCompound([solids[i] for i in ids])
        points,tri = shape.tessellate(.06,.29)
        geometry[label] = [[round(x,4) for p in points for x in p.toTuple()], [i for t in tri for i in t]]
        for mnt in mounts:
            parent,pos,rotation,child = mnt[:4]
            child_pos = mnt[4] if len(mnt) > 4 else (0,0,0)
            moving = label in ('output','rear')
            group = child if moving else parent
            loc = origin
            for axis,deg in rotation:
                loc = cq.Location(cq.Vector(), cq.Vector(*{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis]),deg)*loc
            loc = cq.Location(cq.Vector(*(child_pos if moving else pos)))*loc
            instances.append((group,child,label,shape,color,loc))
            meshes.append([group,'OEM_'+label,color,label,matrix(loc),child])
    for pose in states.values():
        for mnt in mounts:
            parent,pos,rotation,child = mnt[:4]
            child_pos = mnt[4] if len(mnt) > 4 else (0,0,0)
            def world(g,xyz):
                m=pose['M'][g]
                return cq.Vector(*[sum(m[i+j]*v for j,v in enumerate((*xyz,1))) for i in (0,4,8)])
            assert (world(parent,pos)-world(child,child_pos)).Length < 1e-6
    def add(asm,group,name,obj,color,loc):
        tr=gp_Trsf()
        tr.SetValues(*states['prowl']['M'][group][:12])
        asm.add(obj,loc=cq.Location(tr)*loc,name=name,
                color=cq.Color(*[int(color[j:j+2],16)/255 for j in (0,2,4)]))
    for leg,file in ([] if os.getenv('HX08_MESH_ONLY') else [(True,'front-left'),(False,'prowl')]):
        asm=cq.Assembly(name='FrontLeft' if leg else 'WheeledQuadruped')
        for i,(g,n,obj,c) in enumerate(parts):
            if n.endswith('_fov'): continue
            # In OEM pages the original HX-08LCM B-reps replace the coarse
            # servo/cap/horn placeholders; retain the robot structure and
            # non-servo hardware envelopes only.
            if n in ('HX08LCM','horn','HX08LCM_bracket_envelope','HX08LCM_cable_envelope'): continue
            if leg and not (g.startswith('FL') or n.startswith('fix_FL') or (n=='roll_mount' and obj.Center().x>0 and obj.Center().y>0)): continue
            add(asm,g,f'{g}_{n}_{i}',obj,c,cq.Location())
        for g,joint,label,obj,c,loc in instances:
            if leg and not joint.startswith('FL'): continue
            add(asm,g,f'HX08LCM_{joint}_{label}',obj,c,loc)
        _export_step(asm, dest/(file+'.step'))
        print(file, len(asm.objects), flush=True)
    (dest/'source.json').write_text(json.dumps(dict(sha256=digest,source=source.name,
        datum=[a.center.x,a.center.y,z],joints=[m[3] for m in mounts],groups=palette),ensure_ascii=False,indent=2),encoding='utf-8')
    return geometry
