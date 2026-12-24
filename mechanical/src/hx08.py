"""HX-08LCM layout solids, local +Z toward thin disc. See hardware-measurement-gaps §1.2."""
import math
import cadquery as cq


def stack(p):
    s = p['servo']
    t = p['manufacturing']['linkThickness']
    upper = s['faceOffset'] + t / 2
    return upper, upper + t + s['plateGap']


def cylinder(diameter, start, end, x=0, y=0):
    return cq.Solid.makeCylinder(diameter / 2, end - start, (x, y, start))


def envelope(s):
    length, width, height = s['length'], s['bodyWidth'], s['caseHeight']
    dx = length / 2 - s['axisOffset']
    body = cq.Workplane().box(length, width, height).edges('|Z').fillet(.7).val().translate((dx, 0, 0))
    px, py = s['earPitch']
    discs = []
    for side, thickness, tip in [(1, s['mainHornThickness'], s['mainTip']),
                                  (-1, s['assistantHornThickness'], s['assistantTip'])]:
        z = side * s['earOffset']
        half = s['earThickness'] / 2
        ear = cq.Workplane().box(length, s['width'], 2 * half).edges('|Z').fillet(.7).val().translate((dx, 0, z))
        for x in (dx-px/2, dx+px/2):
            for y in (-py/2, py/2):
                ear = ear.cut(cylinder(s['pilotD'], z-half-1, z+half+1, x, y))
        body = body.fuse(ear)
        face = s['faceOffset']
        start = face - thickness
        disc = cylinder(s['hornD'], start, face).fuse(cylinder(s['bossD'], face, tip))
        offset = s['hornPCD'] / math.sqrt(8)
        for x in (-offset, offset):
            for y in (-offset, offset):
                disc = disc.cut(cylinder(s['hornHoleD'], start-1, face+1, x, y))
        # Bound the hub and locking hardware as solid material.
        neck = cylinder(s['bossD'], height/2, start)
        if side < 0:
            disc, neck = [o.rotate((0,0,0), (1,0,0), 180) for o in (disc, neck)]
        discs.append(disc)
        body = body.fuse(neck)
    assert abs(s['mainTip'] + s['assistantTip'] - s['span']) < 1e-6
    return body, discs


def knee_adapters(p):
    """Space reservation only. Bolt and torque transfer details pending."""
    s = p['servo']
    start = s['faceOffset']
    end = stack(p)[1] - p['manufacturing']['linkThickness']/2
    sleeve = cylinder(s['hornD'], start, end).cut(
        cylinder(p['manufacturing']['pivotHoleDiameter'], start-1, end+1))
    return sleeve, sleeve.mirror('XY')


def leg_orientation(obj):
    return obj.rotate((0,0,0),(1,0,0),-90).rotate((0,0,0),(0,1,0),-90)


def knee_mount(s):
    """Bridge and paired legs seated on the outer faces of the distal ears."""
    px, py = s['earPitch']
    z = s['length']/2 - s['axisOffset'] + px/2
    y = s['earOffset'] + s['earThickness']/2
    top = 21
    bridge = cq.Workplane().box(py+4, 2*s['faceOffset'], 3).val().translate((0, 0, top+1.5))
    yield 'bridge', bridge
    for sign in (-1, 1):
        for x in (-py/2, py/2):
            tab = (cq.Workplane('XZ', origin=(x, sign*(y+1)+1, z))
                   .moveTo(-2,0).threePointArc((0,-2),(2,0))
                   .lineTo(2,top-z).lineTo(-2,top-z).close().extrude(2))
            hole = cq.Solid.makeCylinder(1.1, 4, (x,sign*(y+1)-2,z), (0,1,0))
            # Open the slot inward instead of leaving a thin web by the case.
            slot = cq.Workplane().box(4,4,2.2).val().translate((x-math.copysign(2,x), sign*(y+1),z))
            relief = cq.Workplane().box(s['bodyWidth']+.4,4,20).val().translate((0,sign*(y+1),z))
            yield 'knee_tab', tab.val().cut(relief).cut(hole.fuse(slot))
