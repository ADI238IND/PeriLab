"""Check nominal contact with independent Cartesian numerical integration."""
from scipy.integrate import solve_ivp
import numpy as np
def rhs(t,z):
    x,y,vx,vy=z
    g=-.5/(x*x+y*y)**1.5
    return [vx,vy,g*x,g*y]
def stop(t,z):return np.hypot(*z[:2])-1
def close(t,z):return z[0]*z[2]+z[1]*z[3]
stop.terminal=close.terminal=True
rng=np.random.default_rng(45)
errors=[];cases=[]
for i in range(150):
    d,u,k=rng.uniform(3,18),rng.uniform(.3,1.6),rng.uniform(.05,2)
    v=k*np.sqrt((u*u+1-1/d)/(d*d-1))
    sol=solve_ivp(rhs,[0,200],[d,0,-u,v],events=[stop,close],rtol=1e-10,atol=1e-12,method='DOP853',max_step=.2)
    assert sol.status==1 and bool(len(sol.t_events[0]))==(k<=1)
    cases.append([d,u,v,sol.t[-1]])
    if k<=1:errors.append(abs(np.linalg.norm(sol.y[2:,-1])-np.sqrt(u*u+v*v+1-1/d)))
print('150/150 matched;',len(errors),'contacts; max normalized speed error',max(errors))
import json,subprocess
js="""const {orbit,timeline}=require('./engine.js')
const rows=JSON.parse(require('fs').readFileSync(0,'utf8'))
console.log(JSON.stringify(rows.map(([d,u,v])=>timeline(orbit(d,u,v).pts,d,u,v).at(-1))))"""
measured=json.loads(subprocess.check_output(['node','-e',js],input=json.dumps(cases).encode()))
ratio=np.abs(np.array(measured)/np.array(cases)[:,3]-1)
print('Max relative event time error',max(ratio))
assert max(ratio)<.001
