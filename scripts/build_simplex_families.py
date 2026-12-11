"""Illustrative simplex densities: exact specified kernels, not fitted data.
Scientific density plots follow Ostner's family overview; all slide labels and
formulas are native text/TeX, separate from the vector density surfaces.
"""
from pathlib import Path
import numpy as np,json
P=Path(__file__).resolve().parents[1]/'drafts/zurich/figures'
N=90;tri=[]
for i in range(N):
 for j in range(N-i):
  a=np.array([i,j,N-i-j])/N;b=np.array([i+1,j,N-i-j-1])/N;c=np.array([i,j+1,N-i-j-1])/N
  tri.append([a,b,c])
  if i+j<N-1:tri.append([b,np.array([i+1,j+1,N-i-j-2])/N,c])
tri=np.array(tri);X=tri.mean(axis=1);L=np.log(X);H=np.eye(3)-np.ones((3,3))/3
mu=np.array([.6,-.7]);Sigma=np.array([[1.1,.65],[.65,.9]]);z=L[:,:2]-L[:,2,None];v=z-mu
cases=[('logistic-normal',-.5*np.einsum('ni,ij,nj->n',v,np.linalg.inv(Sigma),v)-L.sum(axis=1),dict(mu=mu.tolist(),Sigma=Sigma.tolist())),('dirichlet',L@np.array([2.,4.,6.]),dict(alpha=[3,5,7])),('aitchison',-.5*np.einsum('ni,ij,nj->n',L,3*H,L)+L@np.array([.5,2.,4.]),dict(K=(3*H).tolist(),eta=[.5,2,4])),('power',-np.einsum('ni,ij,nj->n',np.sqrt(X),-30*H,np.sqrt(X)),dict(a=.5,b=.5,K=(-30*H).tolist(),eta=[0,0,0]))]
T=np.array([[18,153],[178,153],[98,14]],float);records=[]
for name,logq,params in cases:
 values=np.exp(logq-logq.max());normalizer=values.sum()/(2*N*N);density=values/normalizer
 assert np.isfinite(density).all() and np.isclose(density.sum()/(2*N*N),1)
 out=['<svg xmlns="http://www.w3.org/2000/svg" width="196" height="174">']
 for tr,val in zip(tri,values):
  rgb=(np.array([247,249,245])*(1-val)+np.array([10,84,22])*val).astype(int);pts=tr@T
  out.append('<polygon points="'+' '.join(f'{a:.3f},{b:.3f}' for a,b in pts)+f'" fill="rgb({rgb[0]},{rgb[1]},{rgb[2]})"/>')
 out.append('<path d="M18 153L178 153L98 14Z" fill="none" stroke="#555" stroke-width="1"/></svg>');(P/f'family-{name}.svg').write_text(''.join(out))
 records.append(dict(name=name,parameters=params,display='Illustrative normalized density, separately peak-scaled for each panel; not fitted data',grid=N,quadrature='centroid grid in first two simplex coordinates'))
(P/'simplex-family-parameters.json').write_text(json.dumps(records,indent=2));print('Built four proper model examples.')
