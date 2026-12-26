"""Millimetres. Closed ear seats and through-bolted horn layouts, not shop drawings."""
import cadquery as cq
from functools import lru_cache
from itertools import product
import math

SIGNS=(-1,1)
STEEL='495763'
AL='b5c0c8'
COPPER='e37c33'


def block(size,center):
    return cq.Workplane().box(*size).val().translate(center)


def rod(axis,point,lo,hi,r):
    start=list(point)
    start[axis]=lo
    return cq.Solid.makeCylinder(r,hi-lo,start,tuple(int(i==axis) for i in range(3)))


def holes(p,axis):
    u=p['servo']['hornPCD']/math.sqrt(8)
    for a,b in product(SIGNS,repeat=2):
        pt=[a*u,b*u]
        pt.insert(axis,0)
        yield pt


def pattern(obj,p,axis):
    f=p['fixture']
    return obj.cut(*(rod(axis,pt,-30,30,f['through']/2) for pt in holes(p,axis)),
                   rod(axis,[0]*3,-30,30,f['relief']/2))


def screw(f,axis,point,sign,seat,length):
    # Show the minor diameter in threaded regions. No helical engagement implied.
    def cyl(lo,hi,r):
        return rod(axis,point,*sorted((lo*sign,hi*sign)),r)
    return cyl(seat-length,seat,.71).fuse(cyl(seat,seat+f['headH'],f['headD']/2))


