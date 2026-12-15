"""Fresh, frozen-model check with more quadrature nodes and a separate random seed."""
import numpy as np,json
from scipy.special import ndtr
rng=np.random.default_rng(971845)
n=5000
d=rng.uniform(3,18,n)
u=rng.uniform(.3,1.6,n)
s=rng.uniform(.01,.14,n)
l=np.sqrt((u*u+1-1/d)/(d*d-1))
v=l*rng.uniform(.9,1.1,n)
z=(l-v)/(s*u*np.hypot(1/d,u/((d*d-1)*l)))
nodes,w=np.polynomial.hermite.hermgauss(128)
y=np.zeros(n)
for a,b in zip(nodes,w):
    L=np.sqrt(((u*(1+s*a*2**.5))**2+1-1/d)/(d*d-1))
    y+=b*(ndtr((L-v)*d/(s*u))-ndtr((-L-v)*d/(s*u)))/np.sqrt(np.pi)
m=json.load(open('models.json'))['physics']
x=(np.column_stack([z.clip(-6,6),u,s,1/d,v/l])-m['mean'])/m['std']
for i,(W,b) in enumerate(zip(m['weights'],m['bias'])):
    x=x@W+b
    if i<2:x=np.tanh(x)
p=(ndtr(z)+x[:,0]/1000).clip(0,1)
for name,est in [('linear',ndtr(z)),('corrected',p)]:
    print(name,'MAE, p95 and maximum in percentage points:',np.mean(abs(y-est))*100,*np.quantile(abs(y-est)*100,[.95,1]))
assert abs(y-p).mean()<abs(y-ndtr(z)).mean()
