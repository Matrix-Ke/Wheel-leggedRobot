"""Run with CadQuery 2.6.1 and Node. All lengths mm."""
import cadquery as cq
import hx08
import wonderduck_parts as wd_parts
import json, subprocess, math, os, sys
from pathlib import Path
from OCP.gp import gp_Trsf
from functools import lru_cache
SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
VIEWER = ROOT / 'viewer'
OUT = ROOT / 'build'
DEFAULT_HX08_STEP = ROOT / 'cad' / 'vendor' / 'HX-08LCM.stp'
fit = bool(os.getenv('HX08_FIT'))
oem_flag = bool(os.getenv('HX08_OEM'))
oem = os.getenv('HX08_STEP')
if oem and oem.strip().lower() in ('1', 'true', 'auto'):
    oem = None
    oem_flag = True
if (fit or oem_flag) and not oem:
    if not DEFAULT_HX08_STEP.is_file():
        raise FileNotFoundError(
            f'Bundled HX-08LCM STEP not found at {DEFAULT_HX08_STEP}; set HX08_STEP to override'
        )
    oem = str(DEFAULT_HX08_STEP)
elif oem and not Path(oem).is_file():
    raise FileNotFoundError(
        f'HX08_STEP not found: {oem} (bundled default: {DEFAULT_HX08_STEP})'
    )
mounts = []
if oem:
    OUT = OUT / ('hx-fit' if fit else 'hx-oem')
PARTS = ROOT / 'cad' / 'parts'
ASSEMBLIES = ROOT / 'cad' / 'assemblies'
for directory in (OUT, PARTS, ASSEMBLIES):
    directory.mkdir(parents=True, exist_ok=True)