def install(p,mounts,add):
    f,s=p['fixture'],p['servo']
    face=s['faceOffset']
    x=s['length']/2-s['axisOffset']+s['earPitch'][0]/2
    y=s['earPitch'][1]/2
    seat=f['earSeat']
    t=p['manufacturing']['linkThickness']
    pitch=f['neckSpacing']
    knee=p['thigh']
    gap=t+s['plateGap']
    ear=s['earOffset']+s['earThickness']/2
    @lru_cache(None)
    def cradle(kind,base_y):
        # Machined U saddle. Narrow integral pads touch only the metal inserts.
        wy=face if kind=='cross' else 10.5
        wz=face if kind=='long' else seat
        end=28 if kind=='hip' else (24 if kind=='wheel' else 22)
        bridge=block((end-18,2*wy,2*wz),((end+18)/2,0,0))
        if kind=='wheel':
            # Integral mounting boss on +Z_servo (facing inboard shin plate at Z_servo=face+plateGap=17.66)
            boss_h=face+s['plateGap']-seat  # 2.16 mm
            boss=block((end-18,12.0,boss_h),((end+18)/2,0,seat+boss_h/2))
            bridge=bridge.fuse(boss)
        for k in SIGNS:
            lip=block((18-x+2.5,21,seat-14),((18+x-2.5)/2,0,k*(seat+14)/2))
            for j in SIGNS:
                # D-shaped pad relieved on the case side only.
                pad=rod(2,[x,j*y,0],*sorted((k*ear,k*14)),2.15)
                pad=pad.cut(block((6,13.5,32),(x,0,0)))
                lip=lip.fuse(pad)
            bridge=bridge.fuse(lip)
        for j in SIGNS:
            bridge=bridge.cut(rod(2,[x,j*y,0],-20,20,f['through']/2))
        if kind=='wheel':
            # 2x M2 blind tapped holes along X_servo=19.0 & 22.5 (Z=-37.0 & -33.5 in shin frame, X=0)
            for bx in (19.0, 22.5):
                bridge=bridge.cut(rod(2,[bx,0,0],seat-3.0,face+s['plateGap']+1.0,.8))
        elif kind!='base':
            for j in SIGNS:
                axis=2 if kind=='long' else 1
                pt=[26 if kind=='hip' else 20,3*j,3*j]
                for k in SIGNS:
                    bridge=bridge.cut(rod(axis,pt,*sorted((k*(face-5),k*(face+1))),.8))
        else:
            for j in SIGNS:
                bridge=bridge.cut(rod(0,[0,base_y,j*7],17,23,.8))
        out=bridge.clean()
        try:
            # Deburr/chamfer outer straight edges where geometrically safe (C0.3).
            ch=cq.Workplane(obj=out).edges().chamfer(.3).val()
            if ch.isValid(): return ch
        except Exception:
            pass
        return out

    @lru_cache(None)
    def plate(kind,side):
        # Each plate is drilled in its driven link frame. Pads at the far end
        # align with the blind bores of the next saddle.
        if kind=='roll':
            obj=(cq.Workplane('YZ',origin=(-1,0,0)).moveTo(-7,0)
                .threePointArc((0,-7),(7,0)).lineTo(7,23).lineTo(p['offset']+6,23)
                .lineTo(p['offset']+6,29).lineTo(-7,29).close().extrude(2).val())
            if side<0:obj=obj.mirror('XZ')
            return pattern(obj,p,0)
        if kind=='yaw':
            return pattern(block((pitch-9,14,2),((pitch-23)/2,0,0)),p,2)
        if kind=='nod':
            obj=(cq.Workplane('XZ',origin=(0,1,0)).moveTo(-7,0).threePointArc((0,-7),(7,0))
                 .lineTo(pitch+6,16).lineTo(pitch+6,24).lineTo(pitch-6,24)
                 .lineTo(-7,7).close().extrude(2).val())
            return pattern(obj,p,1)
        if kind=='head':
            faceplate=pattern(block((2,37,15),(0,0,0)),p,0)
            for k in SIGNS:
                lug=block((14,4,15),(8,k*16.5,0))
                for z in (-3,3):
                    lug=lug.cut(rod(1,[11,0,z],-20,20,.8))
                faceplate=faceplate.fuse(lug)
            return faceplate
        return pattern(rod(1,[0]*3,-gap/2,gap/2,6.5),p,1)

    @lru_cache(None)
    def wheel_coupler(side):
        # Single-piece CNC Ø13.0 drive coupler bolted to inboard wheel HX-08LCM main horn (Y=-s*24.16),
        # passing through inboard shin Ø14.0 relief bore (Y=-s*23.66..-s*20.66) into wheel hub (Y=-s*9.5).
        # 4x Ø4.2 counterbores down to 3.0 mm flange give unobstructed straight hex-driver access for M2x5.
        shin_sep = face + t / 2 + t + s['plateGap']  # 22.16
        y_face = -side * (shin_sep + t / 2 + s['plateGap'])  # -s * 24.16 (servo main horn face)
        y_seat = -side * (shin_sep + t / 2 + s['plateGap'] - 3.0)  # -s * 21.16 (3.0 mm bolt flange)
        y_hub = -side * (p['tireWidth'] / 2 - 2.0)           # -s * 9.5 (engaged in wheel hub)
        obj = rod(1, [0, 0, 0], *sorted((y_face, y_hub)), 6.5)
        obj = pattern(obj, p, 1)
        for pt in holes(p, 1):
            obj = obj.cut(rod(1, pt, *sorted((y_seat, y_hub + side * 2.0)), 2.1))
        return obj.clean()

    for mnt in mounts:
        parent,pos,rot,child = mnt[:4]
        kind=next(k for k in ['roll','upper','lower','wheel','yaw','nod','head'] if child.endswith(k))
        prefix='fix_'+child+'_'
        def put(name,obj,col=AL,at=(0,0,0)):
            add(child,prefix+name,obj,col,at)
        def fixed(name,obj,col=AL):
            add(parent,prefix+name,obj,col,pos,rot)
        # Lift both bolt axes 6 mm above the lower chassis tubes.
        base_y=(-6 if child[1]=='L' else 6) if kind=='roll' else 0
        fixed('seat',cradle(dict(roll='base',yaw='base',lower='long',upper='hip',wheel='wheel').get(kind,'cross'),base_y))
        for j,k in product(SIGNS,repeat=2):
            fixed('ear_pin',screw(f,2,[x,j*y,0],k,seat,6),STEEL)
        if kind=='wheel':
            side=1 if child[1]=='L' else -1
            shin_sep=face+t/2+t+s['plateGap']  # 22.16
            y_seat_abs=shin_sep+t/2+s['plateGap']-3.0  # 21.16
            # 2x M2x5 bridge_pin screws inserted from wheel side through inboard shin plate into wheel cradle boss
            for bx in (19.0, 22.5):
                fixed('bridge_pin',screw(f,2,[bx,0,0],1,face+s['plateGap']+t-1.5,5.0),STEEL)
            # Wheel drive coupler & 4x M2x5 horn_pin screws (2.0 mm engagement into 2.16 mm main horn)
            put('coupler',wheel_coupler(side),COPPER)
            for pt in holes(p,1):
                put('horn_pin',screw(f,1,pt,side,-y_seat_abs,5.0),STEEL)
            continue
        if kind in ('roll','yaw'):
            # Frame-side flange. Screw axes coincide with the saddle's base bores.
            # Through-bolts seat on the inboard face of chassis_side_plate (X=31.0, M2x12 for roll)
            # or rear face of neck_bulkhead (X=29.0, M2x10 for yaw) so heads are never trapped.
            support=block((3,21,23),(23.5,0,0))
            bolt_seat=31.0 if kind=='roll' else 29.0
            bolt_len=12.0 if kind=='roll' else 10.0
            for j in SIGNS:
                pt=[0,base_y,j*7]
                support=support.cut(rod(0,pt,21,26,1.1))
                fixed('base_pin',screw(f,0,pt,1,bolt_seat,bolt_len),STEEL)
            fixed('foot',support)
        if kind=='head':
            for side,z in product(SIGNS,(-3,3)):
                put('jaw_pin',screw(f,1,[face+12,0,z],side,21.5,6),STEEL)
        axis=dict(roll=0,upper=1,lower=1,yaw=2,nod=1,head=0)[kind]
        for k in ((1,) if kind=='head' else SIGNS):
            side=1 if child[1]=='L' else -1
            thick=t if kind in ('upper','lower') else 2
            depth=thick+(gap if kind=='lower' else 0)
            # Standard M2 lengths verified against OEM STEP horns (2.16 / 3.01 mm):
            # M2x4 (2 mm fork), M2x5 (3 mm upper), M2x8 (6.5 mm shin+spacer).
            engage=1.5 if kind=='lower' else 2.0
            for pt in holes(p,axis):
                put('horn_pin',screw(f,axis,pt,k,face+depth,depth+engage),STEEL)
            at=[0]*3
            at[axis]=k*(face+thick/2)
            if kind=='lower':
                put('spacer',plate(kind,1),COPPER,(0,k*(face+gap/2),0))
            elif kind not in ('upper',):
                fork=plate(kind,side)
                if kind!='head':
                    for j in SIGNS:
                        pt=dict(roll=[0,side*p['offset']+j*3,26],
                                yaw=[pitch-20,j*3,0],nod=[pitch+j*3,0,20])[kind]
                        fork=fork.cut(rod(axis,pt,-3,3,1.1))
                        put('bridge_pin',screw(f,axis,pt,k,face+2,6),STEEL)
                put('fork',fork,COPPER if kind in ('nod','head') else AL,at)
            else:
                for j in SIGNS:
                    put('bridge_pin',screw(f,axis,[j*3,0,20-knee],k,face+t-1.5,t+2),STEEL)
