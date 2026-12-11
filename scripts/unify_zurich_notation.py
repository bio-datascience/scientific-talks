"""Apply explicit, topic-aware notation translations; preserve figure lettering.
Native JSON remains the presentation source; math-arc.tex is a generated reading
companion containing the exact displayed equations, in presentation order.
"""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'drafts/zurich'
d=json.loads((P/'deck.json').read_text());changes=[]
for s in d['slides']:
 title=s['title']
 for key,t in s['textures'].items():
  old=t.get('math')
  if not old:continue
  tex=old
  if title.startswith('c-lasso:'):
   tex=tex.replace('y-Z\\beta','y-L\\beta').replace('Z=\\log X','L=\\log X')
  elif title.startswith('Tree-aggregated'):
   tex=tex.replace('\\gamma','\\alpha').replace('Z\\beta=(ZM)','L\\beta=(LM)').replace('y-ZM','y-LM')
   # With geometric-mean design M, weights belong directly to node coefficients.
   # This corrects the earlier unexplained extra division by subtree size.
   tex=tex.replace('\\frac{w_k}{n_k}|\\alpha_k|','\\omega_k|\\alpha_k|')
   if 'formula1'==key and '1^\\top M' in tex:
    tex=tex.replace('\\qquad\\mathbf1^\\top\\alpha=0.','\\qquad\\mathbf1^\\top\\alpha=0,\\quad\\omega_k=n_k^{-a}.')
  elif title.startswith('trac-m:'):
   tex=tex.replace('u_i^\\top\\alpha_{\\rm cov}','v_i^\\top\\gamma').replace('\\|\\alpha_{\\rm cov}\\|_1','\\|\\gamma\\|_1').replace('Z_{i,(l,m)}','R_{i,(l,m)}')
  elif title.startswith('DStressR:'):
   tex=tex.replace('x_i^\\top\\gamma_a','v_i^\\top\\gamma_a').replace(';x^\\star',';v^\\star')
  elif title.startswith('cosmoDA:'):
   tex=tex.replace('p(x\\mid z)','p(x\\mid v)').replace('\\eta_0+z\\eta_1','\\eta_0+v\\eta_1')
  if tex!=old:
   t['math']=tex;changes.append(dict(slide=s['id'],title=title,object=key,before=old,after=tex))
 if title.startswith('Tree-aggregated'):
  s['notes']=s.get('notes','')+' Zurich notation aligned to trac and trac-m: G=(logX) A diag(s), s_u=1/|L_u|, omega_u=|L_u|^-a, beta=A diag(s) alpha. Geometric averaging and node penalty weights are distinct; no extra divisor in the penalty.'
 elif title.startswith('trac-m:'):
  s['notes']=s.get('notes','')+' Zurich crosswalk: paper U,u_i -> V,v_i; paper Z -> R for pairwise log-ratio design; paper alpha_cov -> gamma. Figure1 retains paper notation.'
 elif title.startswith('DStressR:'):
  s['notes']=s.get('notes','')+' Zurich crosswalk: technical covariates x_i,x-star in manuscript are v_i,v-star here, avoiding confusion with compositional x.'
 elif title.startswith('cosmoDA:'):
  s['notes']=s.get('notes','')+' Zurich crosswalk: original covariate y, earlier slide z -> scalar v. Spatial latent field z(u) remains distinct.'
# Add small editable definitions where model-specific dimensions enter.
def keyline(s,key,txt,y=475):
 if key in s['textures']:return
 s['textures'][key]=dict(width=720,height=540,artwork=None,text=[dict(text=txt,x=25,y=y,width=0,size=12,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0)])
 s['states'][-1]['objects'].append(dict(texture=key,x=0,y=0,width=720,height=540,visible=True,opacity=1))
for s in d['slides']:
 t=s['title']
 if t.startswith('trac-m:'):keyline(s,'notation-key','G = (log X) A diag(s): tree features · V: covariates · R: log-ratios',470)
 elif t.startswith('Viet’s current work'):keyline(s,'notation-key','Figure notation: U → V (covariates); Z → R (log-ratios).',489)
 elif t.startswith('DStressR: construct'):keyline(s,'notation-key','vᵢ: technical covariates · manuscript notation: xᵢ',475)
 elif t.startswith('cosmoDA:'):keyline(s,'notation-key','x ∈ Δ: composition · v: covariate · K = Kᵀ, K1 = 0 · a, b > 0',475)
(P/'deck.json').write_text(json.dumps(d,ensure_ascii=False,indent=2));(P/'deck-data.js').write_text('window.ZURICH_DECK='+json.dumps(d,ensure_ascii=False)+';\n')
registry=dict(common=[dict(symbol='n, p',meaning='observations and measured features; dimensions stated locally'),dict(symbol='X; x_i',meaning='data matrix and observation; compositional and count domains explicitly distinguished'),dict(symbol='L=log X; G=L A diag(s); R',meaning='log-feature design; geometric-mean tree design (A: descendant membership, s: reciprocal leaf counts); pairwise log-ratio design'),dict(symbol='V; v_i',meaning='non-compositional covariate matrix and observation vector; scalar v in cosmoDA'),dict(symbol='beta; alpha; gamma',meaning='leaf coefficients; tree-node coefficients; covariate coefficients'),dict(symbol='u; z(u); mathcal X',meaning='spatial location; latent field; marked point configuration')],localExceptions=['Hadamard factors u,v retain the paper’s notation within that clearly labeled block.','DGrowthR x(t) denotes a latent trajectory, not a compositional vector; time argument distinguishes it.','DStressR L_i,G_i are log reporter and growth summaries, distinct from design matrices by their scalar indices.','BacSC X denotes counts; Y denotes variance-stabilized/scaled expression.','K denotes a component count in the GMM and an interaction matrix in cosmoDA, each introduced locally.','Original scientific figure lettering is unchanged; explicit crosswalks are provided.'],changes=changes)
(P/'notation.json').write_text(json.dumps(registry,ensure_ascii=False,indent=2))
# A LaTeX source companion, deliberately a fragment for inclusion in notes.
lines=['% Zurich mathematical arc: generated from deck.json.', '% LaTeX fragment: include with amsmath, amssymb; no standalone document wrapper.', '% Authored equations remain editable in deck.json. Original figure lettering is unchanged.', '']
section=None
for s in d['slides']:
 math=[t['math'] for t in s['textures'].values() if t.get('math')]
 if not math:continue
 if s['section']!=section:
  section=s['section'];lines+=['\\section*{'+section.replace('→',r'$\to$').replace('·',':').replace('&',r'\&')+'}']
 lines+=['% '+s['id']+' — '+s['title'],'\\subsection*{'+s['title'].replace('&',r'\&').replace('→',r'$\to$')+'}']
 for k,tex in enumerate(math):lines+=['\\begin{equation}',tex[2:-2],r'\label{eq:'+s['id']+'-'+str(k+1)+'}',r'\end{equation}']
 lines+=['']
(P/'math-arc.tex').write_text('\n'.join(lines)+'\n')
# Keep the persisted bridge in sync with its main-deck equations.
bp=P/'cosmoda-bridge.json'
if bp.exists():
 b=json.loads(bp.read_text());b['slides']=[copy.deepcopy(s) for s in d['slides'] if s['sourceId']=='cosmoda-bridge'];bp.write_text(json.dumps(b,ensure_ascii=False,indent=2))
print('Updated',len(changes),'equations; wrote explicit notation crosswalk and LaTeX math arc.')
