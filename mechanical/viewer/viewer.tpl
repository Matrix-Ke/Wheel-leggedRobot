<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>轮式四足机器人 · HX-08LCM</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui;color:#182737;background:#f0f3f5}main{display:grid;grid-template-columns:1fr 330px;height:100dvh}section{position:relative;min-width:0;min-height:0}aside{background:white;padding:22px;overflow:auto}canvas{display:block;touch-action:none;cursor:grab}header,footer{position:absolute;left:4%;top:4%;pointer-events:none}#hub{position:absolute;right:4%;top:4%;z-index:5;padding:8px 11px;border-radius:6px;background:rgba(255,255,255,.86);color:#213448;text-decoration:none;box-shadow:0 2px 8px #1827371a}#hub:hover{background:#213448;color:#fff}footer{top:auto;bottom:4%;color:#526876}b{letter-spacing:2px;color:#bc490c}h1{font-size:32px;margin:4px 0}h2{font-size:16px;margin:8px 0 14px}button{border:0;border-radius:6px;padding:9px 8px;margin:0 5px 5px 0;background:#eef2f5;color:inherit;cursor:pointer}button.on,button:hover{background:#213448;color:white}label{display:block;margin:13px 0 0}output{float:right;font:600 14px monospace}input{width:100%;accent-color:#e86924}hr{border:0;border-bottom:1px solid #e0e7ec;margin:18px 0}pre{line-height:1.65;font-size:13px}small{color:#637787;line-height:1.6}#warn{color:#bc490c}#callouts,#dimOverlay{position:absolute;inset:0;pointer-events:none;overflow:hidden}#dimSvg{position:absolute;inset:0;width:100%;height:100%}.callout{position:absolute;transform:translate(-50%,-50%);padding:5px 8px;border:1px solid #bc490c;border-radius:5px;background:rgba(255,255,255,.9);color:#182737;font:600 12px system-ui;white-space:nowrap;box-shadow:0 2px 8px #18273733}.callout::before{content:'';position:absolute;left:50%;top:100%;height:22px;border-left:1px solid #bc490c}.dim-tag{position:absolute;transform:translate(-50%,-50%);padding:2px 6px;border-radius:4px;font:600 11px/1.35 system-ui,-apple-system,"Noto Sans CJK SC",sans-serif;white-space:nowrap;letter-spacing:.1px;box-shadow:0 1px 6px rgba(24,39,55,.16);transition:opacity .12s ease}.dim-tag.struct{background:rgba(255,255,255,.92);color:#0f3d52;border:1px solid #0e7490}.dim-tag.hard{background:rgba(255,252,247,.92);color:#7c2d12;border:1px solid #c2551a}.dim-tag b{letter-spacing:0;color:inherit;font-weight:700;margin-right:4px}.dim-tag span{font-family:ui-monospace,SFMono-Regular,Consolas,monospace;font-weight:600}@media(max-width:780px){main{grid-template-columns:1fr;grid-template-rows:48dvh 52dvh}h1{font-size:20px}header,footer{font-size:11px}aside{padding:12px 20px}}
</style><main><section id="view"><header><b>机械布局 &nbsp; / &nbsp; HX-08LCM · STEP</b><h1>轮式四足机器人</h1>HX-08LCM × 15　/　硬件包络与姿态预览</header><a id="hub" href="@@HUB@@">返回机械模型总入口</a><div id="dimOverlay"><svg id="dimSvg"></svg></div><div id="callouts"></div><footer>拖动旋转　·　滚轮缩放　·　双击复位视角</footer></section>
<aside><h2>姿态预设</h2><div id="modes"></div><div id="sliders"></div><div id="warn"></div><hr><h2>观察方向</h2><div id="views"></div><hr><h2>结构尺寸标注</h2><div id="dimControls"></div><pre id="dimSummary"></pre><hr><h2>硬件包络</h2><div id="hardware"></div><pre id="servoInfo"></pre><pre id="layoutStatus"></pre><small>深灰为 WonderDuck 7.4V 2200mAh 电池，绿色为 RK3566+EXP 主控叠层，琥珀色为 Wonderduck-PWR 电源板（含背部 IMU），青色为 IMX219 相机（62°），紫色为 VL53L8CX/L5CX 8×8 ToF（45°）；半透明锥体为预留视场。轮端电机与轴承仍为占位包络。</small><hr><h2>左前腿爆炸图</h2><div id="explosion"></div><pre id="explosionInfo"></pre><small>爆炸偏移只用于识别零件，不代表装配间隙。HX-08LCM 耳/盘 M2 机丝已由手册确认；带“候选”字样的轮端/肩螺钉仍需选型与实物复核。</small><hr><h2>关节几何角度　°</h2><pre id="angles"></pre><small>高度以髋侧摆轴中心为基准。角度未经舵机零位映射。仅作运动学探索，未检查碰撞、稳定性或连续负载，不能下发实机。</small></aside></main>
<script>@@LIB@@</script><script>
@@RIG@@
const P=@@PARAM@@, meshes=@@DATA@@, layout=@@LAYOUT@@, $=id=>document.getElementById(id)
const scene=new THREE.Scene(),cam=new THREE.OrthographicCamera(-230,230,160,-160,1,6000),renderer=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})
const view=$('view'), el=renderer.domElement
view.append(el);renderer.setPixelRatio(Math.min(2,devicePixelRatio));scene.background=new THREE.Color(0xf8f8f6)
scene.add(new THREE.HemisphereLight(0xffffff,0xffe5d4,1.94))
for(const pos of [[1,3,4],[-2,-2,1]]){
 const light=new THREE.DirectionalLight(0xffffff,1.97);light.position.set(...pos);scene.add(light)
}
const grid=new THREE.GridHelper(800,40,0xabbac3,0xd4dde2);grid.rotation.x=Math.PI/2;grid.material.transparent=true;grid.material.opacity=.32;scene.add(grid)
const groups={}
const shadowCanvas=document.createElement('canvas');shadowCanvas.width=shadowCanvas.height=128
const ctx=shadowCanvas.getContext('2d'), gr=ctx.createRadialGradient(64,64,0,64,64,64)
gr.addColorStop(0,'rgba(30,33,40,.46)');gr.addColorStop(1,'rgba(30,33,40,0)');ctx.fillStyle=gr;ctx.fillRect(0,0,128,128)
const texture=new THREE.CanvasTexture(shadowCanvas)
const shadows=['FL','FR','HL','HR'].map(n=>{
 const sh=new THREE.Mesh(new THREE.PlaneGeometry(106,55),new THREE.MeshBasicMaterial({map:texture,transparent:true,depthWrite:false}))
 scene.add(sh);return [sh,n+'wheel']
})

