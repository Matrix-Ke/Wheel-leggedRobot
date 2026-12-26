// Regression check for the fitted webpage and the full (mixed + axes) scan.
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict')
const folder=process.argv[2]||__dirname+'/../build/hx-fit'
const read=name=>fs.readFileSync(folder+'/'+name,'utf8')
const html=read('index.html')
const rig=fs.readFileSync(__dirname+'/rig.js','utf8')
assert(html.includes(rig),'Stale viewer kinematics')
const params=JSON.parse(html.split('\nconst P=').at(-1).split(', meshes=')[0])
assert(params.fitted)
const {oem,fitted,...settings}=params
assert.deepEqual(settings,require('./params.json'))
const solve=vm.runInNewContext(rig+'\nsolve',{window:{}})
const summary={tested:0,unreachable:0,blocked:0,contacts:0,accepted:0,transition:0}
for(const row of JSON.parse(read('sweep.json'))){
 summary.tested++
 let result,msg=''
 try{result=solve(params,row.q)}catch(e){msg=e.message}
 const transition=row.paths.filter(([id])=>id.includes('-')).length
 if(transition)assert(result&&!row.contacts.length)
 summary.transition+=transition
 if(!row.angles){assert.equal(msg,'轮心超出可达范围');summary.unreachable++;continue}
 if(row.contacts.length)summary.contacts++
 if(row.blocked.length){assert.equal(msg,row.blocked.join('、'));summary.blocked++;continue}
 assert(result&&row.contacts.length===0,JSON.stringify(row))
 summary.accepted++
}
const axes=JSON.parse(read('axes.json'))
const jointNames=new Set(axes.map(x=>x.joint))
assert.equal(jointNames.size,15)
for(const n of jointNames){
 const a=axes.filter(x=>x.joint===n)
 assert(a.length>1)
 for(let i=1;i<a.length;i++)assert(a[i].angle-a[i-1].angle<=.500001)
}
assert(axes.every(x=>x.contacts.length===0))
assert.equal(summary.transition,1010)
assert.equal(summary.tested,5159)
const staticRows=read('sweep.static.tsv').trim().split('\n')
const flagged=staticRows.filter(line=>/envelope/.test(line)||(/rail/.test(line)&&/fix_|OEM/.test(line)))
assert.deepEqual(flagged,[])
for(const [file,count] of [['prowl.step',19],['front-left.step',4]]){
 const step=read(file)
 for(const key of ['case','insert','bolt','motor','board','socket','rear','bearing','output']){
  const rx=new RegExp("NEXT_ASSEMBLY_USAGE_OCCURRENCE\\('\\d+',\\s*'HX08LCM_\\w+_"+key+"'",'g')
  assert.equal((step.match(rx)||[]).length,count,key)
 }
}
console.log({...summary,axes:axes.length,staticPairs:staticRows.length})
