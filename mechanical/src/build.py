"""Run with CadQuery 2.6.1 and Node. All lengths mm."""
import cadquery as cq
import json, subprocess, math, os
from pathlib import Path
from OCP.gp import gp_Trsf
from functools import lru_cache
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
VIEWER = ROOT / 'viewer'
OUT = ROOT / 'build'
PARTS = ROOT / 'cad' / 'parts'
ASSEMBLIES = ROOT / 'cad' / 'assemblies'
for directory in (OUT, PARTS, ASSEMBLIES):
    directory.mkdir(parents=True, exist_ok=True)

P=json.loads((SRC / 'params.json').read_text())
S=P['servo']
states=json.loads(subprocess.check_output(['node',str(SRC / 'rig.js')]))
silver='d8d5cf'; black='30323a'; orange='ff7628'; rubber='35373b'; cyan='23cee9'
parts=[]; meshes=[]
def box(x,y,z):
    return cq.Workplane().box(x,y,z).edges().fillet(min(.7,min(x,y,z)*.2)).val()
def ring(r,h,b=0):
    w=cq.Workplane('XY',origin=(0,0,-h/2)).circle(r)
    return (w.circle(b) if b else w).extrude(h).val()
def plate(points,t,holes=()):
    # XZ profile, extruded along -Y
    w=cq.Workplane('XZ',origin=(0,t/2,0)).polyline(points).close().extrude(t)
    for x,z,r in holes:
        w=w.cut(cq.Workplane('XZ',origin=(x,t/2+1,z)).circle(r).extrude(t+2))
    return w.val()
def add(group,name,shape,color,at=(0,0,0),rot=()):
    for axis,deg in rot:
        shape=shape.rotate((0,0,0),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis],deg)
    shape=shape.translate(at)
    if not shape.isValid() or shape.Volume()<=0: raise ValueError(name)
    parts.append((group,name,shape,color))
def disk(g,n,r,h,color,at,b=0):
    add(g,n,ring(r,h,b),color,at,[('x',-90)])
# Datum is mid-span between the two horn tips; positive Z is main output.
L,W,H,D=S['length'],S['width'],S['caseHeight'],S['span']
dx=L/2-S['axisOffset']
px,py=S['earPitch']
case=box(L,13.2,H).translate((dx,0,0))
for z in (-9,9):
    ear=cq.Workplane('XY',origin=(dx,0,z-1)).rect(L,W).extrude(2)
    for x in (-px/2,px/2):
        for y in (-py/2,py/2):
            ear=ear.cut(cq.Workplane('XY',origin=(dx+x,y,z-2)).circle(S['pilotD']/2).extrude(4))
    case=case.fuse(ear.val())
servoParts=[('HX08LCM',case,black)]
for s,h,cap in [(1,2,3),(-1,3,4)]:
    horn=cq.Workplane('XY').circle(S['hornD']/2).extrude(h)
    for x,y in [(1,0),(-1,0),(0,1),(0,-1)]:
        horn=horn.cut(cq.Workplane('XY',origin=(x*S['hornPCD']/2,y*S['hornPCD']/2,-1)).circle(1).extrude(h+2))
    z=D/2-2-h
    hub=horn.val().translate((0,0,z)).fuse(ring(cap/2,2).translate((0,0,D/2-1)))
    hub=hub.fuse(ring(3,z-H/2).translate((0,0,(z+H/2)/2)))
    if s<0: hub=hub.rotate((0,0,0),(1,0,0),180)
    servoParts.append(('horn',hub,orange))
def servo(g,pos,rot=(),out=None):
    for name,obj,c in servoParts:
        add(out if out and name=='horn' else g,name,obj,c,pos,rot)
def rail(g,a,b,r,color):
    v=cq.Vector(*b)-cq.Vector(*a)
    add(g,'rail',cq.Solid.makeCylinder(r,v.Length,cq.Vector(*a),v.normalized()),color)
X,Y,O,U,V,R,T=[P[k] for k in ('hipX','rollY','offset','thigh','shin','radius','tireWidth')]
def pivot(g,x,y,z,r,s):
    for i,(fac,col) in enumerate([(1,black),(.86,silver),(.64,'73787e'),(.52,'d6d7d4'),(.29,black),(.19,silver)]):
        disk(g,'race',fac*r,1.2,col,(x,y+s*i*1.15,z))
def beam(g,pts,r,c):
    for u,v in zip(pts,pts[1:]):rail(g,u,v,r,c)