const originalGeometry={}, originalEdges={}
for(const [id,n,col,vertices,idx,joint] of meshes){
 if(!groups[id]){groups[id]=new THREE.Group();groups[id].matrixAutoUpdate=false;scene.add(groups[id])}
 const geo=(joint && originalGeometry[vertices]) || new THREE.BufferGeometry()
 if(!geo.attributes.position){
  const [points,faces]=joint?P.oem[vertices]:[vertices,idx]
  geo.setAttribute('position',new THREE.Float32BufferAttribute(points,3));geo.setIndex(faces);geo.computeVertexNormals()
  if(joint)originalGeometry[vertices]=geo
 }
 const isEnvelope=n.includes('_envelope'),isFov=n.endsWith('_fov'),isWd=n.startsWith('wd_')
 const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:'#'+col,roughness:.4,metalness:.10,transparent:isEnvelope||isFov,opacity:isFov?.13:.52,depthWrite:!isFov}))
 m.userData.partName=n;m.userData.hardware=isEnvelope||isFov||isWd
 if(joint){m.matrixAutoUpdate=false;m.matrix.set(...idx)}
 m.userData.joint=joint
 m.userData.frontLeft=n.startsWith('fix_FL')||(joint||id).startsWith('FL')||(n==='roll_mount' && vertices[0]>0 && vertices[1]>0)
 groups[id].add(m)
 if(n!=='tread')m.add(new THREE.LineSegments(joint?(originalEdges[vertices] ||= new THREE.EdgesGeometry(geo,48)):new THREE.EdgesGeometry(geo,36),new THREE.LineBasicMaterial({color:0x0f1a24,transparent:true,opacity:joint?.48:.84})))
}
let az,alt,zoom=1,leg=false,onlyServos=false,fixtures=false,exploded=false,compareMode=location.hash==='#compare'
let dimStructVisible=!P.oem && !compareMode, dimHardVisible=!P.oem && !compareMode
const explosionOffsets={FLroll:[-24,0,18],FLupper:[0,0,42],FLlower:[0,0,-34],FLwheel:[30,0,-18]}
const calloutDefs=[['FLroll','1  Hip / roll HX-08LCM'],['FLupper','2  Upper link + pitch HX-08LCM'],['FLlower','3  Shin link + knee interface'],['FLwheel','4  Wheel motor + wheel axle']]

