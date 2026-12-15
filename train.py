"""Rebuild probability emulators from independent dimensionless two-body encounters."""
import numpy as np,json
from sklearn.neural_network import MLPRegressor
from sklearn.preprocessing import StandardScaler
from scipy.special import expit,logit,ndtr
from pathlib import Path
import os
os.chdir(Path(__file__).resolve().parent)

def sample(n,seed,far=False):
    rng=np.random.default_rng(seed)
    d=rng.uniform(12,18,n) if far else rng.uniform(3,12,n)
    u=rng.uniform(.3,1.6,n)
    s=rng.uniform(.01,.14,n)
    # units: contact radius and mutual escape velocity
    limit=np.sqrt((u*u+1-1/d)/(d*d-1))
    v=rng.uniform(0,2,n)*limit
    # Integrate out transverse noise analytically. Hermite nodes handle radial noise.
    nodes,weights=np.polynomial.hermite.hermgauss(64)
    a,b,c,e=[x[:,None] for x in (d,u,v,s)]
    ur=b*(1+e*nodes*2**.5)
    bound=np.sqrt((ur**2+1-1/a)/(a*a-1))
    y=(ndtr((bound-c)/(e*b/a))-ndtr((-bound-c)/(e*b/a)))@weights/np.sqrt(np.pi)
    # first order uncertainty propagation for critical transverse velocity
    sigma=s*u*np.sqrt(1/d**2+(u/((d*d-1)*limit))**2)
    z=(limit-v)/sigma
    X=np.column_stack([d,u,v,s])
    return X,np.column_stack([np.clip(z,-6,6),u,s,1/d,v/limit]),np.array(y),z

train=sample(18000,806)
sets={'test':sample(4000,807),'far':sample(2000,808,True)}
def score(p,y):
    return {k:round(float(x),7) for k,x in [('mae',abs(p-y).mean()),('rmse',np.mean((p-y)**2)**.5),('p95',np.quantile(abs(p-y),.95))]}
results={}; models={}
for j,name in enumerate(['raw','physics']):
    scale=StandardScaler()
    net=MLPRegressor(hidden_layer_sizes=(32,16),activation='tanh',random_state=44,early_stopping=True,max_iter=500,tol=1e-5,n_iter_no_change=22)
    net.fit(scale.fit_transform(train[j]),(train[2]-ndtr(train[3]))*1000 if j else logit(train[2].clip(.0001,.9999)))
    models[name]=dict(mean=scale.mean_.tolist(),std=scale.scale_.tolist(),weights=[x.tolist() for x in net.coefs_],bias=[x.tolist() for x in net.intercepts_])
    for key,t in sets.items():
        x,f,y,z=t
        out=net.predict(scale.transform(t[j]))
        p=np.clip(ndtr(z)+out/1000,0,1) if j else expit(out)
        results.setdefault(key,{})[name]=score(p,y)
        if j:
            results[key]['nominal']=score((z>=0).astype(float),y)
            results[key]['linearized']=score(ndtr(z),y)
            mask=abs(z)<2
            results[key]['boundary']=dict(n=int(mask.sum()),**score(p[mask],y[mask]))
            np.savetxt(key+'.csv',np.c_[x,y,p,ndtr(z)],delimiter=',',header='distance,inward,transverse,error,reference,model,linearized',comments='',fmt='%.10g')
print(results)
for name,data in [('models',models),('scores',results)]:
    Path(name+'.json').write_text(json.dumps(data,indent=1))