def drill(work,holes):
    for x,z,r in holes:
        work=work.cut(cq.Solid.makeCylinder(r,8,(x,-4,z),(0,1,0)))
    return work.edges('not |Y').fillet(.42).val()
@lru_cache(None)
def link(profile):
    # Tangent cubic shoulders and a swept waist. Radius at each end independent.
    big,small,bow=P['profiles'][profile]
    upper='Upper' in profile
    front=profile.startswith('front')
    length=U if upper else V
    l=length
    m=(big+small)*.32
    x=bow
    path=(cq.Workplane('XZ',origin=(0,1,0)).moveTo(-big,0)
          .threePointArc((0,big),(big,0))
          .bezier([(big,-.28*l),(x+m,-.27*l),(x+m,-.52*l)],includeCurrent=True)
          .bezier([(x+m,-.76*l),(small,-.77*l),(small,-l)],includeCurrent=True)
          .threePointArc((0,-l-small),(-small,-l))
          .bezier([(-small,-.77*l),(x-m,-.76*l),(x-m,-.52*l)],includeCurrent=True)
          .bezier([(x-m,-.27*l),(-big,-.28*l),(-big,0)],includeCurrent=True)
          .close().extrude(2))
    holes=[(0,0,2.2),(0,-l,3.7 if upper else 4.1)]
    if upper:
        holes.extend([(x*.72,-l*.36,5.4 if front else 4.1),(x,-l*.57,4.2 if front else 3.3),(x*.6,-l*.76,3.0 if front else 2.5)])
        holes.extend((S['hornPCD']/2*math.cos(j*math.pi/2),S['hornPCD']/2*math.sin(j*math.pi/2),1.05) for j in range(4))
    else:
        holes.extend([(x*.84,-l*.35,2.9),(x,-l*.55,2.35),(x*.58,-l*.73,1.9)])
    return drill(path,holes)
@lru_cache(None)
def blade():
    w=(cq.Workplane('XZ',origin=(0,1.5,0)).moveTo(-62,28)
       .threePointArc((-64,35),(-56,39))
       .bezier([(-8,25),(-9,14),(30,62)],includeCurrent=True)
       .threePointArc((37,64),(41,57))
       .bezier([(37,33),(26,17),(19,-3)],includeCurrent=True)
       .threePointArc((1,-19),(-15,-12))
       .bezier([(-27,2),(-47,19),(-62,28)],includeCurrent=True)
       .close().extrude(3))
    return drill(w,[(-58,33,2),(35,58,2),(-38,25,4.8),(-22,18,6.1),(12,23,6.8),(23,39,5.3),(0,0,8)])
for s in (-1,1):
    y=s*23
    pts=[(-X,y,10),(-44,y,27),(-9,y,31),(45,y,44),(100,y,22)]
    beam('body',pts,3.6,black)
    beam('body',[(x,y,z+3.6) for x,y,z in pts],1,orange)
    beam('body',[(-X,y,0),(-35,y,-11),(48,y,-11),(X,y,0)],3.5,black)
    for j,(x,z) in enumerate([(-44,27),(-9,31),(45,44)]):
        rail('body',(x,y,z),(x-17,y,-8),2.1,silver)
        pivot('body',x,y,z,4,s)
    rail('body',(45,y,44),(X+24,s*18,22),3.5,silver)
for x,z in [(-X,4),(-44,27),(45,44),(X,4),(-35,-10),(48,-10)]:
    rail('body',(x,-23,z),(x,23,z),3,black)
add('body','tray',box(154,40,2),silver,(0,0,-9))
add('body','battery',box(70,35,21),black,(-38,0,2.5))
for x in (-60,-16):add('body','strap',box(5,36,1),orange,(x,0,13.5))
for z in (-4,6):add('body','pcb',box(65,36,2),'176952',(40,0,z))
add('body','sink',box(28,26,7),black,(39,0,10.5))
add('body','imu',box(13,12,3),'176952',(0,0,17))
for s in (-1,1):
    for x in (-35,-1):rail('body',(x,20*s,24),(x,20*s,35),2,black)
add('body','lidar_base',box(44,49,2),silver,(-18,0,36))
for r,h,z,c in [(19,8,31,black),(18,3,36.5,cyan),(19,22,49,rubber)]:
    add('body','lidar',ring(r,h),c,(-18,0,z+10))