// 3D engineering dimension lines + screen-space anti-overlap tags
const dimItems=[], dimColors={struct:0x0e7490,hard:0xc2551a}
const dimMats={
 structLine:new THREE.LineBasicMaterial({color:dimColors.struct,transparent:true,opacity:.92}),
 structExt:new THREE.LineBasicMaterial({color:dimColors.struct,transparent:true,opacity:.45}),
 structSolid:new THREE.MeshBasicMaterial({color:dimColors.struct}),
 hardLine:new THREE.LineBasicMaterial({color:dimColors.hard,transparent:true,opacity:.78}),
 hardSolid:new THREE.MeshBasicMaterial({color:dimColors.hard})
}
const arrowGeo=new THREE.ConeGeometry(1.15,4.2,10), dotGeo=new THREE.SphereGeometry(1.25,8,8), upAxis=new THREE.Vector3(0,1,0)
function dimSeg(pts,mat){
 const g=new THREE.BufferGeometry().setFromPoints(pts.map(p=>new THREE.Vector3(...p)))
 return new THREE.LineSegments(g,mat)
}
function dimArrow(tip,dir,mat){
 const c=new THREE.Mesh(arrowGeo,mat), d=dir.clone().normalize()
 c.quaternion.setFromUnitVectors(upAxis,d)
 c.position.copy(tip).addScaledVector(d,-2.1)
 return c
}
function fmtNum(v){return Number.isInteger(v)?String(v):Number(v.toFixed(1)).toString()}
function fmtSize(arr){return arr.map(fmtNum).join('×')}
function addDimSpan({parent,cat='struct',label,value,a,b,da,db,labelShift=[0,0,0],frontLeft=false}){
 const holder=new THREE.Group();holder.userData.isDim=true;holder.userData.dimCat=cat;holder.userData.frontLeft=frontLeft
 const va=new THREE.Vector3(...a),vb=new THREE.Vector3(...b),vda=new THREE.Vector3(...da),vdb=new THREE.Vector3(...db)
 const extA=vda.clone().sub(va), extB=vdb.clone().sub(vb)
 const a0=extA.length()>2?va.clone().addScaledVector(extA.clone().normalize(),1.5):va.clone()
 const a1=extA.length()>.1?vda.clone().addScaledVector(extA.clone().normalize(),2.8):vda.clone()
 const b0=extB.length()>2?vb.clone().addScaledVector(extB.clone().normalize(),1.5):vb.clone()
 const b1=extB.length()>.1?vdb.clone().addScaledVector(extB.clone().normalize(),2.8):vdb.clone()
 const extMat=cat==='struct'?dimMats.structExt:dimMats.hardLine
 const lineMat=cat==='struct'?dimMats.structLine:dimMats.hardLine
 const solidMat=cat==='struct'?dimMats.structSolid:dimMats.hardSolid
 holder.add(dimSeg([a0.toArray(),a1.toArray(),b0.toArray(),b1.toArray()],extMat))
 holder.add(dimSeg([da,db],lineMat))
 const spanDir=vdb.clone().sub(vda)
 if(spanDir.length()>6){
  holder.add(dimArrow(vda,spanDir.clone().negate(),solidMat))
  holder.add(dimArrow(vdb,spanDir,solidMat))
 }
 parent.add(holder)
 const mid=vda.clone().add(vdb).multiplyScalar(.5).add(new THREE.Vector3(...labelShift))
 const item={type:'span',parent,holder,cat,frontLeft,label,value,localPos:mid,spanA:vda,spanB:vdb}
 dimItems.push(item)
 return item
}
function addDimLeader({parent,cat='hard',label,value,anchor,tip,frontLeft=false}){
 const holder=new THREE.Group();holder.userData.isDim=true;holder.userData.dimCat=cat;holder.userData.frontLeft=frontLeft
 const lineMat=cat==='struct'?dimMats.structLine:dimMats.hardLine
 const solidMat=cat==='struct'?dimMats.structSolid:dimMats.hardSolid
 holder.add(dimSeg([anchor,tip],lineMat))
 const dot=new THREE.Mesh(dotGeo,solidMat);dot.position.set(...anchor);holder.add(dot)
 parent.add(holder)
 const item={type:'leader',parent,holder,cat,frontLeft,label,value,localPos:new THREE.Vector3(...tip)}
 dimItems.push(item)
 return item
}

// Build parametric structural & hardware dimension annotations directly from P
const dimRollY=P.fitted?P.fixture.rollY:P.rollY
const dimLinkT=P.manufacturing.linkThickness
const dimUpperSep=P.servo.faceOffset+dimLinkT/2
const dimShinSep=dimUpperSep+dimLinkT+P.servo.plateGap
const dimUpperOut=dimUpperSep+dimLinkT/2
const dimShinOut=dimShinSep+dimLinkT/2
const dimHeadShift=P.fitted?P.fixture.headExtension:0
const dimTrayLen=154, dimTrayW=40, dimTrayT=2

