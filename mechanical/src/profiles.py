"""Section the exported metal parts at their mid-plane for silhouette review."""
from pathlib import Path
import cadquery as cq
ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build'
OUT.mkdir(exist_ok=True)

out=['''<svg xmlns="http://www.w3.org/2000/svg" width="1480" height="660" viewBox="0 0 1480 660">
<defs><linearGradient id="metal" x1="0" x2=".84" y1="0" y2="1"><stop stop-color="#82909b"/><stop offset=".35" stop-color="#ebedf0"/><stop offset=".68" stop-color="#b0b9bf"/><stop offset="1" stop-color="#74818b"/></linearGradient></defs>
<rect width="1480" height="660" fill="#161f27"/>
<g font-family="sans-serif" fill="white">
<text x="48" y="57" font-size="23" font-weight="bold" letter-spacing="4">轮式四足机器人   /   v0.1.0</text>
<text x="1432" y="57" text-anchor="end" font-size="18" fill="#b7c6d1">结构件等比例中剖面　 ·　 毫米　 /　 设计草模</text>
<path d="M48 84H1432" stroke="#596675"/>''']
for i,(name,cx,label,detail) in enumerate([('scapula',313,'肩胛板','V 形肩峰   /   3 mm'),('frontUpper',692,'前腿 · 上臂','Ø38 → Ø20'),('frontShin',905,'前腿 · 下臂','Ø21.4 → Ø15.2'),('rearUpper',1115,'后腿 · 上臂','Ø28 → Ø18'),('rearShin',1330,'后腿 · 下臂','Ø20 → Ø14.8')]):
    obj=cq.importers.importStep(str(ROOT / 'cad' / 'parts' / (name+'.step'))).val()
    assert obj.isValid() and len(obj.Solids())==1
    section=cq.Workplane('XZ').newObject([obj]).section(0)
    wires=section.wires().vals()
    assert len(wires)>=3
    path=''
    for w in wires:
        points,_=w.sample(max(120,int(w.Length()*4)))
        path+='M'+' L'.join(f'{v.x:.3f},{-v.z:.3f}' for v in points)+' Z'
    x=cx+58 if i==0 else cx
    y=410 if i==0 else 201
    out.append(f'<path transform="translate({x} {y}) scale(4.45)" fill-rule="evenodd" stroke="#82909b" stroke-width=".15" fill="url(#metal)" d="{path}"/>')
    out.append(f'<text x="{cx}" y="581" text-anchor="middle" font-size="21">{label}</text><text x="{cx}" y="618" text-anchor="middle" font-size="18" fill="#ff8d49">{detail}</text>')
    print(name,len(wires))
(OUT / 'profiles.svg').write_text(''.join(out)+'</g></svg>',encoding='utf-8')
