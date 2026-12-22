<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>轮式四足机器人 · HX-08LCM</title>
<style>
*{box-sizing:border-box}body{margin:0;font:14px system-ui;color:#182737;background:#f0f3f5}main{display:grid;grid-template-columns:1fr 330px;height:100dvh}section{position:relative;min-width:0;min-height:0}aside{background:white;padding:22px;overflow:auto}canvas{display:block;touch-action:none;cursor:grab}header,footer{position:absolute;left:4%;top:4%;pointer-events:none}footer{top:auto;bottom:4%;color:#526876}b{letter-spacing:2px;color:#bc490c}h1{font-size:32px;margin:4px 0}h2{font-size:16px;margin:8px 0 14px}button{border:0;border-radius:6px;padding:9px 8px;margin:0 5px 5px 0;background:#eef2f5;color:inherit;cursor:pointer}button.on,button:hover{background:#213448;color:white}label{display:block;margin:13px 0 0}output{float:right;font:600 14px monospace}input{width:100%;accent-color:#e86924}hr{border:0;border-bottom:1px solid #e0e7ec;margin:18px 0}pre{line-height:1.65;font-size:13px}small{color:#637787;line-height:1.6}#warn{color:#bc490c}@media(max-width:780px){main{grid-template-columns:1fr;grid-template-rows:48dvh 52dvh}h1{font-size:20px}header,footer{font-size:11px}aside{padding:12px 20px}}
</style><main><section id="view"><header><b>机械设计 &nbsp; / &nbsp; v0.1.0</b><h1>轮式四足机器人</h1>HX-08LCM × 15　/　姿态预览</header><footer>拖动旋转　·　滚轮缩放　·　双击复位视角</footer></section>
<aside><h2>姿态预设</h2><div id="modes"></div><div id="sliders"></div><div id="warn"></div><hr><h2>观察方向</h2><div id="views"></div><hr><h2>关节几何角度　°</h2><pre id="angles"></pre><small>高度以髋侧摆轴中心为基准。角度未经舵机零位映射。仅作运动学探索，未检查碰撞、稳定性或连续负载，不能下发实机。</small></aside></main>
<script>@@LIB@@</script><script>
@@RIG@@
const P=@@PARAM@@, meshes=@@DATA@@, $=id=>document.getElementById(id)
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

for(const [id,n,col,vertices,idx] of meshes){
 if(!groups[id]){groups[id]=new THREE.Group();groups[id].matrixAutoUpdate=false;scene.add(groups[id])}
 const geo=new THREE.BufferGeometry()
 geo.setAttribute('position',new THREE.Float32BufferAttribute(vertices,3));geo.setIndex(idx);geo.computeVertexNormals()
 const m=new THREE.Mesh(geo,new THREE.MeshStandardMaterial({color:'#'+col,roughness:.4,metalness:.10}))
 groups[id].add(m)
 if(n!=='tread')m.add(new THREE.LineSegments(new THREE.EdgesGeometry(geo,36),new THREE.LineBasicMaterial({color:0x0f1a24,transparent:true,opacity:.84})))
}
let az,alt,zoom=1
function draw(){
 const a=view.clientWidth/view.clientHeight;const half=zoom*Math.max(154,242/a)
 cam.left=-half*a;cam.right=half*a;cam.top=half;cam.bottom=-half;cam.updateProjectionMatrix()
 let r=zoom*Math.max(1210,1930/a)
 cam.up.set(0,0,1);cam.position.set(25+r*Math.cos(alt)*Math.cos(az),r*Math.cos(alt)*Math.sin(az),95+r*Math.sin(alt))
 cam.lookAt(25,0,95);renderer.render(scene,cam)
}
function reset(){az=.955;alt=.066;zoom=1;draw()}
el.ondblclick=reset;el.onpointerdown=e=>el.setPointerCapture(e.pointerId)
el.onpointermove=e=>{if(el.hasPointerCapture(e.pointerId)){az-=e.movementX*.009;alt=Math.max(-1.55,Math.min(1.569,alt+e.movementY*.009));draw()}}
el.onwheel=e=>{e.preventDefault();zoom=Math.min(2,Math.max(.45,zoom*Math.exp(e.deltaY*.001)));draw()}
let q=P.poses.prowl.slice()
function setPose(next){
 let result
 try{result=solve(P,next);$('warn').textContent=''}catch(e){$('warn').textContent=e.message+'，已保留上次姿态'}
 if(result){
  q=next
  for(const [id,mat] of Object.entries(result.M)){groups[id].matrix.set(...mat);groups[id].matrixWorldNeedsUpdate=true}
  for(const [sh,id] of shadows){const m=result.M[id];sh.position.set(m[3],m[7],.25);sh.material.opacity=Math.exp(-(m[11]-P.radius)/15)}
  $('angles').textContent='        侧摆    髋俯仰    膝屈伸\n'+Object.values(result.angles).map((arr,i)=>['左前','右前','左后','右后'][i]+arr.map(x=>x.toFixed(1).padStart(8)).join('')).join('\n')
  draw()
 }
 document.querySelectorAll('input').forEach((x,i)=>{x.value=q[i];x.previousElementSibling.value=q[i]+([0,3,7].includes(i)?' mm':'°')})
 Array.from($('modes').children).forEach((x,i)=>x.classList.toggle('on',Object.values(P.poses)[i].join()==q.join()))
}
function button(id,text,fn){const b=document.createElement('button');b.textContent=text;b.onclick=fn;$(id).append(b)}
Object.values(P.poses).forEach((p,i)=>button('modes',['蓄势','低伏','抬腿','轮行','警觉'][i],()=>setPose(p.slice())))
;[['车身高度',70,145],['车身俯仰',-6,6],['车身侧倾',-5,5],['左前轮抬升',0,28],['头部左右',-35,35],['低头 / 抬头',-20,28],['头部侧倾',-15,15],['前轮前伸',12,111]].forEach(([name,min,max],i)=>{
 let label=document.createElement('label');label.innerHTML=name+'<output></output><input type="range" min="'+min+'" max="'+max+'">'
 $('sliders').append(label);label.lastChild.oninput=e=>{let next=q.slice();next[i]=+e.target.value;setPose(next)}
})
;[['斜视',.955,.066],['正侧',Math.PI/2,.02],['正面',0,.01],['俯视',Math.PI/2,1.57]].forEach(([label,a,h])=>button('views',label,()=>{az=a;alt=h;zoom=1;draw()}))
function size(){renderer.setSize(view.clientWidth,view.clientHeight);draw()}
reset();size();new ResizeObserver(size).observe(view);setPose(q)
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