// 1) Main structural dimensions
addDimSpan({
 parent:groups.body,cat:'struct',label:'前后髋距',value:fmtNum(2*P.hipX)+' mm',
 a:[-P.hipX,0,10],b:[P.hipX,0,10],da:[-P.hipX,0,98],db:[P.hipX,0,98],labelShift:[0,0,5]
})
addDimSpan({
 parent:groups.body,cat:'struct',label:'髋侧摆距',value:fmtNum(2*dimRollY)+' mm',
 a:[-P.hipX,-dimRollY,0],b:[-P.hipX,dimRollY,0],da:[-P.hipX-34,-dimRollY,0],db:[-P.hipX-34,dimRollY,0],labelShift:[-6,0,0]
})
addDimSpan({
 parent:groups.body,cat:'struct',label:'底盘托盘',value:`${dimTrayLen}×${dimTrayW}×${dimTrayT} mm`,
 a:[-dimTrayLen/2,0,-10],b:[dimTrayLen/2,0,-10],da:[-dimTrayLen/2,0,-24],db:[dimTrayLen/2,0,-24],labelShift:[0,0,-4]
})
addDimSpan({
 parent:groups.FLroll,cat:'struct',label:'髋偏距',value:fmtNum(P.offset)+' mm',frontLeft:true,
 a:[0,0,14],b:[0,P.offset,14],da:[0,0,40],db:[0,P.offset,40],labelShift:[0,0,4]
})
addDimSpan({
 parent:groups.FLupper,cat:'struct',label:'大腿长',value:`${fmtNum(P.thigh)} mm · t${fmtNum(dimLinkT)}`,frontLeft:true,
 a:[0,dimUpperOut,0],b:[0,dimUpperOut,-P.thigh],da:[32,dimUpperOut,0],db:[32,dimUpperOut,-P.thigh],labelShift:[8,0,0]
})
addDimSpan({
 parent:groups.FLlower,cat:'struct',label:'小腿长',value:fmtNum(P.shin)+' mm',frontLeft:true,
 a:[0,dimShinOut,0],b:[0,dimShinOut,-P.shin],da:[34,dimShinOut,0],db:[34,dimShinOut,-P.shin],labelShift:[8,0,0]
})
addDimSpan({
 parent:groups.FLwheel,cat:'struct',label:'车轮外径',value:'Ø'+fmtNum(2*P.radius)+' mm',frontLeft:true,
 a:[P.radius*.35,P.tireWidth/2+4,-P.radius],b:[P.radius*.35,P.tireWidth/2+4,P.radius],
 da:[P.radius+16,P.tireWidth/2+4,-P.radius],db:[P.radius+16,P.tireWidth/2+4,P.radius],labelShift:[8,0,0]
})
addDimSpan({
 parent:groups.FLwheel,cat:'struct',label:'胎宽',value:fmtNum(P.tireWidth)+' mm',frontLeft:true,
 a:[P.radius,-P.tireWidth/2,-16],b:[P.radius,P.tireWidth/2,-16],
 da:[P.radius+14,-P.tireWidth/2,-24],db:[P.radius+14,P.tireWidth/2,-24],labelShift:[4,0,-5]
})
const neckD1=P.fitted?P.fixture.neckSpacing:29, neckZ1=P.fitted?0:5, neckD2=P.fitted?P.fixture.neckSpacing:28
addDimSpan({
 parent:groups.yaw,cat:'struct',label:'颈轴距',value:`${fmtNum(neckD1)}+${fmtNum(neckD2)} mm`,
 a:[0,0,12],b:[neckD1+neckD2,0,12+neckZ1],da:[0,0,46],db:[neckD1+neckD2,0,46+neckZ1],labelShift:[0,0,4]
})

// Dynamic body hip height dimension line (in world frame, updated in setPose)
const heightDimHolder=new THREE.Group();heightDimHolder.userData.isDim=true;heightDimHolder.userData.dimCat='struct';heightDimHolder.userData.frontLeft=false
const heightExtGeo=new THREE.BufferGeometry(), heightLineGeo=new THREE.BufferGeometry()
heightDimHolder.add(new THREE.LineSegments(heightExtGeo,dimMats.structExt))
heightDimHolder.add(new THREE.LineSegments(heightLineGeo,dimMats.structLine))
const heightArrowBot=new THREE.Mesh(arrowGeo,dimMats.structSolid), heightArrowTop=new THREE.Mesh(arrowGeo,dimMats.structSolid)
heightArrowBot.quaternion.setFromUnitVectors(upAxis,new THREE.Vector3(0,0,-1))
heightArrowTop.quaternion.setFromUnitVectors(upAxis,new THREE.Vector3(0,0,1))
heightDimHolder.add(heightArrowBot,heightArrowTop)
scene.add(heightDimHolder)
const heightDimItem={
 type:'span',parent:scene,holder:heightDimHolder,cat:'struct',frontLeft:false,
 label:'车身髋高',value:fmtNum(P.poses.prowl[0])+' mm',
 localPos:new THREE.Vector3(-P.hipX-52,0,60),
 spanA:new THREE.Vector3(-P.hipX-48,0,0),
 spanB:new THREE.Vector3(-P.hipX-48,0,120)
}
dimItems.push(heightDimItem)
function updateHeightDim(h,rearWheelX){
 const xRef=Math.min(-P.hipX-48,(rearWheelX??(-P.hipX-60))-P.radius-16)
 heightExtGeo.setFromPoints([
  new THREE.Vector3(-P.hipX-4,0,h),new THREE.Vector3(xRef-3,0,h),
  new THREE.Vector3(xRef+18,0,0),new THREE.Vector3(xRef-3,0,0)
 ])
 heightLineGeo.setFromPoints([new THREE.Vector3(xRef,0,0),new THREE.Vector3(xRef,0,h)])
 heightArrowBot.position.set(xRef,0,2.1)
 heightArrowTop.position.set(xRef,0,h-2.1)
 heightDimItem.spanA.set(xRef,0,0)
 heightDimItem.spanB.set(xRef,0,h)
 heightDimItem.localPos.set(xRef-8,0,h*.5)
 heightDimItem.value=fmtNum(h)+' mm'
}

