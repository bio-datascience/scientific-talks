"""Deterministic vector geometry and PPI density illustrations.
Requires numpy; density panels are specified model examples, not fitted data.
"""
from pathlib import Path
import json,math
import numpy as np
P=Path(__file__).resolve().parents[1]/'drafts/zurich/figures'
# The 3-part simplex lies in a plane in R^3; projection shown alongside.
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540">']
O=np.array([170.,345.]);project=lambda z:O+135*np.array([z[0]-.65*z[1],-.35*z[0]-.5*z[1]-1.65*z[2]])
V=[project(z) for z in np.eye(3)]
for j in range(3):
 end=project(np.eye(3)[j]*1.18);svg.append(f'<path d="M{O[0]} {O[1]} L{end[0]} {end[1]}" stroke="#aaa" fill="none"/>')
svg.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in V)+'" fill="#d5e5d6" stroke="#0a5416" stroke-width="1.5"/>')
for j in range(3):
 for t in [.25,.5,.75]:
  a=np.zeros(3);a[j]=t;a[(j+1)%3]=1-t;b=np.zeros(3);b[j]=t;b[(j+2)%3]=1-t
  q,r=project(a),project(b);svg.append(f'<path d="M{q[0]} {q[1]} L{r[0]} {r[1]}" stroke="#9ab39e" stroke-width=".6"/>')
x=np.array([.2,.3,.5]);q=project(x);svg.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="4" fill="#b45b35"/>')
T=np.array([[420,325],[660,325],[540,117]],float);q=x@T
svg.append('<polygon points="'+' '.join(f'{a},{b}' for a,b in T)+'" fill="#f2f6f2" stroke="#0a5416" stroke-width="1.5"/>')
for j in range(3):
 for t in [.25,.5,.75]:
  a=np.zeros(3);a[j]=t;a[(j+1)%3]=1-t;b=np.zeros(3);b[j]=t;b[(j+2)%3]=1-t
  q1,r1=a@T,b@T;svg.append(f'<path d="M{q1[0]} {q1[1]} L{r1[0]} {r1[1]}" stroke="#c2d0c3" stroke-width=".6"/>')
svg.append(f'<circle cx="{q[0]}" cy="{q[1]}" r="4" fill="#b45b35"/>');svg.append('</svg>')
(P/'simplex-geometry.svg').write_text(''.join(svg))
# PPI: q(x) = exp(-x^T K x/2) prod_j x_j^eta_j, eta_j>-1.
H=np.eye(3)-np.ones((3,3))/3
cases=[('central',np.array([5.,5.,5.]),np.zeros((3,3))),('skewed',np.array([1.,3.,7.]),np.zeros((3,3))),('multimodal',np.array([2.,2.,2.]),-60*H)]
N=90;triangles=[]
for i in range(N):
 for j in range(N-i):
  a=np.array([i,j,N-i-j])/N;b=np.array([i+1,j,N-i-j-1])/N;c=np.array([i,j+1,N-i-j-1])/N
  triangles.append(np.array([a,b,c]))
  if i+j<N-1:
   d=np.array([i+1,j+1,N-i-j-2])/N;triangles.append(np.array([b,d,c]))
triangles=np.array(triangles);centroids=triangles.mean(axis=1)
T=np.array([[22,260],[298,260],[160,21]],float)
records=[]
for name,eta,K in cases:
 logq=-.5*np.einsum('ni,ij,nj->n',centroids,K,centroids)+np.log(centroids)@eta
 vals=np.exp(logq-logq.max());quad_integral=vals.sum()/(2*N*N)
 density=vals/quad_integral
 assert np.isfinite(density).all() and np.allclose(K,K.T) and np.allclose(K@np.ones(3),0)
 polygons=[]
 for tr,v in zip(triangles,vals):
  # Linear relative-density scale, white to green, independently peak-scaled.
  rgb=(np.array([247,249,245])*(1-v)+np.array([10,84,22])*v).astype(int)
  points=tr@T
  polygons.append('<polygon points="'+' '.join(f'{a:.2f},{b:.2f}' for a,b in points)+f'" fill="rgb({rgb[0]},{rgb[1]},{rgb[2]})"/>')
 out='<svg xmlns="http://www.w3.org/2000/svg" width="320" height="285">'+''.join(polygons)+'<path d="M22 260 L298 260 L160 21 Z" fill="none" stroke="#555" stroke-width="1.2"/></svg>'
 (P/('ppi-'+name+'.svg')).write_text(out)
 records.append(dict(name=name,eta=eta.tolist(),K=K.tolist(),grid=N,quadrature='cell-centroid; area in (x1,x2) coordinates = 1/(2N^2)',display='density divided by maximum on the displayed grid',integral=float(density.sum()/(2*N*N))))
(P/'ppi-density-parameters.json').write_text(json.dumps(records,indent=2))
print('Built simplex geometry and three proper PPI density examples; numerical integrals = 1.')