# Front points +X. Roll servo bridges to pitch via two rotating side cheeks.
for f in (1,-1):
  for s in (1,-1):
    n=('F' if f>0 else 'H')+('L' if s>0 else 'R')
    g=n+'roll'; a=n+'upper'; b=n+'lower'; w=n+'wheel'
    add('body','roll_mount',box(24,5,19),black,(f*X,s*24,0))
    for j in (-1,1):
        rail('body',(f*X+j*10,s*23,20),(f*X+j*10,s*25,4),2,black)
    servo('body',(f*X,s*Y,0),[('z',-s*90),('y',90)])
    for k in (-1,1):
        add(g,'roll_fork',box(2,O,13),silver,(k*18,s*O/2,0))
    servo(g,(0,s*O,0),[('x',-90),('y',-90)])
    add(g,'roll_crossbar',box(36,12,2),silver,(0,s*O,18))
    for j in (-1,1):
        add(g,'pitch_mount',box(7,12,18),black,(j*13.5,s*O,8))
    if f>0:
        # Raised outboard cheek and two triangulated stays
        y=s*(O+23)
        crest=blade()
        add(g,'scapula',crest,silver,(0,y,0))
        disk(g,'collar',18,3,orange,(0,y+s*2,0),8)
        pivot(g,0,y+s*4,0,16,s)
        for x,z in [(35,58),(-58,33)]:
            pivot(g,x,y+s*2,z,4.5,s)
            rail(g,(x,y,z),(x,s*(O-7),z),3,black)
            rail(g,(x,s*(O-7),z),(0,s*O,18),3.2,black)
        beam(g,[(35,y,58),(0,y,50),(-58,y,33)],2.2,black)
        beam(g,[(35,y,60),(0,y,52),(-58,y,35)],1,orange)
        rail(g,(35,y,58),(0,s*(O-1),20),2.4,silver)
    else:
        pivot(g,0,s*(O+21),0,11,s)
    for k in (-1,1):
        shoulder=link('frontUpper' if f>0 else 'rearUpper')
        add(a,'cheek',shoulder,silver,(0,k*18,0))
        disk(a,'trim',14 if f>0 else 10,1.5,orange,(0,k*19.75,0),7)
        add(a,'knee_tab',box(12,2,6),black,(0,k*11,-U+18))
    add(a,'bridge',box(13,34,3),silver,(0,0,-U+22.5))
    servo(a,(0,0,-U),[('x',-90),('y',-90)])
    for k in (-1,1):
        add(b,'shin',link('frontShin' if f>0 else 'rearShin'),silver,(0,k*15.9,0))
        disk(b,'carrier',7.2,1.8,orange,(0,k*17.8,-V),3)
    pivot(b,0,s*20,0,9,s)
    pivot(b,0,-s*20,0,8,-s)
    pivot(b,0,s*19,-V,7,s)
    beam(a,[(0,s*14,-6),(12,s*14,-24),(11,s*14,-50),(0,s*14,-U)],1.4,orange)
    rail(b,(0,-s*15,0),(0,-s*15,-V),1.7,orange)
    add(b,'motor_envelope',box(12,32,12),black,(0,-s*35,-V))
    tire=cq.Workplane('XY').circle(R-1.5).circle(R-10).extrude(T).edges('%CIRCLE').fillet(1.5).val().translate((0,0,-T/2))
    add(w,'tire',tire,rubber,rot=[('x',90)])
    disk(b,'motor_mount',9,5,silver,(0,-s*22,-V))
    disk(b,'encoder',7,4,black,(0,-s*50,-V))
    disk(b,'encoder_trim',5,1.5,'51555a',(0,-s*52,-V))
    disk(w,'rim',R-10,T-1,silver,(0,0,0),R-13)
    disk(w,'hub',R-13,T-5,'626971',(0,0,0))
    disk(w,'lip',R-15,2.5,black,(0,s*(T/2-2),0),R-17)
    disk(w,'hubcap',R-17,3.5,silver,(0,s*(T/2-.6),0))
    disk(w,'axle',4,38,black,(0,0,0))
    for j in range(20):
        for side in (-1,1):
            add(w,'tread',cq.Solid.makeBox(6,T/2-.5,2.4,(-3,side*T/4-T/4+.25,R-2.4)),rubber,rot=[('y',18*j+side*2.6)])