// 2) Major hardware envelope dimensions (all read from P.hardware & P.servo)
const H=P.hardware||{}
if(H.battery){
 const [bx,by,bz]=H.battery.position, [bsx,bsy,bsz]=H.battery.size
 addDimLeader({parent:groups.body,cat:'hard',label:'电池',value:fmtSize(H.battery.size)+' mm',
  anchor:[bx,by-bsy/2,bz-bsz/2+2],tip:[bx-8,by-bsy/2-26,-42]})
}
if(H.controller){
 const [cx,cy,cz]=H.controller.position, [csx,csy,csz]=H.controller.size
 addDimLeader({parent:groups.body,cat:'hard',label:'主控叠层',value:fmtSize(H.controller.size)+' mm',
  anchor:[cx,cy-csy/2,cz-csz/2+4],tip:[cx+8,cy-csy/2-26,-42]})
}
if(H.powerBoard){
 const [px,py,pz]=H.powerBoard.position, [psx,psy,psz]=H.powerBoard.size
 addDimLeader({parent:groups.body,cat:'hard',label:'电源板',value:fmtSize(H.powerBoard.size)+' mm',
  anchor:[px,py-psy/4,pz+2.5],tip:[px-6,py-psy/2-20,pz+21]})
}
addDimLeader({parent:groups.body,cat:'hard',label:'HX-08LCM',
 value:`${fmtNum(P.servo.length)}×${fmtNum(P.servo.bodyWidth)}×${fmtNum(P.servo.caseHeight)} · 跨${P.servo.span}`,
 anchor:[-P.hipX,dimRollY,P.servo.caseHeight/2-2],tip:[-P.hipX+4,dimRollY+28,42]})
if(H.camera){
 const [cx,cy,cz]=H.camera.position, [csx,csy,csz]=H.camera.size
 addDimLeader({parent:groups.head,cat:'hard',label:'IMX219 相机',
  value:`${fmtSize(H.camera.size)} · ${H.camera.fovDeg}°`,
  anchor:[cx+dimHeadShift,cy+csy/2,cz-csz/4],tip:[cx+dimHeadShift+8,cy+38,cz-34]})
}
if(H.tof8x8){
 const [tx,ty,tz]=H.tof8x8.position, [tsx,tsy,tsz]=H.tof8x8.size
 addDimLeader({parent:groups.head,cat:'hard',label:'8×8 ToF',
  value:`${fmtSize(H.tof8x8.size)} · ${H.tof8x8.fovDeg}°`,
  anchor:[tx+dimHeadShift,ty+tsy/2,tz+tsz/2],tip:[tx+dimHeadShift+16,ty+28,tz+32]})
}
if(H.wheelMotor && !P.fitted){
 const wmSize=H.wheelMotor.size, wmCenter=dimShinOut+1.8+5+wmSize[1]/2
 addDimLeader({parent:groups.HLlower,cat:'hard',label:'轮驱包络',value:fmtSize(wmSize)+' mm',
  anchor:[0,-wmCenter,-P.shin],tip:[-22,-wmCenter-18,-P.shin+22]})
}