P=json.loads((SRC / 'params.json').read_text(encoding='utf-8'))
S=P['servo']
P['fitted']=fit
states=json.loads(subprocess.check_output(['node',str(SRC / 'rig.js')]))
layout=json.loads(subprocess.check_output([sys.executable,'-X','utf8',str(SRC / 'layout_check.py')]))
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
    if fit and group=='head' and not name.startswith('fix_'):
        at=(at[0]+P['fixture']['headExtension'],*at[1:])
    for axis,deg in rot:
        shape=shape.rotate((0,0,0),{'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}[axis],deg)
    shape=shape.translate(at)
    if not shape.isValid() or shape.Volume()<=0: raise ValueError(name)
    parts.append((group,name,shape,color))
def disk(g,n,r,h,color,at,b=0):
    add(g,n,ring(r,h,b),color,at,[('x',-90)])
# Datum is midway between the mounting ears; positive Z is main output.
L,W,H,D=S['length'],S['width'],S['caseHeight'],S['span']
MFG=P.get('manufacturing',{})
HARD=P.get('hardware',{})
LINK_T=MFG.get('linkThickness',2.0)
case,discs=hx08.envelope(S)
upper_sep,shin_sep=hx08.stack(P)
adapters=hx08.knee_adapters(P)
bracketEnvelope=S.get('bracket',{}).get('size',[36.3,20,18])
conn=S.get('connector',{'ports':[[1.54,6.0,-6.9],[1.54,-6.0,-6.9]],'opening':[5.7,3.3],'plugBendProjectionMm':9.5})
proj=conn.get('plugBendProjectionMm',9.5)
ow,oh=conn.get('opening',[5.7,3.3])
cableEnvelope=cq.Compound.makeCompound([
    cq.Solid.makeBox(ow,proj,oh,cq.Vector(px-ow/2,py if py>0 else py-proj,pz-oh/2))
    for px,py,pz in conn['ports']
])
servoParts=[('HX08LCM',case,black),('HX08LCM_bracket_envelope',box(*bracketEnvelope),'9aa7b0'),('HX08LCM_cable_envelope',cableEnvelope,'23cee9')]
servoParts.extend(('horn',disc,orange) for disc in discs)
def servo(g,pos,rot,out,child_pos=(0,0,0)):
    if oem:
        mounts.append((g,pos,rot,out,child_pos))
        return
    for name,obj,c in servoParts:
        if name=='horn':
            add(out,name,obj,c,child_pos,rot)
        else:
            add(g,name,obj,c,pos,rot)
def rail(g,a,b,r,color):
    v=cq.Vector(*b)-cq.Vector(*a)
    add(g,'rail',cq.Solid.makeCylinder(r,v.Length,cq.Vector(*a),v.normalized()),color)
X,Y,O,U,V,R,T=[P[k] for k in ('hipX','rollY','offset','thigh','shin','radius','tireWidth')]
if fit: Y=P['fixture']['rollY']
def pivot(g,x,y,z,r,s):
    for i,(fac,col) in enumerate([(1,black),(.86,silver),(.64,'73787e'),(.52,'d6d7d4'),(.29,black),(.19,silver)]):
        disk(g,'race',fac*r,1.2,col,(x,y+s*i*1.15,z))
def beam(g,pts,r,c):
    for u,v in zip(pts,pts[1:]):rail(g,u,v,r,c)
def drill(work,holes):
    for x,z,r in holes:
        work=work.cut(cq.Solid.makeCylinder(r,LINK_T+4,(x,-LINK_T/2-2,z),(0,1,0)))
    try:
        rounded=work.edges('not |Y').fillet(MFG.get('edgeRadius',.42)).val()
        if rounded.isValid(): return rounded
    except Exception:
        pass
    # 圆角失败时保留实体；制造图仍要求对外露边倒角/去毛刺。
    return work.val()
def topology_window(work,length,center):
    # 窗口跟随 frontUpper 的 bow 腰线，避免切穿偏置后的左承载肋。
    z0,z1=-.27*length,(-.60 if fit else -.72)*length
    half=3.5
    window=(cq.Workplane('XZ',origin=(0,LINK_T/2+1,0)).moveTo(center-half,z0)
       .lineTo(center+half,z0).threePointArc((center+half+1,z0-1),(center+half+1,z0-2.5))
       .lineTo(center+half+1,z1+2.5).threePointArc((center+half+1,z1+1),(center+half-.5,z1))
       .lineTo(center-half+.5,z1).threePointArc((center-half-1,z1+1),(center-half-1,z1+2.5))
       .lineTo(center-half-1,z0-2.5).threePointArc((center-half-1,z0-1),(center-half,z0))
       .close().extrude(LINK_T+2))
    return work.cut(window)
@lru_cache(None)
def link(profile, inboard=False):
    # Tangent cubic shoulders and a swept waist. Radius at each end independent.
    big,small,bow=P['profiles'][profile]
    upper='Upper' in profile
    front=profile.startswith('front')
    length=U if upper else V
    l=length
    m=(big+small)*.32
    x=bow
    path=(cq.Workplane('XZ',origin=(0,LINK_T/2,0)).moveTo(-big,0)
          .threePointArc((0,big),(big,0))
          .bezier([(big,-.28*l),(x+m,-.27*l),(x+m,-.52*l)],includeCurrent=True)
          .bezier([(x+m,-.76*l),(small,-.77*l),(small,-l)],includeCurrent=True)
          .threePointArc((0,-l-small),(-small,-l))
          .bezier([(-small,-.77*l),(x-m,-.76*l),(x-m,-.52*l)],includeCurrent=True)
          .bezier([(x-m,-.27*l),(-big,-.28*l),(-big,0)],includeCurrent=True)
          .close().extrude(LINK_T))
    if profile=='frontUpper':
        path=topology_window(path,l,x)
    pivot_hole=(S['bossD']+.2)/2 if fit else MFG.get('pivotHoleDiameter',8.4)/2
    wheel_hole=MFG.get('wheelAxleHoleDiameter',10.4)/2
    lower_hole=S['kneeReliefD']/2 if (upper or (fit and inboard)) else (wheel_hole if fit or profile=='frontShin' else pivot_hole)
    holes=[(0,0,pivot_hole),(0,-l,lower_hole)]
    # Rear links retain the visual service holes; the detailed front-left links
    # use only load-bearing pivot holes and a separate horn adapter.
    if upper and profile!='frontUpper':
        holes.extend([(x*.72,-l*.36,4.1),(x,-l*.57,3.3),(x*.6,-l*.76,2.5)])
    elif not upper and profile!='frontShin':
        holes.extend([(x*.84,-l*.35,2.9),(x,-l*.55,2.35),(x*.58,-l*.73,1.9)])
    if fit:
        if profile in ('rearUpper','rearShin'):
            holes.pop()  # preserve material around the recessed lower saddle/wheel-cradle bolts
        from fixtures import pattern
        part=drill(path,holes)
        if upper:
            for j in (-1,1):
                part=part.cut(cq.Solid.makeCylinder(1.1,8,(3*j,-4,20-U),(0,1,0)))
                for side in (-1,1):
                    part=part.cut(cq.Solid.makeCylinder(2,1.5,(3*j,0,20-U),(0,side,0)))
        elif inboard:
            # 2x M2 through-holes + Ø4.0x1.5 countersinks for inboard wheel HX-08LCM cradle (Z=-37.0 & -33.5)
            for bz in (19.0-V, 22.5-V):
                part=part.cut(cq.Solid.makeCylinder(1.1,8,(0,-4,bz),(0,1,0)))
                for side in (-1,1):
                    part=part.cut(cq.Solid.makeCylinder(2,1.5,(0,0,bz),(0,side,0)))
        return pattern(part,P,1)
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
if fit:
    # Manufacturable twin 3 mm flat side plates + 6x M3 hex cross-standoffs + bolted hip/neck mounts.
    side_plate=wd_parts.chassis_side_plate(P)
    yc=P['fixture'].get('chassisPlateCenterY',24.0)
    for s in (-1,1):
        add('body','chassis_side_plate',side_plate,black,(0,s*yc,0))
    for pname,pshape,pcol,pat in wd_parts.chassis_hardware(P):
        add('body',pname,pshape,pcol,pat)
else:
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
battery=HARD.get('battery',{'size':[65.0,36.0,18.0],'position':[-39.0,0.0,2.0]})
controller=HARD.get('controller',{'size':[69.5,35.0,22.0],'position':[36.0,0.0,4.0]})
power_board=HARD.get('powerBoard',{'size':[61.4,50.5,23.1],'position':[-18.0,0.0,57.5]})
tray_solid,ctrl_standoffs=wd_parts.body_tray_mount(battery,controller)
add('body','tray',tray_solid,silver)
add('body','ctrl_standoffs',ctrl_standoffs,'e8e5dc')
for pname,pshape,pcol,pat in wd_parts.battery_parts(battery):
    add('body',pname,pshape,pcol,pat)
strap_z=battery['position'][2]+battery['size'][2]/2+0.6
for x in (-58,-20):add('body','strap',box(5,battery['size'][1],1),orange,(x,0,strap_z))
for pname,pshape,pcol,pat in wd_parts.controller_stack_parts(controller):
    add('body',pname,pshape,pcol,pat)
deck_z=44
if not fit:
    for s in (-1,1):
        for x in (-35,-1):rail('body',(x,20*s,24),(x,20*s,deck_z-1),2,black)
add('body','pwr_base',wd_parts.pwr_deck_plate(deck_z),silver)
for pname,pshape,pcol,pat in wd_parts.power_board_parts(power_board):
    add('body',pname,pshape,pcol,pat)
# Front points +X. Roll servo bridges to pitch via two rotating side cheeks.
for f in (1,-1):
  for s in (1,-1):
    n=('F' if f>0 else 'H')+('L' if s>0 else 'R')
    g=n+'roll'; a=n+'upper'; b=n+'lower'; w=n+'wheel'
    if not fit: add('body','roll_mount',box(24,5,19),black,(f*X,s*(Y-L+S['axisOffset']-2.5),0))
    for j in (-1,1):
        if not fit: rail('body',(f*X+j*10,s*23,20),(f*X+j*10,s*25,4),2,black)
    servo('body',(f*X,s*Y,0),[('z',-s*90),('y',90)],g)
    for k in (() if fit else (-1,1)):
        # Rise above the inboard hip plate before crossing its sweep.
        fork=(cq.Workplane("YZ",origin=(-1,0,0)).moveTo(-6.5,0)
              .threePointArc((0,-6.5),(6.5,0)).lineTo(6.5,20)
              .lineTo(O+5,20).lineTo(O+5,26).lineTo(-6.5,26)
              .close().extrude(2))
        fork=fork.cut(cq.Workplane("YZ",origin=(-2,0,0)).circle(4.2).extrude(4))
        add(g,'roll_fork',fork.val(),silver,(k*(S['faceOffset']+1),0,0),[('z',180 if s<0 else 0)])
    servo(g,(0,s*O,0),[('x',-90),('y',-90)],a)
    if not fit: add(g,'roll_crossbar',box(2*S["faceOffset"],12,2),silver,(0,s*O,21))
    for j in (-1,1):
        if not fit: add(g,'pitch_mount',box(7,12,21),black,(j*13.5,s*O,9.5))
    if f>0:
        # Raised outboard cheek and two triangulated stays
        y=s*(O+24)
        crest=blade()
        add(g,'scapula',crest,silver,(0,y,0))
        disk(g,'collar',18,3,orange,(0,y+s*2,0),8)
        pivot(g,0,y+s*4,0,16,s)
        for x,z in [(35,58),(-58,33)]:
            pivot(g,x,y+s*2,z,4.5,s)
            rail(g,(x,y,z),(x,s*(O-7),z),3,black)
            rail(g,(x,s*(O-7),z),(0,s*O,32 if fit else 21),3.2,black)
        beam(g,[(35,y,58),(0,y,50),(-58,y,33)],2.2,black)
        beam(g,[(35,y,60),(0,y,52),(-58,y,35)],1,orange)
        if fit:
            rail(g,(0,s*O,28),(0,s*O,32),4,silver)
        else:
            rail(g,(35,y,58),(0,s*(O-1),20),2.4,silver)
    else:
        pivot(g,0,s*(O+23),0,11,s)
    for k in (-1,1):
        shoulder=link('frontUpper' if f>0 else 'rearUpper')
        add(a,'cheek',shoulder,silver,(0,k*upper_sep,0))
        if not fit: disk(a,'trim',14 if f>0 else 10,1.5,orange,(0,k*(upper_sep+LINK_T/2+.75),0),7)
    for name,shape in ([] if fit else hx08.knee_mount(S)):
        add(a,name,shape,silver,(0,0,-U))
    servo(a,(0,0,-U),[('x',-90),('y',-90)],b)
    for k in (-1,1):
        is_inboard=(k==-s)
        add(b,'shin',link('frontShin' if f>0 else 'rearShin', inboard=is_inboard),silver,(0,k*shin_sep,0))
        if not (fit and is_inboard):
            disk(b,'carrier',7.2,1.8,orange,(0,k*(shin_sep+LINK_T/2+.9),-V),4.3 if fit else 3)
    for adapter in ([] if fit else adapters):
        add(b,'knee_adapter_envelope',hx08.leg_orientation(adapter),orange)
    if not fit: pivot(b,0,s*(shin_sep+LINK_T/2),0,9,s)
    if not fit: pivot(b,0,-s*(shin_sep+LINK_T/2),0,8,-s)
    pivot(b,0,s*(shin_sep+LINK_T/2+2.4),-V,7,s)
    if not fit: beam(a,[(0,s*14,-6),(12,s*14,-24),(11,s*14,-50),(0,s*14,-U)],1.4,orange)
    if not fit: rail(b,(0,-s*15,0),(0,-s*15,-V),1.7,orange)
    tire=cq.Workplane('XY').circle(R-1.5).circle(R-10).extrude(T).edges('%CIRCLE').fillet(1.5).val().translate((0,0,-T/2))
    add(w,'tire',tire,rubber,rot=[('x',90)])
    mount_start=shin_sep+LINK_T/2+1.8
    if fit:
        # 19-servo unified drive: inboard HX-08LCM in CLOSED_LOOP_MOTOR_MODE=1 driving wheel hub via Ø13 coupler.
        wheel_servo_y=shin_sep+LINK_T/2+S['plateGap']+S['faceOffset']  # 41.32 mm
        servo(b,(0,-s*wheel_servo_y,-V),[('x',-s*90),('y',-90)],w,(0,-s*wheel_servo_y,0))
        # Outboard stub axle from hub (+s*9.5) to outboard shin plate (+s*24.5) for double-shear radial support.
        add(w,'axle',cq.Solid.makeCylinder(4.0,mount_start-9.0,(0,s*9.0,0),(0,s,0)),black)
    else:
        motor=HARD.get('wheelMotor',{'size':[12,32,12]})
        motor_start=mount_start+5
        motor_end=motor_start+motor['size'][1]
        add(b,'wheelMotor_envelope',box(*motor['size']),black,(0,-s*(motor_start+motor_end)/2,-V))
        disk(b,'motor_mount',9,5,silver,(0,-s*(mount_start+2.5),-V))
        disk(b,'encoder',7,4,black,(0,-s*(motor_end+2),-V))
        disk(b,'encoder_trim',5,1.5,'51555a',(0,-s*(motor_end+4.75),-V))
        disk(w,'axle',4,2*mount_start,black,(0,0,0))
    disk(w,'rim',R-10,T-1,silver,(0,0,0),R-13)
    disk(w,'hub',R-13,T-5,'626971',(0,0,0))
    disk(w,'lip',R-15,2.5,black,(0,s*(T/2-2),0),R-17)
    disk(w,'hubcap',R-17,3.5,silver,(0,s*(T/2-.6),0))
    for j in range(20):
        for side in (-1,1):
            add(w,'tread',cq.Solid.makeBox(6,T/2-.5,2.4,(-3,side*T/4-T/4+.25,R-2.4)),rubber,rot=[('y',18*j+side*2.6)])
# Three neck axes and open jaws
if fit:
    from fixtures import install
    pitch=P['fixture']['neckSpacing']
    servo('body',tuple(P['fixture']['neckBase']),[('z',180)],'yaw')
    servo('yaw',(pitch,0,0),[('z',180),('x',-90)],'nod')
    servo('nod',(pitch,0,0),[('z',180),('y',90)],'head')
    install(P,mounts,add)
else:
    servo('body',(102,0,27),[('z',180)],"yaw")
    servo('yaw',(29,0,5),[('z',180),('x',-90)],"nod")
    servo('nod',(28,0,0),[('z',90),('y',90)],"head")
for s in (-1,1):
    if not fit:
        rail('body',(X,s*20,19),(104,s*9,26),3,silver)
        rail('yaw',(0,0,s*18),(10,s*12,5+s*12),3,silver)
        rail('yaw',(10,s*12,5+s*12),(22,s*12,5+s*8),3,silver)
        rail('nod',(28,s*18,0),(28,s*9,0),3,black)
        rail('nod',(0,s*18,0),(28,s*18,0),3.5,black)
        add('nod','horn_arm',cq.Workplane('XZ',origin=(0,1,0)).moveTo(0,5).lineTo(25,6.5).threePointArc((28.5,3),(25,-.5)).lineTo(0,-5).threePointArc((-5,0),(0,5)).close().extrude(2).val(),orange,(0,s*22,0))
        pivot('nod',0,s*22,0,3.8,s)
    if not fit: rail('head',(17,0,0),(18,s*18,0),3,orange)
    jaw=cq.Workplane(obj=plate([(-4,9),(6,15),(48,12),(71,4),(70,1),(34,4),(21,-10),(67,-13),(67,-17),(5,-14),(-5,-4)],3,
        [(13,-5,3),(22,4,3.5),(34,8,1.7)])).edges('|Y').fillet(1.25).val()
    if fit:
        for z in (-3,3):
            jaw=jaw.cut(cq.Solid.makeCylinder(1.1,5,(5,-2.5,z),(0,1,0)))
    add('head','jaw',jaw,silver,(0,s*20,0))
    ear=plate([(8,12),(38,12),(7,44),(4,44)],3,[(9,40,1.3)])
    ear=ear.cut(plate([(12,18),(27,18),(10,35)],5))
    ear=cq.Workplane(obj=ear).edges('|Y').fillet(.95).val()
    add('head','ear',ear,silver,(0,s*17,0))
    if not fit: rail('head',(7,s*17,12),(48,s*17,9),3,black)
    if not fit: pivot('head',3,s*22,3,5,s)
    rail('head',(15,s*19,1),(27,s*19,11),2.5,black)
    if not fit: beam('head',[(6,s*17,14),(-12,s*17,14),(-23,s*15,9)],1.2,orange)
if not fit: rail('head',(36,-19,0),(36,19,0),3,black)
camera=HARD.get('camera',{'size':[17.2,25.1,24.1],'position':[48.0,0.0,-1.0],'fovDeg':62,'rangeMm':400})
tof=HARD.get('tof8x8',{'size':[3.0,20.0,11.0],'position':[64.0,0.0,5.5],'fovDeg':45,'rangeMm':250})
def fov_cone(name,spec,color):
    length=spec['rangeMm']; radius=length*math.tan(math.radians(spec['fovDeg'])/2)
    add('head',name,cq.Solid.makeCone(0,radius,length,cq.Vector(0,0,0),cq.Vector(1,0,0)),color,spec['position'])
add('head','head_sensor_mount',wd_parts.head_sensor_bracket(camera,tof),silver)
for pname,pshape,pcol,pat in wd_parts.camera_parts(camera):
    add('head',pname,pshape,pcol,pat)
fov_cone('camera_fov',camera,'23cee9')
for pname,pshape,pcol,pat in wd_parts.tof_parts(tof):
    add('head',pname,pshape,pcol,pat)
fov_cone('tof8x8_fov',tof,'a06cf2')
def assembly(pose):
    asm=cq.Assembly(name='WheeledQuadruped')
    for i,(g,n,obj,c) in enumerate(parts):
        tr=gp_Trsf(); tr.SetValues(*states[pose]['M'][g][:12])
        asm.add(obj,loc=cq.Location(tr),name=f'{g}_{n}_{i}',color=cq.Color(*[int(c[j:j+2],16)/255 for j in (0,2,4)]))
    return asm
if oem:
    from oem_preview import generate
    P['oem'] = generate(oem, OUT, mounts, parts, states, meshes)
else:
    assert sum(n=='HX08LCM' for g,n,o,c in parts)==15
for key in P['profiles']:
    obj=link(key)
    assert obj.isValid() and len(obj.Solids())==1
    if not oem and not os.getenv('PREVIEW'):cq.exporters.export(obj,str(PARTS / (key+'.step')))
if not oem and not os.getenv('PREVIEW'):cq.exporters.export(blade(),str(PARTS / 'scapula.step'))
for pose in ([] if oem or os.getenv('PREVIEW') else states):
    model=assembly(pose)
    from itertools import combinations
    cases=[(name,ch.obj.located(ch.loc)) for name,ch in model.objects.items() if ('_HX08LCM_' in name and '_envelope' not in name) or '_horn_' in name and '_arm_' not in name]
    assert len(cases)==45
    for (n1,o1),(n2,o2) in combinations(cases,2):
        if (o1.Center()-o2.Center()).Length<48:
            v=o1.intersect(o2).Volume()
            if v>1e-4: raise ValueError((pose,n1,n2,v))
    if pose=='prowl':
        module=cq.Assembly(name='FrontLeft')
        for name,ch in model.objects.items():
            if name.startswith('FL') or (name.startswith(('body_HX','body_horn','body_roll_mount')) and ch.obj.Center().x>60 and ch.obj.Center().y>=23):
                module.add(ch.obj,name=name,color=ch.color,loc=ch.loc)
        module.export(str(ASSEMBLIES / 'front-left.step'))
    model.export(str(ASSEMBLIES / (pose+'.step')))
    print(pose,flush=True)
for g,n,obj,c in parts:
    if oem and n in ('HX08LCM','horn','HX08LCM_bracket_envelope','HX08LCM_cable_envelope'):
        continue
    points,tri=obj.tessellate(.12,.25)
    meshes.append([g,n,c,[round(x,3) for pt in points for x in pt.toTuple()],[i for t in tri for i in t]])
html=(VIEWER / 'viewer.tpl').read_text(encoding='utf-8')
hubLink='../index.html' if oem else 'index.html'
for key,data in [('LIB',(VIEWER / 'vendor' / 'three.min.js').read_text(encoding='utf-8')),('RIG',(SRC / 'rig.js').read_text(encoding='utf-8')),('DATA',json.dumps(meshes,separators=(',',':'))),('PARAM',json.dumps(P)),('LAYOUT',json.dumps(layout,separators=(',',':'))),('HUB',hubLink)]:
    html=html.replace('@@'+key+'@@',data)
# The root output is a single navigation hub. Keep the coarse model as a
# named page so every generated view has one discoverable entry point.
if not oem:
    (OUT / 'layout.html').write_text(html,encoding='utf-8')
else:
    (OUT / 'index.html').write_text(html,encoding='utf-8')
portal=(VIEWER / 'portal.tpl').read_text(encoding='utf-8')
(ROOT / 'build' / 'index.html').write_text(portal,encoding='utf-8')
(OUT / 'poses.json').write_text(json.dumps(states,indent=2),encoding='utf-8')
