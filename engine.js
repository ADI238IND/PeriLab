// All distances are measured in contact radii and speeds in mutual escape velocities.
function normal(x){
 let a=Math.abs(x),t=1/(1+.2316419*a),tail=.3989422804014327*Math.exp(-a*a/2)*t*(.319381530+t*(-.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))))
 return x<0?tail:1-tail
}
function network(x,m){
 let h=x.map((v,i)=>(v-m.mean[i])/m.std[i])
 m.weights.forEach((layer,k)=>{h=m.bias[k].map((b,j)=>{
 let a=h.reduce((s,v,i)=>s+v*layer[i][j],b)
 return k<2?Math.tanh(a):a})})
 return h[0]
}
function risk(d,u,v,s){
 let l=Math.sqrt((u*u+1-1/d)/(d*d-1)),sig=s*u*Math.hypot(1/d,u/((d*d-1)*l)),z=(l-v)/sig
 let base=normal(z),delta=network([Math.max(-6,Math.min(6,z)),u,s,1/d,v/l],MODELS.physics)/1000
 return {l,z,base,p:Math.min(1,Math.max(0,base+delta)),raw:1/(1+Math.exp(-network([d,u,v,s],MODELS.raw)))}
}
function monte(d,u,v,s,n=16384){
 let seed=7919,count=0,rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)+.5)/4294967296
 for(let i=0;i<n;i++){
 let r=Math.sqrt(-2*Math.log(rand())),a=2*Math.PI*rand(),U=Math.abs(u*(1+s*r*Math.cos(a))),V=v+s*u/d*r*Math.sin(a)
 let h=d*V,e=Math.sqrt(Math.max(0,1+4*h*h*(U*U+V*V-1/d)))
 if(2*h*h/(1+e)<=1)count++
 }
 return count/n
}
// Exact conic, body A at origin. Stop at contact or the first periapsis.
function orbit(d,u,v){
 if(v<0){let o=orbit(d,u,-v);o.pts.forEach(p=>p[1]*=-1);return o}
 let h=d*v,A=2*h*v-1,B=2*h*u,q=2*h*h/(1+Math.hypot(A,B)),hit=q<=1
 let end=Math.atan2(B,A)
 if(hit)end-=Math.acos(Math.max(-1,Math.min(1,(2*h*h-1)/Math.hypot(A,B))))
 let pts=[]
 for(let i=0;i<=400;i++){
 let a=end*i/400,r=h<1e-6?d-(d-1)*i/400:2*h*h/(1+A*Math.cos(a)+B*Math.sin(a))
 pts.push([r*Math.cos(a),r*Math.sin(a)])
 }
 return {pts,hit,q,speed:Math.sqrt(u*u+v*v+1-1/d)}
}
if(typeof module!=='undefined')module.exports={risk,monte,orbit}

// Elapsed time from path length / speed, with energy fixing the local speed.
function timeline(pts,d,u,v){
 const times=[0],energy=u*u+v*v-1/d
 let lastSpeed=Math.hypot(u,v)
 for(let i=1;i<pts.length;i++){
  let [x,y]=pts[i],[px,py]=pts[i-1],speed=Math.sqrt(energy+1/Math.hypot(x,y))
  times.push(times[i-1]+2*Math.hypot(x-px,y-py)/(speed+lastSpeed))
  lastSpeed=speed
 }
 return times
}
function wilson(p,n=16384){
 const z=1.959964,k=z*z/n,mid=(p+k/2)/(1+k),width=z*Math.sqrt((p*(1-p)+k/4)/n)/(1+k)
 return [Math.max(0,mid-width),Math.min(1,mid+width)]
}
if(typeof module!=='undefined')Object.assign(module.exports,{timeline,wilson})