function isDimAllowed(item){
 if(exploded||compareMode||onlyServos)return false
 if(leg&&!item.frontLeft)return false
 if(item.cat==='struct')return dimStructVisible
 if(item.cat==='hard')return dimHardVisible&&hardwareVisible
 return false
}
function syncDimVisibility(){
 for(const item of dimItems)item.holder.visible=isDimAllowed(item)
 if($('dimControls')){
  const btns=$('dimControls').children
  if(btns[0])btns[0].classList.toggle('on',dimStructVisible)
  if(btns[1])btns[1].classList.toggle('on',dimHardVisible)
  if(btns[2])btns[2].classList.toggle('on',!dimStructVisible&&!dimHardVisible)
 }
}
function renderDimLabels(){
 const overlay=$('dimOverlay'), svg=$('dimSvg')
 Array.from(overlay.querySelectorAll('.dim-tag')).forEach(el=>el.remove())
 svg.innerHTML=''
 const W=view.clientWidth, Hh=view.clientHeight
 if(!W||!Hh)return
 const placed=[]
 const tmp=new THREE.Vector3(), pa=new THREE.Vector3(), pb=new THREE.Vector3(), dirW=new THREE.Vector3(), camDir=new THREE.Vector3()
 cam.getWorldDirection(camDir)
 for(const item of dimItems){
  const allowed=isDimAllowed(item)
  if(!allowed){item.holder.visible=false;continue}
  // Hide foreshortened span dimensions nearly aligned with camera view ray
  if(item.type==='span'){
   pa.copy(item.spanA).applyMatrix4(item.parent.matrixWorld)
   pb.copy(item.spanB).applyMatrix4(item.parent.matrixWorld)
   dirW.subVectors(pb,pa)
   if(dirW.length()<1e-3||Math.abs(dirW.normalize().dot(camDir))>.90){item.holder.visible=false;continue}
   pa.project(cam);pb.project(cam)
   const pxLen=Math.hypot((pb.x-pa.x)*W*.5,(pb.y-pa.y)*Hh*.5)
   if(pxLen<18){item.holder.visible=false;continue}
  }
  item.holder.visible=true
  tmp.copy(item.localPos).applyMatrix4(item.parent.matrixWorld).project(cam)
  const sx=(tmp.x+1)*W*.5, sy=(1-tmp.y)*Hh*.5
  if(sx<-40||sx>W+40||sy<-40||sy>Hh+40)continue
  const el=document.createElement('div')
  el.className='dim-tag '+item.cat
  el.innerHTML=`<b>${item.label}</b><span>${item.value}</span>`
  el.style.left=sx+'px';el.style.top=sy+'px'
  overlay.append(el)
  const w=el.offsetWidth+6, h=el.offsetHeight+4
  placed.push({el,sx,sy,x:sx,y:sy,w,h,cat:item.cat})
 }
 // Keep labels inside canvas and clear of top-left header / top-right hub / bottom footer
 const clamp=p=>{
  const hw=p.w/2, hh=p.h/2
  p.x=Math.max(hw+8,Math.min(W-hw-8,p.x))
  p.y=Math.max(hh+10,Math.min(Hh-hh-34,p.y))
  if(p.x-hw<285&&p.y-hh<104){p.y=Math.max(p.y,104+hh)}
  if(p.x+hw>W-195&&p.y-hh<56){p.y=Math.max(p.y,56+hh)}
 }
 placed.forEach(clamp)
 // Lightweight iterative screen-space collision avoidance
 for(let iter=0;iter<20;iter++){
  let moved=false
  for(let i=0;i<placed.length;i++)for(let j=i+1;j<placed.length;j++){
   const a=placed[i], b=placed[j]
   const ox=(a.w+b.w)/2-Math.abs(a.x-b.x), oy=(a.h+b.h)/2-Math.abs(a.y-b.y)
   if(ox>0&&oy>0){
    moved=true
    if(oy<ox){
     const dy=(a.y<=b.y?-1:1)*(oy/2+1)
     a.y+=dy;b.y-=dy
    }else{
     const dx=(a.x<=b.x?-1:1)*(ox/2+1)
     a.x+=dx;b.x-=dx
    }
    clamp(a);clamp(b)
   }
  }
  if(!moved)break
 }
 const NS='http://www.w3.org/2000/svg'
 for(const p of placed){
  p.el.style.left=p.x.toFixed(1)+'px'
  p.el.style.top=p.y.toFixed(1)+'px'
  if(Math.hypot(p.x-p.sx,p.y-p.sy)>10){
   const col=p.cat==='struct'?'#0e7490':'#c2551a'
   const line=document.createElementNS(NS,'line')
   line.setAttribute('x1',p.sx.toFixed(1));line.setAttribute('y1',p.sy.toFixed(1))
   line.setAttribute('x2',p.x.toFixed(1));line.setAttribute('y2',p.y.toFixed(1))
   line.setAttribute('stroke',col);line.setAttribute('stroke-width','1');line.setAttribute('stroke-dasharray','3 2');line.setAttribute('opacity','.65')
   const dot=document.createElementNS(NS,'circle')
   dot.setAttribute('cx',p.sx.toFixed(1));dot.setAttribute('cy',p.sy.toFixed(1))
   dot.setAttribute('r','2.3');dot.setAttribute('fill',col);dot.setAttribute('opacity','.85')
   svg.append(line,dot)
  }
 }
}

