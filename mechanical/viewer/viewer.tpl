<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>轮式四足机器人 · HX-08LCM</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui;color:#182737;background:#f0f3f5}main{display:grid;grid-template-columns:1fr 330px;height:100dvh}section{position:relative;min-width:0;min-height:0}aside{background:white;padding:22px;overflow:auto}canvas{display:block;touch-action:none;cursor:grab}header,footer{position:absolute;left:4%;top:4%;pointer-events:none}#hub{position:absolute;right:4%;top:4%;z-index:5;padding:8px 11px;border-radius:6px;background:rgba(255,255,255,.86);color:#213448;text-decoration:none;box-shadow:0 2px 8px #1827371a}#hub:hover{background:#213448;color:#fff}footer{top:auto;bottom:4%;color:#526876}b{letter-spacing:2px;color:#bc490c}h1{font-size:32px;margin:4px 0}h2{font-size:16px;margin:8px 0 14px}button{border:0;border-radius:6px;padding:9px 8px;margin:0 5px 5px 0;background:#eef2f5;color:inherit;cursor:pointer}button.on,button:hover{background:#213448;color:white}label{display:block;margin:13px 0 0}output{float:right;font:600 14px monospace}input{width:100%;accent-color:#e86924}hr{border:0;border-bottom:1px solid #e0e7ec;margin:18px 0}pre{line-height:1.65;font-size:13px}small{color:#637787;line-height:1.6}#warn{color:#bc490c}#callouts{position:absolute;inset:0;pointer-events:none}.callout{position:absolute;transform:translate(-50%,-50%);padding:5px 8px;border:1px solid #bc490c;border-radius:5px;background:rgba(255,255,255,.9);color:#182737;font:600 12px system-ui;white-space:nowrap;box-shadow:0 2px 8px #18273733}.callout::before{content:'';position:absolute;left:50%;top:100%;height:22px;border-left:1px solid #bc490c}@media(max-width:780px){main{grid-template-columns:1fr;grid-template-rows:48dvh 52dvh}h1{font-size:20px}header,footer{font-size:11px}aside{padding:12px 20px}}
</style><main><section id="view"><header><b>机械布局 &nbsp; / &nbsp; HX-08LCM · STEP</b><h1>轮式四足机器人</h1>HX-08LCM × 15　/　硬件包络与姿态预览</header><a id="hub" href="@@HUB@@">返回机械模型总入口</a><div id="callouts"></div><footer>拖动旋转　·　滚轮缩放　·　双击复位视角</footer></section>
<aside><h2>姿态预设</h2><div id="modes"></div><div id="sliders"></div><div id="warn"></div><hr><h2>观察方向</h2><div id="views"></div><hr><h2>硬件包络</h2><div id="hardware"></div><pre id="servoInfo"></pre><pre id="layoutStatus"></pre><small>深灰为 WonderDuck 7.4V 2200mAh 电池，绿色为 RK3566+EXP 主控叠层，琥珀色为 Wonderduck-PWR 电源板（含背部 IMU），青色为 IMX219 相机（62°），紫色为 VL53L8CX/L5CX 8×8 ToF（45°）；半透明锥体为预留视场。轮端电机与轴承仍为占位包络。</small><hr><h2>左前腿爆炸图</h2><div id="explosion"></div><pre id="explosionInfo"></pre><small>爆炸偏移只用于识别零件，不代表装配间隙。HX-08LCM 耳/盘 M2 机丝已由手册确认；带“候选”字样的轮端/肩螺钉仍需选型与实物复核。</small><hr><h2>关节几何角度　°</h2><pre id="angles"></pre><small>高度以髋侧摆轴中心为基准。角度未经舵机零位映射。仅作运动学探索，未检查碰撞、稳定性或连续负载，不能下发实机。</small></aside></main>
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
let az,alt,zoom=1,leg=false,onlyServos=false,fixtures=false,exploded=false
const explosionOffsets={FLroll:[-24,0,18],FLupper:[0,0,42],FLlower:[0,0,-34],FLwheel:[30,0,-18]}
const calloutDefs=[['FLroll','1  Hip / roll HX-08LCM'],['FLupper','2  Upper link + pitch HX-08LCM'],['FLlower','3  Shin link + knee interface'],['FLwheel','4  Wheel motor + wheel axle']]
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
 renderer.render(scene,cam)
 const layer=$('callouts');layer.innerHTML=''
 if(exploded){
  for(const [id,text] of calloutDefs){const p=new THREE.Vector3().setFromMatrixPosition(groups[id].matrix).project(cam);const e=document.createElement('div');e.className='callout';e.textContent=text;e.style.left=((p.x+1)*50)+'%';e.style.top=((1-p.y)*50)+'%';layer.append(e)}
 }
}
function reset(){az=leg?2.54:(P.oem?1.06:.955);alt=P.oem ? .27 : .066;zoom=leg?(onlyServos?.45:.74):(P.fitted?1.22:1);draw()}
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
  m.visible=(!leg||d.frontLeft)&&(!onlyServos||!!d.joint||(fixtures&&(d.partName.startsWith('fix_')||['shin','cheek','jaw'].includes(d.partName))))&&(!d.hardware||show)
 }
 for(const [sh,id] of shadows)sh.visible=!onlyServos&&(!leg||id==='FLwheel')
 draw()
}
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
;[['斜视',.955,.066],['正侧',Math.PI/2,.02],['正面',0,.01],['俯视',Math.PI/2,1.57]].forEach(([label,a,h])=>button('views',label,()=>{az=a;alt=h;zoom=1;draw()}))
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
