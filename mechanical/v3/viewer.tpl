<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Fenrir V3 · 16轴准直驱外露机甲轮足</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui,-apple-system,"Microsoft YaHei",sans-serif;color:#182737;background:#f0f3f5}
main{display:grid;grid-template-columns:1fr 340px;height:100dvh}
section{position:relative;min-width:0;min-height:0}
aside{background:#fff;padding:20px 22px;overflow:auto;border-left:1px solid #dfe6ec}
canvas{display:block;touch-action:none;cursor:grab}
header,footer{position:absolute;left:3.5%;top:3.5%;pointer-events:none}
#hub{position:absolute;right:3.5%;top:3.5%;z-index:5;padding:8px 12px;border-radius:6px;background:rgba(255,255,255,.88);color:#213448;text-decoration:none;box-shadow:0 2px 8px #1827371a;font-size:13px;font-weight:600}
#hub:hover{background:#213448;color:#fff}
footer{top:auto;bottom:3.5%;color:#526876;font-size:13px}
b{letter-spacing:2px;color:#bc490c}
h1{font-size:30px;margin:4px 0}
h2{font-size:15px;margin:6px 0 12px;color:#0f172a}
button{border:0;border-radius:6px;padding:8px 10px;margin:0 5px 5px 0;background:#eef2f5;color:inherit;cursor:pointer;font-size:13px;font-weight:500}
button.on,button:hover{background:#213448;color:#fff}
label{display:block;margin:11px 0 0;font-size:13px}
output{float:right;font:600 13px ui-monospace,Consolas,monospace}
input{width:100%;accent-color:#e86924}
hr{border:0;border-bottom:1px solid #e0e7ec;margin:16px 0}
pre{line-height:1.6;font-size:12.5px;margin:8px 0 0;font-family:ui-monospace,Consolas,monospace;color:#334155}
small{color:#637787;line-height:1.55;display:block;margin-top:6px}
#warn{color:#bc490c;font-size:12.5px;margin-top:6px}
#dimOverlay{position:absolute;inset:0;pointer-events:none;overflow:hidden}
#dimSvg{position:absolute;inset:0;width:100%;height:100%}
.dim-tag{position:absolute;transform:translate(-50%,-50%);padding:2px 7px;border-radius:4px;font:600 11px/1.35 system-ui,-apple-system,"Microsoft YaHei",sans-serif;white-space:nowrap;box-shadow:0 1px 6px rgba(24,39,55,.16)}
.dim-tag.struct{background:rgba(255,255,255,.92);color:#0f3d52;border:1px solid #0e7490}
.dim-tag.hard{background:rgba(255,252,247,.92);color:#7c2d12;border:1px solid #c2551a}
.dim-tag b{letter-spacing:0;color:inherit;font-weight:700;margin-right:4px}
.dim-tag span{font-family:ui-monospace,Consolas,monospace;font-weight:600}
@media(max-width:780px){main{grid-template-columns:1fr;grid-template-rows:50dvh 50dvh}h1{font-size:20px}aside{padding:12px 16px}}
</style>
<main>
<section id="view">
  <header><b>FENRIR V3 &nbsp; / &nbsp; 16-DOF QDD · 3-AXIS 2.5D CNC DFM</b><h1>准直驱机甲轮足</h1>16× 宇树 GO-M8010-6 (STEP)　·　7寸对开 CNC 铝轮辋　·　全 3 轴可加工骨架</header>
  <a id="hub" href="@@HUB@@">返回机械模型总入口</a>
  <div id="dimOverlay"><svg id="dimSvg"></svg></div>
  <footer>拖动旋转　·　滚轮缩放　·　双击复位视角</footer>
</section>
<aside>
  <h2>姿态预设</h2><div id="modes"></div><div id="sliders"></div><div id="warn"></div>
  <hr><h2>观察方向</h2><div id="views"></div>
  <hr><h2>结构尺寸标注</h2><div id="dimControls"></div><pre id="dimSummary"></pre>
  <hr><h2>外露电控与感知</h2><div id="hardware"></div>
  <pre id="specInfo"></pre>
  <small>100% 3 轴 2.5D CNC 可加工方案：580 mm Ø14/Ø10 碳管 + 6061 剖分夹紧节点块 + 7075 一体髋端框 + 单层平铺 CNC 底板；背靠背同轴 7075 双电机座（内置 20 mm XT30(2+2) 过线腔）+ 零悬臂内侧四连杆；平行花篮颈 + 2.5D 双侧铝板头框（宇树 L1/L2 + D435i）；2 片对开 7075 铝轮辋。</small>
  <hr><h2>关节几何角度　°</h2><pre id="angles"></pre>
</aside>
</main>
<script>@@LIB@@</script>
<script>
@@RIG@@
const P=@@PARAM@@, meshes=@@DATA@@, $=id=>document.getElementById(id)
const scene=new THREE.Scene()
const cam=new THREE.OrthographicCamera(-480,480,340,-340,1,12000)
const renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
const view=$('view'), el=renderer.domElement
view.append(el); renderer.setPixelRatio(Math.min(2,devicePixelRatio))
scene.background=new THREE.Color(0xf6f7f8)

// Studio engineering lighting for metallic CNC aluminum + matte black contrast
scene.add(new THREE.HemisphereLight(0xffffff,0xffe8d6,1.65))
for(const [pos,intensity] of [[[2,4,5],1.85],[[-3,-2,2],1.15],[[0,-3,1],0.55]]){
  const light=new THREE.DirectionalLight(0xffffff,intensity); light.position.set(...pos); scene.add(light)
}
const grid=new THREE.GridHelper(1600,32,0x9fb0bc,0xd8e0e6)
grid.rotation.x=Math.PI/2; grid.material.transparent=true; grid.material.opacity=.36; scene.add(grid)

// Soft wheel contact shadows
const shadowCanvas=document.createElement('canvas'); shadowCanvas.width=shadowCanvas.height=128
const ctx=shadowCanvas.getContext('2d'), gr=ctx.createRadialGradient(64,64,0,64,64,64)
gr.addColorStop(0,'rgba(24,30,38,.42)'); gr.addColorStop(1,'rgba(24,30,38,0)'); ctx.fillStyle=gr; ctx.fillRect(0,0,128,128)
const shTex=new THREE.CanvasTexture(shadowCanvas)
const shadows=['FL','FR','HL','HR'].map(n=>{
  const sh=new THREE.Mesh(new THREE.PlaneGeometry(165,115),new THREE.MeshBasicMaterial({map:shTex,transparent:true,depthWrite:false}))
  scene.add(sh); return [sh,n+'wheel']
})

const groups={}
function ensureGroup(id){
  if(!groups[id]){groups[id]=new THREE.Group(); groups[id].matrixAutoUpdate=false; scene.add(groups[id])}
  return groups[id]
}

// Build reusable official STEP templates (GO-M8010-6 & DDSM115)
const tplCache={}
for(const [k,sublist] of Object.entries(P.templates||{})){
  tplCache[k]=sublist.map(([col,pts,faces])=>{
    const geo=new THREE.BufferGeometry()
    geo.setAttribute('position',new THREE.Float32BufferAttribute(pts,3))
    geo.setIndex(faces); geo.computeVertexNormals()
    const isRubber=(col==='1e2228')
    const mat=new THREE.MeshStandardMaterial({color:'#'+col,roughness:isRubber?.82:.36,metalness:isRubber?.04:.28})
    const edge=new THREE.EdgesGeometry(geo,42)
    return {geo,mat,edge,col}
  })
}
const edgeMatMain=new THREE.LineBasicMaterial({color:0x0f172a,transparent:true,opacity:.68})
const edgeMatOem=new THREE.LineBasicMaterial({color:0x0f172a,transparent:true,opacity:.32})

for(const entry of meshes){
  const [id,n,col,a4,a5,isInst]=entry
  const g=ensureGroup(id)
  if(isInst){
    const holder=new THREE.Group()
    holder.matrixAutoUpdate=false; holder.matrix.set(...a5)
    holder.userData.partName=n; holder.userData.hardware=false
    for(const sub of (tplCache[a4]||[])){
      const m=new THREE.Mesh(sub.geo,sub.mat)
      m.add(new THREE.LineSegments(sub.edge,edgeMatOem))
      holder.add(m)
    }
    g.add(holder)
  }else{
    const geo=new THREE.BufferGeometry()
    geo.setAttribute('position',new THREE.Float32BufferAttribute(a4,3))
    geo.setIndex(a5); geo.computeVertexNormals()
    const isFov=n.endsWith('_fov'), isWd=n.startsWith('wd_'), isRubber=(n==='as2w_tire'||n==='tread')
    const isSilver=(col==='d8d5cf'||col==='c9c6bf'), isOrange=(col==='ff7628')
    const isSmoothCnc=(n==='thigh_plate'||n==='shin_plate'||n==='neck_lower_arm'||n==='head_side_plate')
    const mat=new THREE.MeshStandardMaterial({
      color:'#'+col,
      roughness:isRubber?.86:(isSmoothCnc?.28:(isSilver?.32:(isOrange?.34:.46))),
      metalness:isRubber?.04:(isSmoothCnc?.40:(isSilver?.35:(isOrange?.22:.16))),
      transparent:isFov, opacity:isFov?.08:1.0, depthWrite:!isFov
    })
    const m=new THREE.Mesh(geo,mat)
    m.userData.partName=n; m.userData.hardware=isFov||isWd; m.userData.isFov=isFov
    if(isFov) m.visible=false
    const edgeAngle=isSmoothCnc?68:44
    if(!isFov && n!=='tread' && n!=='wd_lidar_dome') {
      const eMat=(n==='hip_dual_housing'||n==='hip_bulkhead'||n==='roll_output_yoke')?edgeMatOem:edgeMatMain
      m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,edgeAngle),eMat))
    }
    g.add(m)
  }
}

// === 3D Engineering Dimensions ===
let az=0.88, alt=0.16, zoom=1.12, hardwareVisible=true
let dimStructVisible=true, dimHardVisible=false
const dimItems=[]
const dimMats={
  structLine:new THREE.LineBasicMaterial({color:0x0e7490,transparent:true,opacity:.9}),
  structExt:new THREE.LineBasicMaterial({color:0x0e7490,transparent:true,opacity:.42}),
  structSolid:new THREE.MeshBasicMaterial({color:0x0e7490}),
  hardLine:new THREE.LineBasicMaterial({color:0xc2551a,transparent:true,opacity:.8}),
  hardSolid:new THREE.MeshBasicMaterial({color:0xc2551a})
}
const arrowGeo=new THREE.ConeGeometry(2.6,9.5,10), dotGeo=new THREE.SphereGeometry(2.8,8,8), upAxis=new THREE.Vector3(0,1,0)
function dimSeg(pts,mat){return new THREE.LineSegments(new THREE.BufferGeometry().setFromPoints(pts.map(p=>new THREE.Vector3(...p))),mat)}
function dimArrow(tip,dir,mat){const c=new THREE.Mesh(arrowGeo,mat),d=dir.clone().normalize();c.quaternion.setFromUnitVectors(upAxis,d);c.position.copy(tip).addScaledVector(d,-4.75);return c}
function fmt(v){return Number.isInteger(v)?String(v):Number(v.toFixed(1)).toString()}
function addDimSpan({parent,cat='struct',label,value,a,b,da,db,labelShift=[0,0,0]}){
  const holder=new THREE.Group(); holder.userData.isDim=true; holder.userData.dimCat=cat
  const va=new THREE.Vector3(...a),vb=new THREE.Vector3(...b),vda=new THREE.Vector3(...da),vdb=new THREE.Vector3(...db)
  const extA=vda.clone().sub(va), extB=vdb.clone().sub(vb)
  const a0=extA.length()>4?va.clone().addScaledVector(extA.clone().normalize(),3):va.clone()
  const a1=extA.length()>.2?vda.clone().addScaledVector(extA.clone().normalize(),6):vda.clone()
  const b0=extB.length()>4?vb.clone().addScaledVector(extB.clone().normalize(),3):vb.clone()
  const b1=extB.length()>.2?vdb.clone().addScaledVector(extB.clone().normalize(),6):vdb.clone()
  holder.add(dimSeg([a0.toArray(),a1.toArray(),b0.toArray(),b1.toArray()],dimMats.structExt))
  holder.add(dimSeg([da,db],dimMats.structLine))
  const spanDir=vdb.clone().sub(vda)
  if(spanDir.length()>14){holder.add(dimArrow(vda,spanDir.clone().negate(),dimMats.structSolid),dimArrow(vdb,spanDir,dimMats.structSolid))}
  parent.add(holder)
  const mid=vda.clone().add(vdb).multiplyScalar(.5).add(new THREE.Vector3(...labelShift))
  dimItems.push({type:'span',parent,holder,cat,label,value,localPos:mid,spanA:vda,spanB:vdb})
}
function addDimLeader({parent,cat='hard',label,value,anchor,tip}){
  const holder=new THREE.Group(); holder.userData.isDim=true; holder.userData.dimCat=cat
  holder.add(dimSeg([anchor,tip],dimMats.hardLine))
  const dot=new THREE.Mesh(dotGeo,dimMats.hardSolid); dot.position.set(...anchor); holder.add(dot)
  parent.add(holder)
  dimItems.push({type:'leader',parent,holder,cat,label,value,localPos:new THREE.Vector3(...tip)})
}

const X=P.hipX, Yr=P.rollY, O=P.offset, U=P.thigh, V=P.shin, Rw=P.wheel.radius
const legOutY=P.legHalfSpan+P.legThickness/2+8
addDimSpan({parent:groups.body,label:'前后髋距',value:fmt(2*X)+' mm',a:[-X,0,40],b:[X,0,40],da:[-X,0,170],db:[X,0,170],labelShift:[0,0,10]})
addDimSpan({parent:groups.body,label:'髋侧摆距',value:fmt(2*Yr)+' mm',a:[-X,-Yr,0],b:[-X,Yr,0],da:[-X-85,-Yr,0],db:[-X-85,Yr,0],labelShift:[-14,0,0]})
addDimSpan({parent:groups.FLupper,label:'大腿长',value:fmt(U)+' mm',a:[0,legOutY,0],b:[0,legOutY,-U],da:[82,legOutY,0],db:[82,legOutY,-U],labelShift:[18,0,0]})
addDimSpan({parent:groups.FLlower,label:'小腿长',value:fmt(V)+' mm',a:[0,legOutY,0],b:[0,legOutY,-V],da:[62,legOutY,0],db:[62,legOutY,-V],labelShift:[16,0,0]})
addDimSpan({parent:groups.FLwheel,label:'As2-W 7寸胎',value:`Ø${P.wheel.diameter}×${P.wheel.tireWidth}`,a:[Rw*.35,34,-Rw],b:[Rw*.35,34,Rw],da:[Rw+38,34,-Rw],db:[Rw+38,34,Rw],labelShift:[16,0,0]})

// Dynamic hip height in world space
const hHolder=new THREE.Group(); hHolder.userData.isDim=true; hHolder.userData.dimCat='struct'
const hExtGeo=new THREE.BufferGeometry(), hLineGeo=new THREE.BufferGeometry()
hHolder.add(new THREE.LineSegments(hExtGeo,dimMats.structExt),new THREE.LineSegments(hLineGeo,dimMats.structLine))
const hBot=new THREE.Mesh(arrowGeo,dimMats.structSolid), hTop=new THREE.Mesh(arrowGeo,dimMats.structSolid)
hBot.quaternion.setFromUnitVectors(upAxis,new THREE.Vector3(0,0,-1)); hTop.quaternion.setFromUnitVectors(upAxis,new THREE.Vector3(0,0,1))
hHolder.add(hBot,hTop); scene.add(hHolder)
const hItem={type:'span',parent:scene,holder:hHolder,cat:'struct',label:'车身髋高',value:'310 mm',localPos:new THREE.Vector3(-420,0,155),spanA:new THREE.Vector3(-410,0,0),spanB:new THREE.Vector3(-410,0,310)}
dimItems.push(hItem)
function updateHeightDim(h,rearX){
  const xr=Math.min(-X-110,(rearX||-300)-Rw-42)
  hExtGeo.setFromPoints([new THREE.Vector3(-X-10,0,h),new THREE.Vector3(xr-8,0,h),new THREE.Vector3(xr+36,0,0),new THREE.Vector3(xr-8,0,0)])
  hLineGeo.setFromPoints([new THREE.Vector3(xr,0,0),new THREE.Vector3(xr,0,h)])
  hBot.position.set(xr,0,4.75); hTop.position.set(xr,0,h-4.75)
  hItem.spanA.set(xr,0,0); hItem.spanB.set(xr,0,h); hItem.localPos.set(xr-16,0,h*.5); hItem.value=fmt(h)+' mm'
}

// Hardware callouts (off by default to showcase clean mechanical beauty, one-click toggle!)
const E=P.electronics
addDimLeader({parent:groups.body,label:'GO-M8010-6',value:`Ø${P.motor.outerDiameter}×${P.motor.thickness} · 23.7N·m`,anchor:[-X+73,Yr,46],tip:[-X+50,Yr+85,125]})
addDimLeader({parent:groups.body,label:'Orin Nano DevKit',value:'前舱平铺 79×100×38',anchor:[152,-48,-10],tip:[175,-135,125]})
addDimLeader({parent:groups.body,label:'6S LiPo 6000mAh',value:'中置低重心 162×72×50',anchor:[22,-36,-22],tip:[20,-138,-100]})
addDimLeader({parent:groups.body,label:'STM32H7 小脑',value:'中后舱 65×85×22',anchor:[-98,-40,-26],tip:[-95,-135,125]})
addDimLeader({parent:groups.body,label:'PDB + 28V泄放',value:'后舱 64×82×28',anchor:[-170,-40,-24],tip:[-195,-135,-96]})
addDimLeader({parent:groups.body,label:'宇树 L1/L2 4D雷达',value:'2.5D头框下舱 Ø75×65 -15°',anchor:[452,36,24],tip:[530,105,-35]})
addDimLeader({parent:groups.body,label:'RealSense D435i',value:'2.5D头框上舱 90×25×25',anchor:[478,24,74],tip:[545,90,145]})

function isDimAllowed(item){
  if(item.cat==='struct')return dimStructVisible
  if(item.cat==='hard')return dimHardVisible&&hardwareVisible
  return false
}
function syncDimBtns(){
  const btns=$('dimControls').children
  if(btns[0])btns[0].classList.toggle('on',dimStructVisible)
  if(btns[1])btns[1].classList.toggle('on',dimHardVisible)
  if(btns[2])btns[2].classList.toggle('on',!dimStructVisible&&!dimHardVisible)
}
function renderDimLabels(){
  const overlay=$('dimOverlay'), svg=$('dimSvg')
  overlay.querySelectorAll('.dim-tag').forEach(e=>e.remove()); svg.innerHTML=''
  const W=view.clientWidth, Hh=view.clientHeight; if(!W||!Hh)return
  const placed=[], tmp=new THREE.Vector3(), pa=new THREE.Vector3(), pb=new THREE.Vector3(), dirW=new THREE.Vector3(), camDir=new THREE.Vector3()
  cam.getWorldDirection(camDir)
  for(const item of dimItems){
    if(!isDimAllowed(item)){item.holder.visible=false; continue}
    if(item.type==='span'){
      pa.copy(item.spanA).applyMatrix4(item.parent.matrixWorld)
      pb.copy(item.spanB).applyMatrix4(item.parent.matrixWorld)
      dirW.subVectors(pb,pa)
      if(dirW.length()<1e-3||Math.abs(dirW.normalize().dot(camDir))>.90){item.holder.visible=false; continue}
      pa.project(cam); pb.project(cam)
      if(Math.hypot((pb.x-pa.x)*W*.5,(pb.y-pa.y)*Hh*.5)<18){item.holder.visible=false; continue}
    }
    item.holder.visible=true
    tmp.copy(item.localPos).applyMatrix4(item.parent.matrixWorld).project(cam)
    const sx=(tmp.x+1)*W*.5, sy=(1-tmp.y)*Hh*.5
    if(sx<-40||sx>W+40||sy<-40||sy>Hh+40)continue
    const tag=document.createElement('div'); tag.className='dim-tag '+item.cat
    tag.innerHTML=`<b>${item.label}</b><span>${item.value}</span>`
    tag.style.left=sx+'px'; tag.style.top=sy+'px'; overlay.append(tag)
    placed.push({el:tag,sx,sy,x:sx,y:sy,w:tag.offsetWidth+6,h:tag.offsetHeight+4,cat:item.cat})
  }
  const clamp=p=>{
    const hw=p.w/2, hh=p.h/2
    p.x=Math.max(hw+8,Math.min(W-hw-8,p.x)); p.y=Math.max(hh+10,Math.min(Hh-hh-34,p.y))
    if(p.x-hw<350&&p.y-hh<108)p.y=Math.max(p.y,108+hh)
    if(p.x+hw>W-195&&p.y-hh<56)p.y=Math.max(p.y,56+hh)
  }
  placed.forEach(clamp)
  for(let it=0;it<20;it++){
    let moved=false
    for(let i=0;i<placed.length;i++)for(let j=i+1;j<placed.length;j++){
      const a=placed[i],b=placed[j], ox=(a.w+b.w)/2-Math.abs(a.x-b.x), oy=(a.h+b.h)/2-Math.abs(a.y-b.y)
      if(ox>0&&oy>0){moved=true; if(oy<ox){const dy=(a.y<=b.y?-1:1)*(oy/2+1); a.y+=dy; b.y-=dy}else{const dx=(a.x<=b.x?-1:1)*(ox/2+1); a.x+=dx; b.x-=dx}; clamp(a); clamp(b)}
    }
    if(!moved)break
  }
  const NS='http://www.w3.org/2000/svg'
  for(const p of placed){
    p.el.style.left=p.x.toFixed(1)+'px'; p.el.style.top=p.y.toFixed(1)+'px'
    if(Math.hypot(p.x-p.sx,p.y-p.sy)>10){
      const col=p.cat==='struct'?'#0e7490':'#c2551a'
      const ln=document.createElementNS(NS,'line'); ln.setAttribute('x1',p.sx.toFixed(1)); ln.setAttribute('y1',p.sy.toFixed(1)); ln.setAttribute('x2',p.x.toFixed(1)); ln.setAttribute('y2',p.y.toFixed(1)); ln.setAttribute('stroke',col); ln.setAttribute('stroke-width','1'); ln.setAttribute('stroke-dasharray','3 2'); ln.setAttribute('opacity','.65')
      const dt=document.createElementNS(NS,'circle'); dt.setAttribute('cx',p.sx.toFixed(1)); dt.setAttribute('cy',p.sy.toFixed(1)); dt.setAttribute('r','2.3'); dt.setAttribute('fill',col)
      svg.append(ln,dt)
    }
  }
}

function draw(){
  const a=view.clientWidth/view.clientHeight, half=zoom*Math.max(430,680/a)
  cam.left=-half*a; cam.right=half*a; cam.top=half; cam.bottom=-half; cam.updateProjectionMatrix()
  const r=zoom*Math.max(3100,4500/a)
  cam.up.set(0,0,1)
  cam.position.set(60+r*Math.cos(alt)*Math.cos(az),r*Math.cos(alt)*Math.sin(az),275+r*Math.sin(alt))
  cam.lookAt(60,0,275)
  syncDimBtns()
  cam.updateMatrixWorld(); scene.updateMatrixWorld()
  renderDimLabels()
  renderer.render(scene,cam)
}
function reset(){az=0.88; alt=0.14; zoom=1.12; draw()}
el.ondblclick=reset; el.onpointerdown=e=>el.setPointerCapture(e.pointerId)
el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId)){az-=e.movementX*.009; alt=Math.max(-1.55,Math.min(1.569,alt+e.movementY*.009)); draw()}}
el.onwheel=e=>{e.preventDefault(); zoom=Math.min(2.2,Math.max(.18,zoom*Math.exp(e.deltaY*.001))); draw()}

let q=P.poses.prowl.slice()
function setPose(next){
  let result
  try{result=solve(P,next); $('warn').textContent=''}catch(e){$('warn').textContent=e.message+'，已保留上次姿态'}
  if(result){
    q=next
    for(const [id,mat] of Object.entries(result.M)){
      if(!groups[id])continue
      groups[id].matrix.set(...mat); groups[id].matrixWorldNeedsUpdate=true
    }
    updateHeightDim(q[0],Math.min(result.M.HLlower[3],result.M.HRlower[3]))
    for(const [sh,id] of shadows){const m=result.M[id]; sh.position.set(m[3],m[7],.5); sh.material.opacity=Math.exp(-(m[11]-Rw)/45)}
    $('angles').textContent='        侧摆    髋俯仰    膝屈伸\n'+Object.values(result.angles).map((arr,i)=>['左前','右前','左后','右后'][i]+arr.map(x=>x.toFixed(1).padStart(8)).join('')).join('\n')
    draw()
  }
  document.querySelectorAll('input').forEach((x,i)=>{x.value=q[i]; x.previousElementSibling.value=q[i]+([0,3,4].includes(i)?' mm':'°')})
  Array.from($('modes').children).forEach((x,i)=>x.classList.toggle('on',Object.values(P.poses)[i].join()==q.join()))
}

function button(id,text,fn){const b=document.createElement('button'); b.textContent=text; b.onclick=fn; $(id).append(b)}
function syncFov(){
  for(const g of Object.values(groups))for(const m of g.children){
    if(m.userData.isFov) m.visible=hardwareVisible&&dimHardVisible
  }
}
function setHardware(show){
  hardwareVisible=show
  for(const g of Object.values(groups))for(const m of g.children){
    if(m.userData.isDim)continue
    if(m.userData.isFov){m.visible=show&&dimHardVisible; continue}
    if(m.userData.hardware) m.visible=show
  }
  draw()
}
Object.values(P.poses).forEach((p,i)=>button('modes',['蓄势','低伏','抬腿','轮行','警觉'][i],()=>setPose(p.slice())))
;[['车身髋高',275,495],['车身俯仰',-12,12],['车身侧倾',-8,8],['左前轮抬升',0,175],['前后轮伸展',-25,130]].forEach(([name,min,max],i)=>{
  const lb=document.createElement('label'); lb.innerHTML=name+'<output></output><input type="range" min="'+min+'" max="'+max+'">'
  $('sliders').append(lb); lb.lastChild.oninput=e=>{const next=q.slice(); next[i]=+e.target.value; setPose(next)}
})
;[['斜视',0.88,0.17],['正侧',Math.PI/2,0.01],['正面',0,0.01],['俯视',Math.PI/2,1.57]].forEach(([lb,a,h])=>button('views',lb,()=>{az=a; alt=h; zoom=1.12; draw()}))
button('dimControls','结构尺寸',()=>{dimStructVisible=!dimStructVisible; draw()})
button('dimControls','硬件标注',()=>{dimHardVisible=!dimHardVisible; if(dimHardVisible&&!hardwareVisible)setHardware(true); else {syncFov(); draw()}})
button('dimControls','全部隐藏',()=>{dimStructVisible=false; dimHardVisible=false; syncFov(); draw()})
button('hardware','显示 / 隐藏电控与传感器',()=>setHardware(!hardwareVisible))

$('dimSummary').textContent=`前后髋距 ${2*X} · 髋侧摆距 ${2*Yr} · 偏距 ${O} mm
大腿 ${U} · 小腿 ${V} · 轮距 ${2*(Yr+O+P.wheelCenterYOffset)} mm
全车统一 16× GO-M8010-6 (Ø${P.motor.outerDiameter}×${P.motor.thickness})
As2-W 7英寸充气胎 Ø${P.wheel.diameter}×${P.wheel.tireWidth} (内嵌轮驱)`
$('specInfo').textContent=`双芯架构：Orin Nano + STM32H7 (4路统一 4Mbps RS485)
主供电：6S LiPo 22.2V 直供全车 + 28V 泄放保护
轮端动力：7寸充气胎 + 内嵌 GO-M8010-6 (23.7 N·m / 2.67 m/s)
预估整机：~15.5–17.0 kg（执行器 16×530g + 4胎）`

function size(){renderer.setSize(view.clientWidth,view.clientHeight); draw()}
reset(); size(); new ResizeObserver(size).observe(view); setPose(q)
</script></html>