function draw(){
 const a=view.clientWidth/view.clientHeight;const half=zoom*Math.max(154,242/a)
 cam.left=-half*a;cam.right=half*a;cam.top=half;cam.bottom=-half;cam.updateProjectionMatrix()
 let r=zoom*Math.max(1210,1930/a)
 cam.up.set(0,0,1);cam.position.set(25+r*Math.cos(alt)*Math.cos(az),r*Math.cos(alt)*Math.sin(az),95+r*Math.sin(alt))
 if(leg){
  const target=new THREE.Vector3().setFromMatrixPosition(groups.FLlower.matrix)
  target.lerp(new THREE.Vector3().setFromMatrixPosition(groups.FLupper.matrix),.5)
  if(!onlyServos)target.z-=5
  cam.position.add(target).sub(new THREE.Vector3(25,0,95));cam.lookAt(target)
 }else cam.lookAt(25,0,95)
 syncDimVisibility()
 cam.updateMatrixWorld()
 scene.updateMatrixWorld()
 renderDimLabels()
 renderer.render(scene,cam)
 const layer=$('callouts');layer.innerHTML=''
 if(exploded){
  for(const [id,text] of calloutDefs){const p=new THREE.Vector3().setFromMatrixPosition(groups[id].matrix).project(cam);const e=document.createElement('div');e.className='callout';e.textContent=text;e.style.left=((p.x+1)*50)+'%';e.style.top=((1-p.y)*50)+'%';layer.append(e)}
 }
}
function reset(){az=leg?2.54:(P.oem?1.06:.955);alt=P.oem ? .27 : .066;zoom=leg?(onlyServos?.45:.74):(P.fitted?1.22:1.12);draw()}
el.ondblclick=reset;el.onpointerdown=e=>el.setPointerCapture(e.pointerId)
el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId)){az-=e.movementX*.009;alt=Math.max(-1.55,Math.min(1.569,alt+e.movementY*.009));draw()}}
el.onwheel=e=>{e.preventDefault();zoom=Math.min(2,Math.max(.13,zoom*Math.exp(e.deltaY*.001)));draw()}
let q=P.poses.prowl.slice()
function setPose(next){
 let result
 try{result=solve(P,next);$('warn').textContent=''}catch(e){$('warn').textContent=e.message+'，已保留上次姿态'}
 if(result){
  q=next
  for(const [id,mat] of Object.entries(result.M)){
   groups[id].matrix.set(...mat)
   if(exploded&&explosionOffsets[id])groups[id].matrix.premultiply(new THREE.Matrix4().makeTranslation(...explosionOffsets[id]))
   groups[id].matrixWorldNeedsUpdate=true
  }
  updateHeightDim(q[0],Math.min(result.M.HLwheel[3],result.M.HRwheel[3]))
  for(const [sh,id] of shadows){const m=result.M[id];sh.position.set(m[3],m[7],.25);sh.material.opacity=Math.exp(-(m[11]-P.radius)/15)}
  $('angles').textContent='        侧摆    髋俯仰    膝屈伸\n'+Object.values(result.angles).map((arr,i)=>['左前','右前','左后','右后'][i]+arr.map(x=>x.toFixed(1).padStart(8)).join('')).join('\n')
  draw()
 }
 document.querySelectorAll('input').forEach((x,i)=>{x.value=q[i];x.previousElementSibling.value=q[i]+([0,3,7].includes(i)?' mm':'°')})
 Array.from($('modes').children).forEach((x,i)=>x.classList.toggle('on',Object.values(P.poses)[i].join()==q.join()))
}
function button(id,text,fn){const b=document.createElement('button');b.textContent=text;b.onclick=fn;$(id).append(b)}
let hardwareVisible=true
function setHardware(show){
 hardwareVisible=show
 for(const group of Object.values(groups))for(const m of group.children){
  const d=m.userData
  if(d.isDim)continue
  m.visible=(!leg||d.frontLeft)&&(!onlyServos||!!d.joint||(fixtures&&(d.partName.startsWith('fix_')||['shin','cheek','jaw'].includes(d.partName))))&&(!d.hardware||show)
 }
 for(const [sh,id] of shadows)sh.visible=!onlyServos&&(!leg||id==='FLwheel')
 draw()
}
button('dimControls','结构尺寸',()=>{dimStructVisible=!dimStructVisible;draw()})
button('dimControls','硬件尺寸',()=>{dimHardVisible=!dimHardVisible;if(dimHardVisible&&!hardwareVisible)setHardware(true);else draw()})
button('dimControls','全部隐藏',()=>{dimStructVisible=false;dimHardVisible=false;draw()})
$('dimSummary').textContent=`前后髋距 ${fmtNum(2*P.hipX)}  ·  髋侧摆距 ${fmtNum(2*dimRollY)} mm
髋偏距 ${fmtNum(P.offset)}  ·  大腿 ${fmtNum(P.thigh)}  ·  小腿 ${fmtNum(P.shin)} mm
车轮 Ø${fmtNum(2*P.radius)}×${fmtNum(P.tireWidth)}  ·  连杆板厚 ${fmtNum(dimLinkT)} mm
托盘 ${dimTrayLen}×${dimTrayW}×${dimTrayT}  ·  颈轴距 ${fmtNum(neckD1)}+${fmtNum(neckD2)} mm`
if(P.oem){
 document.querySelector('header').innerHTML='<b>HX-08LCM　 /　 原厂舵机替换</b><h1>轮式四足机器人</h1>15 台原厂舵机　 ·　 Fenrir 当前结构　 ·　 示意配色'
 if(P.fitted){
  document.querySelector('header').innerHTML='<b>HX-08LCM　 /　 19 轴可制造安装评审</b><h1>轮式四足机器人</h1>15 关节 + 4 闭环轮驱　 ·　 双侧平板车架　 ·　 闭孔固定座'
  $('warn').insertAdjacentHTML('afterend','<small>已启用髋轮间距、后髋角和头部避让检查。超限时保留上一姿态。仅作试产评审。</small>')
 }
 $('modes').insertAdjacentHTML('beforebegin','<div id="scope"></div>')
 for(const [name,l,o,f] of [['整机',false,false],['左前腿',true,false],['仅舵机',false,true],['左前腿舵机',true,true],...(P.fitted?[['固定座',false,true,true],['左前腿固定座',true,true,true]]:[])]){
  button('scope',name,()=>{exploded=false;leg=l;onlyServos=o;fixtures=!!f;reset();setHardware(hardwareVisible);setPose(q)
   for(const b of $('scope').children)b.classList.toggle('on',b.textContent===name)})
 }
 button('explosion','进入左前腿爆炸图',()=>{exploded=true;leg=true;onlyServos=false;fixtures=false;reset();setHardware(hardwareVisible);setPose(q);$('explosionInfo').textContent=explosionSpec;for(const b of $('scope').children)b.classList.remove('on')})
}
const explosionSpec='1  髋/侧摆：HX-08LCM（双侧 ±Y MX1.25 3P）\n2  髋俯仰：HX-08LCM + 上连杆 3 mm\n3  膝轴：HX-08LCM + 3.5 mm 隔环 + 小腿 3 mm\n4  轮端：HX-08LCM（闭环速度模式）+ Ø13 轮毂驱动轴套 + 外侧支撑轴\n5  舵机耳片：M2×6 低头螺钉（M2 已确认，旋入 1.25 mm）\n6  舵盘：M2×4 叉板 / M2×5 上臂与轮轴套 / M2×8 小腿+隔环（中心 M2.3×4）\n7  车架：双侧 3 mm 平板 + 6× M3×45 铝六角柱'
button('hardware','显示 / 隐藏外设与包络',()=>setHardware(!hardwareVisible))
const servo=P.servo, upper=servo.faceOffset+P.manufacturing.linkThickness/2
$('servoInfo').textContent=`HX-08LCM · WonderDuck 实核参考 mm
轴偏距 ${servo.axisOffset}　总跨 ${servo.span}　25T
盘面间距 ${(2*servo.faceOffset).toFixed(2)}　PCD ${servo.hornPCD}
螺纹 M2（耳/盘）· M2.3×4（轴心）
接口 双侧 ±Y MX1.25 3P · 原配 85 mm
上臂 / 小腿板中心距轴向中面
±${upper.toFixed(2)} / ±${(upper+P.manufacturing.linkThickness+servo.plateGap).toFixed(2)}
公差、花键相位和走线弯折待装机复核`
$('layoutStatus').textContent='基础布局检查：'+(layout.overall?'PASS':'FAIL')+'\n'+layout.checks.map(x=>(x.pass?'✓ ':'✕ ')+x.name).join('\n')
Object.values(P.poses).forEach((p,i)=>button('modes',['蓄势','低伏','抬腿','轮行','警觉'][i],()=>setPose(p.slice())))
;[['车身高度',70,145],['车身俯仰',-6,6],['车身侧倾',-5,5],['左前轮抬升',0,28],['头部左右',-35,35],['低头 / 抬头',-20,28],['头部侧倾',-15,15],['前轮前伸',12,111]].forEach(([name,min,max],i)=>{
 let label=document.createElement('label');label.innerHTML=name+'<output></output><input type="range" min="'+min+'" max="'+max+'">'
 $('sliders').append(label);label.lastChild.oninput=e=>{let next=q.slice();next[i]=+e.target.value;setPose(next)}
})
;[['斜视',.955,.066],['正侧',Math.PI/2,.02],['正面',0,.01],['俯视',Math.PI/2,1.57]].forEach(([label,a,h])=>button('views',label,()=>{az=a;alt=h;zoom=P.oem?1:1.12;draw()}))
function size(){renderer.setSize(view.clientWidth,view.clientHeight);draw()}
reset();size();new ResizeObserver(size).observe(view);setPose(q)
if(P.oem){
 setHardware(false)
 $('scope').children[({'#leg':1,'#servos':2,'#detail':3,'#seats':4,'#seat':5})[location.hash]||0].click()
 if(location.hash==='#explode')$('explosion').querySelector('button').click()
}
if(Object.hasOwn(P.poses,location.hash.slice(1))) setPose(P.poses[location.hash.slice(1)].slice())
if(location.hash==='#compare'){
 document.querySelector('main').style='position:absolute;visibility:hidden;inset:0'
 const board=document.createElement('div');document.body.append(board)
 board.style='background:#f8f8f6;display:grid;grid-template-rows:repeat(3,1fr);height:100vh'
 renderer.setPixelRatio(1);const w=innerWidth,h=Math.floor(innerHeight/3)
 renderer.setSize(w,h);grid.visible=false
 for(const [key,label,z] of [['prowl','01　蓄势',95],['low','02　低伏',72],['step','03　抬腿',92]]){
   setPose(P.poses[key]);cam.left=-265;cam.right=265;cam.top=265*h/w;cam.bottom=-cam.top;cam.updateProjectionMatrix()
   cam.position.set(22+1500*Math.cos(.92),1500*Math.sin(.92),z+58);cam.lookAt(22,0,z)
   renderer.render(scene,cam)
   const layer=document.createElement('div');layer.style='position:relative;border-top:1px solid #ddd;overflow:hidden'
   layer.innerHTML='<img width="100%" src="'+el.toDataURL()+'"><b style="position:absolute;left:3%;top:7%;font-size:16px">'+label+'</b>'
   board.append(layer)
 }
}
</script></html>
