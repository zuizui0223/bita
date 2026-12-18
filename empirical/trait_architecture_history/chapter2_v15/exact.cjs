const exact=rows=>{
let groups={};for(let r of rows)(groups[r.reg+r.ids.length]??=[]).push(r)
let perm=a=>a.length?a.flatMap((e,i)=>perm(a.filter((_,j)=>i!==j)).map(x=>[e,...x])):[[]]
let sum=a=>a.reduce((x,y)=>x+y,0)
return [0,1].map(k=>{let den=0,vals=[0],used=[]
for(let rr of Object.values(groups)){
let x=rr.map(r=>1-Math.max(...r.counts)/r.ids.length),y=rr.map(r=>r.mean[k]);if(new Set(x).size<2)continue
used.push(rr.map(r=>r.pop))
x=x.map(v=>v-sum(x)/x.length)
den+=sum(x.map(v=>v*v));let q=perm(y).map(z=>sum(z.map((v,i)=>v*x[i])))
vals=vals.flatMap(v=>q.map(w=>v+w))
}return {used,slope:vals[0]/den,n:vals.length,p:vals.filter(v=>Math.abs(v)>=Math.abs(vals[0])-1e-12).length/vals.length}})}
const x=JSON.parse(require('fs').readFileSync(process.argv[2],'utf8'))
const result={}
for(const t of ['T4','T5','T6']){
 const rr=x[t].rows.filter(r=>r.ids.length===4)
 if(rr.length!==8)throw Error('unexpected matched populations')
 result[t]={full:exact(rr),omit:Object.fromEntries(rr.map(r=>[r.pop,exact(rr.filter(a=>a!==r)).map(q=>q.slope)]))}
}
console.log(JSON.stringify(result,null,2))