# Three neck axes and open jaws
servo('body',(102,0,27),[('z',180)])
servo('yaw',(29,0,5),[('z',180),('x',-90)])
servo('nod',(28,0,0),[('z',90),('y',90)])
for s in (-1,1):
    rail('body',(X,s*20,19),(104,s*9,26),3,silver)
    rail('yaw',(0,0,s*18),(10,s*12,5+s*12),3,silver)
    rail('yaw',(10,s*12,5+s*12),(22,s*12,5+s*8),3,silver)
    rail('nod',(28,s*18,0),(28,s*9,0),3,black)
    rail('nod',(0,s*18,0),(28,s*18,0),3.5,black)
    add('nod','horn_arm',cq.Workplane('XZ',origin=(0,1,0)).moveTo(0,5).lineTo(25,6.5).threePointArc((28.5,3),(25,-.5)).lineTo(0,-5).threePointArc((-5,0),(0,5)).close().extrude(2).val(),orange,(0,s*22,0))
    pivot('nod',0,s*22,0,3.8,s)
    rail('head',(17,0,0),(18,s*18,0),3,orange)
    add('head','jaw',cq.Workplane(obj=plate([(-4,9),(6,15),(48,12),(71,4),(70,1),(34,4),(21,-10),(67,-13),(67,-17),(5,-14),(-5,-4)],3,
        [(13,-5,3),(22,4,3.5),(34,8,1.7)])).edges('|Y').fillet(1.25).val(),silver,(0,s*20,0))
    ear=plate([(8,12),(38,12),(7,44),(4,44)],3,[(9,40,1.3)])
    ear=ear.cut(plate([(12,18),(27,18),(10,35)],5))
    ear=cq.Workplane(obj=ear).edges('|Y').fillet(.95).val()
    add('head','ear',ear,silver,(0,s*17,0))
    rail('head',(7,s*17,12),(48,s*17,9),3,black)
    pivot('head',3,s*22,3,5,s)
    rail('head',(15,s*19,1),(27,s*19,11),2.5,black)
    beam('head',[(6,s*17,14),(-12,s*17,14),(-23,s*15,9)],1.2,orange)
rail('head',(36,-19,0),(36,19,0),3,black)
for x,r,h,c in [(44,10,26,black),(58,8,3,'445461'),(60,6.8,2,cyan),(61,4,1,'075f80')]:
    add('head','camera',ring(r,h),c,(x,0,-3),[('y',90)])
def assembly(pose):
    asm=cq.Assembly(name='WheeledQuadruped')
    for i,(g,n,obj,c) in enumerate(parts):
        tr=gp_Trsf(); tr.SetValues(*states[pose]['M'][g][:12])
        asm.add(obj,loc=cq.Location(tr),name=f'{g}_{n}_{i}',color=cq.Color(*[int(c[j:j+2],16)/255 for j in (0,2,4)]))
    return asm
assert sum(n=='HX08LCM' for g,n,o,c in parts)==15
for key in P['profiles']:
    obj=link(key)
    assert obj.isValid() and len(obj.Solids())==1
    if not os.getenv('PREVIEW'):cq.exporters.export(obj,str(PARTS / (key+'.step')))
if not os.getenv('PREVIEW'):cq.exporters.export(blade(),str(PARTS / 'scapula.step'))
for pose in ([] if os.getenv('PREVIEW') else states):
    model=assembly(pose)
    from itertools import combinations
    cases=[(name,ch.obj.located(ch.loc)) for name,ch in model.objects.items() if 'HX08LCM' in name]
    assert len(cases)==15
    for (n1,o1),(n2,o2) in combinations(cases,2):
        if (o1.Center()-o2.Center()).Length<48:
            v=o1.intersect(o2).Volume()
            if v>1e-4: raise ValueError((pose,n1,n2,v))
    if pose=='prowl':
        module=cq.Assembly(name='FrontLeft')
        for name,ch in model.objects.items():
            if name.startswith('FL') or (name.startswith(('body_HX','body_horn','body_roll_mount')) and ch.obj.Center().x>60 and ch.obj.Center().y>25):
                module.add(ch.obj,name=name,color=ch.color,loc=ch.loc)
        module.export(str(ASSEMBLIES / 'front-left.step'))
    model.export(str(ASSEMBLIES / (pose+'.step')))
    print(pose,flush=True)
for g,n,obj,c in parts:
    points,tri=obj.tessellate(.12,.25)
    meshes.append([g,n,c,[round(x,3) for pt in points for x in pt.toTuple()],[i for t in tri for i in t]])
html=(VIEWER / 'viewer.tpl').read_text()
for key,data in [('LIB',(VIEWER / 'vendor' / 'three.min.js').read_text()),('RIG',(SRC / 'rig.js').read_text()),('DATA',json.dumps(meshes,separators=(',',':'))),('PARAM',json.dumps(P))]:
    html=html.replace('@@'+key+'@@',data)
(OUT / 'index.html').write_text(html)
(OUT / 'poses.json').write_text(json.dumps(states,indent=2))
