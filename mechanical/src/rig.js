// mm, degrees; X forward, Y left, Z up. Flat row-major transforms.
const rad=Math.PI/180, I=[1,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1]
function mul(...args){
 return args.reduce((a,b)=>a.map((_,i)=>[0,1,2,3].reduce((v,k)=>v+a[(i&12)+k]*b[4*k+i%4],0)))
}
function T(x,y,z){let m=I.slice(); m[3]=x;m[7]=y;m[11]=z;return m}
function R(axis,q){
 const i=(axis+1)%3,j=(axis+2)%3,m=I.slice()
 m[i*5]=m[j*5]=Math.cos(q);m[i*4+j]=-Math.sin(q);m[j*4+i]=Math.sin(q);return m
}
function invPoint(m,p){return [0,1,2].map(i=>p.reduce((v,x,k)=>v+(x-m[k*4+3])*m[k*4+i],0))}
function solve(P,[height,pitch,roll,lift,yaw,nod,tilt,reach]){
 const body=mul(T(0,0,height),R(1,-pitch*rad),R(0,roll*rad))
 const M={body}, angles={}
 for(const f of [1,-1])for(const s of [1,-1]){
  const n=(f>0?'F':'H')+(s>0?'L':'R')
  const anchor=mul(body,T(f*P.hipX,s*P.rollY,0))
  const front=f>0, up=n==='FL'?lift:0
  const extension=front?reach-up*1.55:reach*.91
  const target=[f*(P.hipX+extension),s*(P.rollY+P.offset),P.radius+(n==='FL'?lift:0)]
  const [x,y,z]=invPoint(anchor,target)
  const d=Math.sqrt(y*y+z*z-P.offset**2)
  const a=Math.atan2(y,-z)-Math.atan2(s*P.offset,d)
  const u=P.thigh,v=P.shin, c=(x*x+d*d-u*u-v*v)/(2*u*v)
  if(!(Math.abs(c)<1))throw Error('轮心超出可达范围')
  const k=-Math.acos(c),h=Math.atan2(-x,d)-Math.atan2(v*Math.sin(k),u+v*Math.cos(k))
  M[n+'roll']=mul(anchor,R(0,a))
  M[n+'upper']=mul(M[n+'roll'],T(0,s*P.offset,0),R(1,h))
  M[n+'lower']=mul(M[n+'upper'],T(0,0,-u),R(1,k))
  M[n+'wheel']=mul(M[n+'lower'],T(0,0,-v),R(1,-k-h))
  angles[n]=[a,h,k].map(r=>r/rad)
  if(Math.hypot(...invPoint(M[n+'wheel'],target))>1e-6)throw Error('轮心误差')
 }
 M.yaw=mul(body,T(102,0,27),R(2,yaw*rad))
 M.nod=mul(M.yaw,T(29,0,5),R(1,nod*rad))
 M.head=mul(M.nod,T(28,0,0),R(0,tilt*rad))
 return {M,angles}
}
if(typeof window==='undefined'){
 const P=require('./params.json')
 for(const pose of Object.values(P.poses))for(let t=0;t<=100;t++)
    solve(P,pose.map((x,i)=>P.poses.drive[i]+(x-P.poses.drive[i])*t/100))
 console.log(JSON.stringify(Object.fromEntries(Object.entries(P.poses).map(([n,q])=>[n,solve(P,q)]))))
}
