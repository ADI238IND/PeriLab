const fs=require('fs'),assert=require('assert')
global.MODELS=require('./models.json')
const {orbit,risk,monte}=require('./engine.js')
for(const set of ['test','far']){
 let sum=0,n=0,max=0
 for(let line of fs.readFileSync(set+'.csv','utf8').trim().split('\n').slice(1)){
 let [d,u,v,s,y,p]=line.split(',').map(Number),r=risk(d,u,v,s)
 max=Math.max(max,Math.abs(r.p-p));sum+=Math.abs(y-r.p);n++
 }
 console.log(set,'MAE',sum/n,'max JS export error',max)
 assert(max<1e-6)
}
for(let d of [3,7,12,18])for(let u of [.3,.9,1.6])for(let k of [0,.001,.7,.999,1,1.001,1.5,2]){
 let v=risk(d,u,0,.08).l*k,o=orbit(d,u,v),distance=a=>Math.hypot(...a)
 assert(Math.abs(distance(o.pts[0])-d)<1e-5)
 assert(Math.abs(distance(o.pts.at(-1))-Math.max(o.q,1))<1e-6)
 if(k!==1)assert(o.hit===(k<1))
}
for(let d of [3,9,18])for(let k of [.9,1,1.1]){
 let v=risk(d,.8,0,.08).l*k
 assert(Math.abs(monte(d,.8,v,.08)-risk(d,.8,v,.08).p)<.02)
}
console.log('96 paths and 9 Monte Carlo comparisons passed')
const {timeline,wilson}=require('./engine.js')
for(const p of [0,.01,.35,.5,.98,1]){
 const [a,b]=wilson(p)
 assert(a>=0&&a<=p+1e-12&&b<=1&&b>=p-1e-12)
}
for(const v of [.01,.1,.2]){
 let o=orbit(7,.8,v),mirror=orbit(7,.8,-v)
 o.pts.forEach(([x,y],i)=>assert(x===mirror.pts[i][0]&&y===-mirror.pts[i][1]))
}
console.log('Wilson intervals and mirrored paths passed')
