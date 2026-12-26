// Evaluate the same inverse kinematics as the viewer. All interval endpoints included.
const fs=require('fs'),vm=require('vm')
const source=fs.readFileSync(__dirname+'/rig.js','utf8')
const solve=vm.runInNewContext(source+'\nsolve',{window:{}})
const p=require('./params.json'), poses=Object.entries(p.poses)
p.audit=true;p.fitted=process.argv.includes('--fit')
const limits=[[70,145],[-6,6],[-5,5],[0,28],[-35,35],[-20,28],[-15,15],[12,111]]
const seen=new Map()
function sample(path,t,q){
 const k=q.map(x=>+x.toFixed(7)).join(',')
 if(!seen.has(k)){
  let result
  try{result=solve(p,q)}catch(e){if(e.message!=='轮心超出可达范围')throw e}
  seen.set(k,{q,paths:[],blocked:[],...result})

 }
 seen.get(k).paths.push([path,t])
}
for(const [a,q] of poses)sample(a,0,q)
if(!process.argv.includes('--presets')){
 for(const [i,[a,q]] of poses.entries()){
  for(const [b,r] of poses.slice(i+1)){
   for(let t=0;t<=100;t++)sample(a+'-'+b,t,q.map((x,k)=>x+(r[k]-x)*t/100))
  }
  limits.forEach(([lo,hi],k)=>{
   for(let t=lo;t<=hi;t++){let v=q.slice();v[k]=t;sample(a+'/'+k,t,v)}
  })
 }
}
if(process.argv.includes('--mixed')){
 for(let i=0;i<256;i++)sample('corner',i,limits.map((pair,k)=>pair[(i>>k)&1]))
 function radical(i,b){let x=0,d=b;while(i>0){x+=i%b/d;i=Math.floor(i/b);d*=b}return x}
 for(let i=1;i<=2048;i++)sample('halton',i,limits.map(([lo,hi],k)=>lo+Math.round((hi-lo)*radical(i,[2,3,5,7,11,13,17,19][k]))))
}
let rows=[...seen.values()]
if(process.argv.includes('--axes')){
 // Free-space joint sweep. Rotate the entire downstream chain around its
 // physical output axis, with other joints held at the drive reference.
 const {mul,R,T}=vm.runInNewContext(source+'\n({mul,R,T})',{window:{}})
 const ref=solve(p,p.poses.drive)
 const valid=rows.filter(r=>r.M&&!r.blocked.length)
 rows=[]
 function sweep(chain,axis,zero,values){
  const root=chain[0], m=ref.M[root]
  const inverse=[m[0],m[4],m[8],0,m[1],m[5],m[9],0,m[2],m[6],m[10],0,0,0,0,1]
  const inv=mul(inverse,T(-m[3],-m[7],-m[11]))
  const lo=Math.min(...values), hi=Math.max(...values), steps=Math.ceil((hi-lo)*2)
  for(let i=0;i<=steps;i++){
   const angle=lo+(hi-lo)*i/steps
   const change=mul(m,R(axis,(angle-zero)*Math.PI/180),inv)
   const M={...ref.M}
   for(const id of chain)M[id]=mul(change,M[id])
   rows.push({joint:root,angle,M})
  }
 }
 for(const n of ['FL','FR','HL','HR']){
  const chain=['roll','upper','lower','wheel'].map(x=>n+x)
  for(const i of [0,1,2])sweep(chain.slice(i),i?1:0,ref.angles[n][i],valid.map(r=>r.angles[n][i]))
 }
 for(const i of [0,1,2])sweep(['yaw','nod','head'].slice(i),2-i,p.poses.drive[4+i],limits[4+i])
}
console.log(JSON.stringify(rows))
