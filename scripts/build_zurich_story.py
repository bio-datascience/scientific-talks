"""Build the bounded Zurich story pass from preserved native source objects.
All authored prose lives in native text runs and all displayed math in TeX.
Original scientific panels are referenced as figures, with provenance in notes.
"""
from pathlib import Path
import json,copy,textwrap,struct
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'drafts/zurich'
source=json.loads((ROOT/'work/zurich/source-before-story-pass.json').read_text());original=source['slides'];used=set();slides=[];section='';minutes=0
by={s['review']['previousPosition']:i for i,s in enumerate(original) if s['review'].get('previousPosition') is not None}
def native(pos=None,title=None):
 i=by[pos] if pos is not None else next(i for i,s in enumerate(original) if s['title']==title)
 used.add(i);s=copy.deepcopy(original[i]);s['section']=section;s['review'].update(status='keep',reason='Selected for the agreed Zurich narrative; supporting source alternatives are in the backup deck.');slides.append(s);return s

def new(title,subtitle='',notes='',citation=''):
 s=dict(id='',sourceId='zurich-authored-'+str(len(slides)),title=title,textures={},states=[],section=section,notes=notes,citation=citation,review=dict(status='keep',reason='Authored for the agreed visual → modeling → result sequence.',previousPosition=None))
 slides.append(s);s['_objects']=[]
 text(s,title,20,50,25,key='title',wrap=55)
 if subtitle:text(s,subtitle,25,90,17,key='subtitle',wrap=76)
 # Header/subtitle are initial state, content appears through explicit step().
 step(s)
 return s

def obj(s,key,t,x,y,w,h):
 s['textures'][key]=t;s['_objects'].append(dict(texture=key,x=x,y=y,width=w,height=h,visible=True,opacity=1))
def text(s,txt,x,y,size=19,key=None,wrap=67,href=None):
 key=key or 't'+str(len(s['textures']));runs=[]
 for j,line in enumerate(textwrap.wrap(txt,wrap,break_long_words=False,break_on_hyphens=False) or ['']):
  r=dict(text=line,x=x,y=y+j*size*1.28,width=0,size=size,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0)
  if href:r['href']=href
  runs.append(r)
 obj(s,key,dict(width=720,height=540,artwork=None,text=runs),0,0,720,540)
def math(s,tex,y,h=80,size=21):
 key='m'+str(len(s['textures']));obj(s,key,dict(width=672,height=h,artwork=None,text=[],math='\\['+tex+'\\]',mathSize=size),24,y,672,h)
def image(s,name,x,y,w,h):
 f=P/'figures'/name
 with f.open('rb') as z:z.seek(16);iw,ih=struct.unpack('>II',z.read(8))
 ratio=min(w/iw,h/ih);ww,hh=iw*ratio,ih*ratio
 obj(s,'fig'+str(len(s['textures'])),dict(width=iw,height=ih,artwork=dict(src='figures/'+name,x=0,y=0,width=iw,height=ih),text=[]),x+(w-ww)/2,y+(h-hh)/2,ww,hh)
def step(s):s['states'].append(dict(objects=copy.deepcopy(s['_objects'])))
def cite(s,label):text(s,label,24,505,11,wrap=108)
def finish(s):
 if s.get('citation'):cite(s,s['citation'])
 step(s);s.pop('_objects',None)

section='Opening · 4 min'
native(1)
# Match Würzburg's title size, center and first baseline. Never stretch glyphs
# to fill an arbitrary title width; use the actual Helvetica Light metrics.
title_lines=['Playing in microbiology’s backyard:',
 'statistical methods and workflows for',
 'microbial data science across scales']
for texture in slides[-1]['textures'].values():
 for run in texture['text']:
  if run['text'] in title_lines:
   run.update(x=343,y=54.5389+28*title_lines.index(run['text']),width=0,size=23,
              family='Helvetica',weight='300',anchor='middle')
examples=native(2)
# Preserve the original photo sequence and answer, then return to the photos
# for one final reveal linking our analyses of the four microbial settings.
for state in examples['states']:
 for o in state['objects']:
  if o['texture'] in {'AE2C0D58017D8192F4C63761EB8A14EF','12EF0C322DE9AB43A714DBC594842A61'}:o['y']-=7
last=copy.deepcopy(examples['states'][-1])
for o in last['objects']:
 if o['texture']=='6ABFB400268DE2064990FC7B3BA90526':o['visible']=False
examples['_objects']=copy.deepcopy(last['objects'])
for key,label,x,y,url in [
 ('paper-ishtar','Simon et al. (2023), iScience',151,301,'https://doi.org/10.1016/j.isci.2023.107578'),
 ('paper-fram','Bien et al. (2021), trac',517,295,'https://doi.org/10.1038/s41598-021-93645-3'),
 ('paper-biofilm','Feldl et al. (2025), biscot',159,518,'https://doi.org/10.1101/2025.03.28.645895'),
 ('paper-gut','Schwarzmeier & Müller (2026), NeurIPS workshop',535,515,'../../papers/A Generative Latent Neural Spatial Point Process Model for Host–Microbe Spatial Transcriptomics Data_ml4spatialbio2026.pdf'),
]:
 text(examples,label,x,y,9,key=key,wrap=70,href=url)
 for r in examples['textures'][key]['text']:r['anchor']='middle'
step(examples);examples.pop('_objects')
examples['notes']=examples.get('notes','')+' Final reveal: group papers beneath the four original image credits. The mouse-gut photograph is illustrative; Schwarzmeier & Müller analyze the Ntekas spatial transcriptomics dataset. The workshop-paper link points to the user-supplied named-author PDF; no public paper URL is recorded.'
native(4)
technology_overview=native(5)
# Five technologies arranged around the central bacterial world.
placements={
 '9E8BE371066741743F128854B23EC12C':(30,80,223,165),
 '667F5740141EC6A7E25ECAE9C61D1C9F':(410,92,235,81),
 '4AD562AF157B7FE8B45314C3B1576867':(455,82,124,25),
 '9C1A6B13243796CD43787A62843B6B6D':(270,222,155,101),
 '04C839F43FDC514DD4A073AEFDC64D38':(392,385,155,98),
 'B688D963FFCD26F44875CB80A3D314FA':(374,363,190,15),
 '27211C2ED04CA6708F5F19E1769DBE0A':(445,498,128,9),
 '21EEEB694A00F17166241849B4ACF4EB':(100,355,100,121),
 '598CAED521FFBA4221AB359B1958B52F':(40,303,186,51),
}
old_arrows={'4AD562AF157B7FE8B45314C3B1576867','27211C2ED04CA6708F5F19E1769DBE0A','FDCE30AD495238629210044A30655D46','71F659AFD24339C3E7CA436E3EBBDB43','932FFAB5D8D96B7A68F1634F02E4930D','0518E414810BA76E046A58ABB9B0EDF9','EC85916063CC3F4D09CA3314D89ED4BE'}
for state in technology_overview['states']:
 state['objects']=[o for o in state['objects'] if o['texture'] not in old_arrows]
 for o in state['objects']:
  if o['texture'] in placements:
   o['x'],o['y'],o['width'],o['height']=placements[o['texture']]
# One consistent set of outward arrows, retaining editable vector geometry.
(P/'figures/technology-spokes.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540"><defs><marker id="a" markerWidth="7" markerHeight="7" refX="6" refY="3.5" orient="auto"><path d="M0 0L7 3.5L0 7Z"/></marker></defs><g stroke="black" stroke-width="2" marker-end="url(#a)"><path d="M291 228L247 197"/><path d="M407 226L460 179"/><path d="M438 273L488 273"/><path d="M391 333L421 359"/><path d="M280 328L234 359"/></g></svg>')
technology_overview['_objects']=copy.deepcopy(technology_overview['states'][-1]['objects'])
obj(technology_overview,'technology-spokes',dict(width=720,height=540,artwork=dict(src='figures/technology-spokes.svg',x=0,y=0,width=720,height=540),text=[]),0,0,720,540)
image(technology_overview,'spatial-tissue.png',500,231,202,105)
text(technology_overview,'Spatial transcriptomics',499,220,12,key='spatial-label',wrap=40)
text(technology_overview,'Ntekas et al. (2026)',548,346,9,key='spatial-credit',href='https://doi.org/10.1038/s41564-026-02286-7')
added=technology_overview['_objects'][-4:]
for state in technology_overview['states']:state['objects'].extend(copy.deepcopy(added))
technology_overview.pop('_objects')
technology_overview['notes']=technology_overview.get('notes','')+' Spatial transcriptomics: original Ntekas gut tissue panel from the NeurIPS poster; fifth technology between scRNA-seq and flow cytometry.'

section='Community modeling · 14 min'
s=new('Predicting an outcome from compositional data',notes='Positive schematic compositions, each row sums to one; stacked bars use exactly the same entries as X. Color identifies taxa; opacity encodes abundance. Sparse least-squares log-contrast model; intercept unpenalized. The L1 penalty selects a sparse contrast. Full constrained/concomitant formulations are in the appendix. Conceptual data schematic, not an empirical heatmap. Rows are samples, columns are taxa, and y is a sample-level outcome. Taxonomic hierarchy is shown over columns; the model is revealed on the same fixed canvas. Positive inputs after stated preprocessing; zeros require treatment before taking logs.',citation='Aitchison & Bacon-Shone (1984); Simpson, Combettes & Müller (2021).')
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540">']
# A fixed data canvas: eight taxon columns and four sample rows.
colors=['#2f7093','#64a6b0','#9fc5b1','#e6bb76','#cd855b','#947aab','#c7b3d0','#86a26e']
# Positive schematic compositions; every displayed row sums to one.
compositions=[ [.22,.18,.14,.12,.10,.09,.08,.07],
 [.08,.12,.25,.20,.15,.08,.07,.05],
 [.04,.06,.10,.15,.25,.20,.12,.08],
 [.15,.10,.08,.07,.10,.12,.16,.22] ]
for row,values in enumerate(compositions):
 for col,value in enumerate(values):
  svg.append(f'<rect x="{150+col*28}" y="{210+row*28}" width="27" height="27" fill="{colors[col]}" opacity="{.2+value*3}"/>')
 # A stacked composition makes the row-sum constraint visible beside X.
 start=405
 for col,value in enumerate(values):
  svg.append(f'<rect x="{start}" y="{214+row*28}" width="{value*65}" height="18" fill="{colors[col]}"/>')
  start+=value*65
# Brackets, and the supplied hierarchy aligned with the taxon columns.
svg.extend(['<path d="M145 208 H138 V323 H145 M379 208 H386 V323 H379" fill="none" stroke="#333" stroke-width="1.5"/>','<path d="M510 208 H503 V323 H510 M555 208 H562 V323 H555" fill="none" stroke="#333" stroke-width="1.5"/>'])
for row in range(4):svg.append(f'<rect x="512" y="{210+row*28}" width="40" height="27" fill="#dedede"/>')
for base in [0,1,2,3]:
 x1=164+base*56;x2=x1+28;xm=(x1+x2)/2
 svg.append(f'<path d="M{x1} 196 V177 H{x2} V196 M{xm} 177 V159" fill="none" stroke="#555" stroke-width="1.3"/>')
svg.extend(['<path d="M178 159 V143 H234 V159 M290 159 V143 H346 V159 M206 143 V125 H318 V143 M262 125 V114" fill="none" stroke="#555" stroke-width="1.3"/>'])
(P/'figures/composition-data-canvas.svg').write_text(''.join(svg)+'</svg>')
obj(s,'data-canvas',dict(width=720,height=540,artwork=dict(src='figures/composition-data-canvas.svg',x=0,y=0,width=720,height=540),text=[]),0,0,720,540)
text(s,'Taxonomic hierarchy',177,100,16,wrap=35)
text(s,'Taxa',245,203,15);text(s,'Samples',35,265,16)
for j,label in enumerate(['1','2','⋮','n']):
 text(s,label,112,230+j*28,15);text(s,['y₁','y₂','⋮','yₙ'][j],519,230+j*28,17)
text(s,'X',250,352,23);text(s,'y',525,352,23);text(s,'Outcome',500,190,17)
text(s,'Composition',399,190,12,wrap=20);text(s,'Σⱼ xᵢⱼ = 1',403,350,13,wrap=25)
step(s)
math(s,r'y_i=\beta_0+\sum_{j=1}^p\beta_j\log x_{ij}+\varepsilon_i,\qquad\mathbf1^\top\beta=0.',365,55,20);step(s)
math(s,r'\min_{\beta_0,\beta:\,\mathbf1^\top\beta=0}\frac{1}{2n}\|y-\beta_0\mathbf1-L\beta\|_2^2+\lambda\|\beta\|_1,\qquad L=\log X.',428,60,19);finish(s)
s=new('c-lasso: sparse estimation with constraints','Prediction, robustness and scale estimation in one framework',notes='Pedagogical 1/(2n) normalization; intercept omitted. Sigma>0 displayed interior; exact zero residual requires closed perspective.',citation='Simpson et al. (2021), JOSS; Combettes & Müller (2020), EJS.')
math(s,r'\min_{\beta:\,C\beta=0}\;\frac{\|y-Z\beta\|_2^2}{2n}+\lambda\|\beta\|_1,\qquad Z=\log X.',125);step(s)
math(s,r'\min_{\beta,\sigma>0}\;\frac{\|y-Z\beta\|_2^2}{2n\sigma}+\frac\sigma2+\lambda\|\beta\|_1\quad\text{s.t. }C\beta=0.',240);step(s)
text(s,'For log contrasts: C = 1ᵀ. The intercept is unpenalized.',27,400,19);finish(s)
native(7)
s=new('Tree-aggregated predictive modelling (trac)',
 'Tree coding → geometric means → constrained sparse model',
 notes='One cumulative mathematical development. D_k is the descendant-leaf set; M is normalized membership. L=logX; beta=M alpha. With normalized geometric-mean features omega_k=n_k^{-a}. Original separate equation pages retained in backup.',
 citation='Bien, Yan, Simpson & Müller (2021), Scientific Reports.')
math(s,r'A_{ju}=\mathbf1\{j\in\mathcal L_u\},\quad s_u=|\mathcal L_u|^{-1},\quad K=|\mathcal T|-1,\quad A\in\{0,1\}^{p\times K}.',115,65,21);step(s)
math(s,r'G_{iu}=\frac1{|\mathcal L_u|}\sum_{j\in\mathcal L_u}\log x_{ij},\qquad G=(\log X)A\operatorname{diag}(s).',200,70,21);step(s)
math(s,r'\beta=A\operatorname{diag}(s)\alpha,\quad\mathbf1_p^\top\beta=\mathbf1_K^\top\alpha=0,\quad\omega_u=|\mathcal L_u|^{-a}.',290,65,20);step(s)
math(s,r'\min_{\alpha_0,\alpha:\,\mathbf1_K^\top\alpha=0}\frac1n\sum_i\ell(y_i,\alpha_0+G_{i\cdot}\alpha)+\lambda\|\omega\odot\alpha\|_1.',380,80,21);finish(s)
s=new('Predictive modeling with interaction effects','From compositional predictors to community–function landscapes',notes='Formula from MEIN-Bio/StatisticalWorkflows source. Symmetric Theta with zero diagonal; factor1/2 removes duplicate pairs. Predictive statistical interactions do not establish mechanistic or causal interactions.',citation='Existing MEIN-Bio formulation; current interaction-paper citation still to identify.')
math(s,r'y=\beta_0+\sum_j\beta_j\log x_j',125);step(s)
math(s,r'\phantom{y=}+\frac12\sum_{j\ne k}\Theta_{jk}\!\left(\log\frac{x_j}{x_k}\right)^2+\varepsilon,\qquad\mathbf1^\top\beta=0.',220);step(s)
text(s,'Richer models create larger, structured sparse estimation problems.',27,385,20);finish(s)
s=new('From methods to reproducible workflows','q2-classo and q2-gglasso extend QIIME 2',citation='Vlasovets, Schaipp, Simpson, Bolyen, Caporaso & Müller (2026), current manuscript.')
image(s,'q2-workflow.png',22,120,676,345);finish(s)
s=new('ritme',notes='Anja Adamov, Müller & Bokulich (2026), Patterns. Expository CASH notation; all feature/model selection belongs in training validation, with untouched held-out evaluation.')
image(s,'anja-portrait.png',620,24,76,88);text(s,'Anja Adamov',620,129,12,wrap=20);s['states'][0]=dict(objects=copy.deepcopy(s['_objects']))
image(s,'ritme-patterns-title.png',55,100,555,105)
image(s,'ritme-patterns-graphical.png',125,205,470,235);step(s)
math(s,r'(\widehat\phi,\widehat m,\widehat\eta)\in\arg\min_{\phi,m,\eta}\widehat R_{\rm CV}(m_\eta\circ\phi).',450,50,21);step(s)
s['notes']+=' Published Patterns first-page excerpt (title, graphical abstract, authors and In brief), from papers/Adamov2026.pdf, page1. Available online2026, assigned to2027 issue. No redrawing.'
finish(s)
s=new('Multi-stage prediction and inference with trac-m','Constrained screening and sparse log-ratio selection',notes='Tran & Müller (2026), Multi-stage classification and inference for compositional sequencing data. Actual manuscript Figure1, p3. StageIII optional; training and inference samples distinct. Figure labels remain original scientific artwork.')
image(s,'viet-portrait.png',620,24,76,88);text(s,'Viet Tran',620,129,12,wrap=20);s['states'][0]=dict(objects=copy.deepcopy(s['_objects']))
image(s,'viet-workflow-inputs.png',124.50286123032905,145,470.9942775393419,153.43347639484978);step(s)
image(s,'viet-workflow-stages.png',124.50286123032905,298.4334763948498,470.9942775393419,171.56652360515022);finish(s)
s=new('trac-m: screening and interpretable log-ratios','A classification model with covariates and a held-out inference stage',notes='Source Eq5–8. omega weights and w1 source conventions; G=log(X)M. Squared-hinge definition uses positive part; objective normalization follows manuscript.',citation='Tran & Müller (2026), manuscript, Eqs. 5–8.')
math(s,r'\eta_i=\alpha_0+g_i^\top\alpha+u_i^\top\alpha_{\rm cov},\qquad\ell_{\rm sh}(t)=(1-t)_+^2.',118);step(s)
math(s,r'\min\;\frac1{n_{\rm tr}}\sum_{i\in\mathcal D_{\rm tr}}\ell_{\rm sh}(y_i\eta_i)+\lambda(\|\omega\odot\alpha\|_1+w_1\|\alpha_{\rm cov}\|_1)',220,75,19)
math(s,r'\text{s.t. }\mathbf1^\top\alpha=0;\qquad Z_{i,(l,m)}=G_{il}-G_{im}.',305,60);step(s)
text(s,'Lock the selected log-ratios before refitting on held-out observations.',25,420,18);finish(s)
s=new('trac-m: select ratios, then estimate associations','Prediction and inference use different observations',notes='Source Eqs.9–11. R and V are standardized with training-derived transformations in StageII. b denotes StageIII coefficients; selected columns must be full rank and logistic estimates finite. Profile-likelihood intervals conditional on selected model. Predictive evaluation uses training-fitted predictor, not this held-out refit.',citation='Tran & Müller (2026), manuscript, Eqs. 9–11.')
math(s,r'\eta_i^{(2)}=b_0+r_i^\top b+v_i^\top\gamma,\qquad\ell_{\log}(t)=\log(1+e^{-t}).',115,75,20);step(s)
math(s,r'\min_{b_0,b,\gamma}\frac1{n_{\rm tr}}\sum_{i\in\mathcal D_{\rm tr}}\ell_{\log}(y_i\eta_i^{(2)})+\kappa(\|b\|_1+w_2\|\gamma\|_1).',215,80,19);step(s)
text(s,'Fix selected ratios and covariates; refit without the penalty on held-out data.',25,340,19,wrap=75)
math(s,r'\Pr(y_h=1\mid r_{h,S},v_{h,C})=\operatorname{logit}^{-1}(b_0+r_{h,S}^\top b+v_{h,C}^\top\gamma).',380,65,18)
text(s,'Identifiable selected design · conditional coefficient intervals',25,450,14);finish(s)
s=new('Predicting ocean depth zones','Tara Oceans and GRUMP',notes='Actual Figure3 panelsA,B,E; panel-specific AUCs0.99 heldout Tara and0.94 externalGRUMP. Example not average benchmark performance. Depth categories differ by dataset. Source paper currently unpublished.',citation='Tran & Müller (2026), manuscript, Fig. 3A,B,E.')
image(s,'viet-ocean-map.png',25,115,670,165);step(s)
image(s,'viet-ocean-validation.png',300,295,390,180)
math(s,r'\log\frac{\operatorname{gm}(\mathrm{Cyanobacteria})}{\operatorname{gm}(\mathrm{Deltaproteobacteria})}',310,105,14);s['states'][-1] if False else None
# Keep the explanatory ratio separate from the result panels.
last=s['_objects'][-1];last.update(x=25,width=255);s['textures'][last['texture']]['width']=255
finish(s)
s=new('Hadamard parametrization: smooth optimization transfer','A sparse objective and its smooth lifted representation',notes='Original Kolb et al.Fig1; source scientific axes labels preserved. No general global-convergence claim.',citation='Kolb, Müller, Bischl & Rügamer (2026), Machine Learning. doi:10.1007/s10994-026-06997-0')
image(s,'hadamard-transfer.png',25,135,670,205);step(s)
text(s,'Keep the sparse regularizer’s effect while changing the parametrization.',25,390,20);finish(s)
s=new('Smooth optimization for sparse regularization','Hadamard parametrization',notes='Exact l1 variational identity. Global objective equivalence; local-minimum correspondence requires source assumptions. Constraints remain explicit and nonlinear after lifting.',citation='Kolb et al. (2026), Sections 2–3.')
math(s,r'\|\beta\|_1=\min_{u\odot v=\beta}\frac12(\|u\|_2^2+\|v\|_2^2).',120);step(s)
math(s,r'\min_{u,v}\mathcal L(u\odot v)+\frac\lambda2(\|u\|_2^2+\|v\|_2^2).',230);step(s)
math(s,r'C\beta=0\quad\Longrightarrow\quad C(u\odot v)=0.',350,60);finish(s)


# Reviewable reorganization of the compositional block around trac-m.
community=[s for s in slides if s['section'].startswith('Community')]
opening=[s for s in slides if not s['section'].startswith('Community')]
def choose(title):return next(s for s in community if s['title']==title)
prior=copy.deepcopy(choose('c-lasso: sparse estimation with constraints'))
# The main talk retains the fundamental constrained regression; scale model in appendix.
for key,t in prior['textures'].items():
 if t.get('math') and r'\sigma' in t['math']:
  for state in prior['states']:state['objects']=[o for o in state['objects'] if o['texture']!=key]
  t['math']=''
prior['states']=[prior['states'][1],prior['states'][-1]]
appendix=[]
for title in ['c-lasso: sparse estimation with constraints','Tree-aggregated predictive modelling (trac)','trac-m: screening and interpretable log-ratios','trac-m: select ratios, then estimate associations','Smooth optimization for sparse regularization']:
 candidates=[s for s in community if s['title']==title]
 chosen=candidates[-1]
 appendix.append(copy.deepcopy(chosen))
for s in appendix:s['section']='Appendix · compositional modeling'
s=new('Prediction on the microbiome learning repository',notes='Original Table3 from Viet manuscript p6; means and standard deviations across24 tasks. Columns distinguish StageI/II AUC and numbers of selected components and ratios.')
image(s,'viet-mlrepo-performance.png',25,115,670,330);finish(s);minimal=s
s=new('Computational scaling',notes='Original Supplementary Figure4, manuscript p21. slc from trac, FLORAL and slc logistic; regularization path timing, one numerical thread, three repetitions; no cross-validation or StageII fitting in the timing.')
image(s,'viet-runtime-scaling.png',25,105,670,370);finish(s);scaling_main=s
s=new('Obesity classification from microbiome and host data','American Gut Project · 1,742 samples · 1,386 OTUs',notes='Tran & Müller current manuscript Table4 and Results. Mean AUC over ten 80/20 splits: metadata-only logistic0.768; microbiome-only trac0.731; joint trac0.812 at w1=.1. Bars start at zero; no uncertainty intervals claimed. Table4 and exact settings retained in source paper.')
# Source-derived plot: SVG bars only; labels and numbers are native editable text.
bars='<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540">'
for j,(label,value) in enumerate([('Host covariates',.768),('Microbial composition',.731),('Composition + covariates',.812)]):
 y=175+j*90;bars+=f'<rect x="280" y="{y-23}" width="{value*420}" height="34" fill="#0a5416" opacity="{.55 if j<2 else 1}"/>'
text(s,'Host covariates',25,175,18);text(s,'Microbial composition',25,265,18);text(s,'Composition + covariates',25,355,18)
(P/'figures/viet-agp-auc.svg').write_text(bars+'</svg>')
obj(s,'auc-bars',dict(width=720,height=540,artwork=dict(src='figures/viet-agp-auc.svg',x=0,y=0,width=720,height=540),text=[]),0,0,720,540)
for j,v in enumerate([.768,.731,.812]):text(s,f'{v:.3f}',290+v*420,175+j*90,17)
text(s,'Mean held-out AUC',280,430,16);finish(s)
classification=s
s=new('Inference from cell-type compositions in lupus','11 cell types · 352 observations · 260 participants',notes='Tran & Müller Fig2C,D. C: four selected log-ratios refitted in51held-out patients,32SLE19controls; nominal95% profile-likelihood intervals conditional on selected model. cM/pDC estimate1.89 CI0.62,3.56; other intervals includezero. D: differential-abundance comparison from source, not a second held-out ratio test. Detailed selection paths and sample splitting in appendix.')
image(s,'viet-sle-inference.png',40,140,640,300);step(s)
text(s,'Selected log-ratios: inference in 51 held-out patients',28,475,17,wrap=76);finish(s)
singlecell=s
s=new('Regression and microbial association networks',notes='Original figures reused from group homepage: c-lasso coefficient path, SPIEC-EASI Fig1 and NetCoMi workflow. trac hierarchy: Bien et al. Fig1. SPRING Fig1: quantitative-count vs relative-abundance partial correlations. Original figure lettering remains in source images.')
base=copy.deepcopy(s['_objects'])
text(s,'c-lasso',25,135,22);image(s,'classo-prior-art.png',25,170,325,120)
text(s,'trac',395,135,22)
obj(s,'trac-tree-still',dict(width=2006,height=460,artwork=dict(src='figures/trac-paper-figure1.png',x=0,y=0,width=2006,height=1065),text=[]),385,170,310,71.1);step(s)
s['_objects']=copy.deepcopy(base)
text(s,'SPIEC-EASI',25,115,22);image(s,'spiec-prior-art.png',25,130,390,160);step(s)
text(s,'SPRING',40,320,22);image(s,'spring-prior-art.png',35,335,170,170)
text(s,'NetCoMi',445,195,22);image(s,'netcomi-prior-art.png',435,220,260,175);finish(s)
prior_art=s
s=new('trac-m and related methods',notes='Original Table1 from the current Viet manuscript p2, including all model comparisons and source caption.')
image(s,'viet-original-methods-table.png',25,120,670,300);finish(s)
comparison=s
recent_cosmoda=copy.deepcopy(json.loads((P/'cosmoda-bridge.json').read_text())['slides'][0]);recent_cosmoda['section']=section
recent_cosmoda['states']=[st for st in recent_cosmoda['states'] if not any(ob['texture']=='sparse-fit' for ob in st['objects'])]
s=new('Compositional data on the simplex',notes='The 2-simplex is the triangle x1+x2+x3=1 in R3, not a three-dimensional simplex/tetrahedron. Both views show the same composition (.2,.3,.5). This is a geometric schematic.')
obj(s,'simplex-geometry',dict(width=720,height=540,artwork=dict(src='figures/simplex-geometry.svg',x=0,y=0,width=720,height=540),text=[]),0,0,720,540)
for txt,x,y in [('x₁',338,293),('x₂',44,265),('x₃',171,96),('0',157,365),('x₁',410,350),('x₂',655,350),('x₃',531,103)]:text(s,txt,x,y,17)
step(s)
math(s,r'x=(0.2,0.3,0.5)^\top',365,45,20);step(s)
math(s,r'\Delta^{p-1}=\{x\in\mathbb R_{\ge0}^p:\ \mathbf1^\top x=1\},\qquad p=3.',425,60,21);finish(s)
simplex=s
s=new('Interaction models on the simplex',notes='PPI examples, not fitted observations: eta=(5,5,5), K=0; eta=(1,3,7), K=0; eta=(2,2,2), K=-60H, H=I-11T/3. Each eta_j>-1, so the densities are proper on the compact simplex. K1=0 and K symmetric in all cases. Display is peak-scaled density, independently per panel. Cell-centroid quadrature and parameters saved in figures/ppi-density-parameters.json. PPI is an a=1,b=0 special case of the power interaction family.')
for j,(name,label) in enumerate([('central','Central'),('skewed','Asymmetric'),('multimodal','Multimodal')]):
 x=24+j*228
 text(s,label,x+47,125,18)
 obj(s,'density-'+name,dict(width=320,height=285,artwork=dict(src='figures/ppi-'+name+'.svg',x=0,y=0,width=320,height=285),text=[]),x,140,215,191.5)
 for txt,dx,dy in [('x₁',6,208),('x₂',195,208),('x₃',102,8)]:text(s,txt,x+dx,140+dy,12)
step(s)
math(s,r'p(x)\propto\left(\prod_j x_j^{\eta_j}\right)\exp\!\left(-\tfrac12x^\top Kx\right).',370,65,21)
text(s,'K: interaction matrix',25,467,16);text(s,'Relative density; each panel scaled to its maximum',25,490,11);finish(s)
interaction_models=s
# One logical canvas follows the four-family introduction in Ostner's thesis.
s=new('Distributions on the simplex',notes='Adapted conceptual sequence from Ostner2025 Sec2.1–2.2, Fig2.1. Densities are original illustrative examples, not fitted observations; parameters are in figures/simplex-family-parameters.json. Each panel is independently peak-scaled. The family is Aitchison A^(p-1), not the PPI interaction matrix A*. K is symmetric and K1=0 in the Aitchison parametrization; normalization assumptions belong in the appendix. Power model formula here is for a,b>0; the log-log case is defined separately, not by naive substitution into 1/a. The logistic-normal distribution gives a generative model for compositional predictors X; the response Y may be continuous, binary, counts, or another outcome with a suitable loss/link. SPIEC-EASI approximates the latent log-abundance Gaussian graph using CLR covariance; this is not a conditional-independence graph of the constrained proportions.')
base=copy.deepcopy(s['_objects']);accum=copy.deepcopy(base)
family_rows=[
 ('logistic-normal','Logistic normal',r'z=\log(x_{-p}/x_p)\sim\mathcal N_{p-1}(\mu,\Sigma),\qquad\Sigma\succ0.'),
 ('dirichlet','Dirichlet',r'p_D(x)\propto\prod_{j=1}^p x_j^{\alpha_j-1},\qquad\alpha_j>0.'),
 ('aitchison','Aitchison Aᵖ⁻¹',r'p_A(x)\propto\exp\!\left\{-\tfrac12(\log x)^\top K\log x+\eta^\top\log x\right\},\quad K\mathbf1=0.'),
 ('power','Power interactions',r'p_{a,b}(x)\propto\exp\!\left\{-\tfrac1{2a}(x^a)^\top Kx^a+\tfrac1b\eta^\top x^b\right\},\quad a,b>0.'),
]
for j,(name,label,tex) in enumerate(family_rows):
 s['_objects']=copy.deepcopy(accum);x=20+173*j
 text(s,label,x+82,117,16,key='family-label-'+name,wrap=30)
 for run in s['textures']['family-label-'+name]['text']:run['anchor']='middle'
 obj(s,'family-plot-'+name,dict(width=196,height=174,artwork=dict(src='figures/family-'+name+'.svg',x=0,y=0,width=196,height=174),text=[]),x,132,165,146.5)
 accum=copy.deepcopy(s['_objects'])
 text(s,label,27,321,22,key='active-family-'+name,wrap=55)
 math(s,tex,346,90,22)
 text(s,'Illustrative densities on Δ²; each panel scaled to its maximum.',25,464,11,key='density-disclosure-'+name,wrap=100)
 step(s)
s['states']=s['states'][1:];s.pop('_objects');family_intro=s
# Full normalized-density kernels are collected on one appendix canvas.
saved_section=section;section='Appendix · distributions on the simplex'
s=new('Simplex distributions: density models',notes='All densities are with respect to the first p−1 simplex coordinates. The equations are proportional kernels; normalizing constants are omitted. Logistic-normal density includes its Jacobian. Dirichlet alpha>0. Sufficient Aitchison normalizability condition displayed in notes: K symmetric, K1=0, K positive semidefinite and eta_j>−1; a further valid case is K positive definite on 1-perp and sum(eta)+p>=0, encompassing logistic-normal. These are sufficient conditions, not an exhaustive classification. Positive powers a,b>0 give a bounded exponential kernel on the compact simplex for finite symmetric K and finite eta; the exact boundary convention follows the source. Power a=b=0 denotes the separately defined log-log kernel above. See Yu et al.2024 AppendixB.2; do not copy sign and density/log-density typos in the thesis figure.')
for label,y,tex in [
 ('Logistic normal',105,r'p_L(x)\propto\frac{\exp\{-\tfrac12(z-\mu)^\top\Sigma^{-1}(z-\mu)\}}{\prod_jx_j},\quad z=\log(x_{-p}/x_p),\quad\Sigma\succ0.'),
 ('Dirichlet',205,r'p_D(x)\propto\prod_j x_j^{\alpha_j-1},\qquad\alpha_j>0.'),
 ('Aitchison Aᵖ⁻¹',300,r'p_A(x)\propto\exp\{-\tfrac12(\log x)^\top K\log x+\eta^\top\log x\},\quad K=K^\top,\quad K\mathbf1=0.'),
 ('Power interactions',397,r'p_{a,b}(x)\propto\exp\{-\tfrac1{2a}(x^a)^\top Kx^a+\tfrac1b\eta^\top x^b\},\qquad a,b>0.'),
]:
 text(s,label,25,y,18,wrap=65);math(s,tex,y+10,65,19);step(s)
s.pop('_objects');family_details=s;appendix.append(s)
ppi_details=copy.deepcopy(interaction_models);ppi_details['section']=section;appendix.append(ppi_details)
section=saved_section
# Replace explanatory prose with the interaction matrix and the sparse objective.
recent_cosmoda['textures']['heading']['text'][1]['text']='Compositional score matching for differential abundance'
recent_cosmoda['textures']['explain']['text']=[]
Ksvg=['<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540">']
for i in range(4):
 for j in range(4):
  fill='#487e59' if i==j else '#b76946' if abs(i-j)==1 else '#f0f0f0'
  Ksvg.append(f'<rect x="{450+j*27}" y="{158+i*27}" width="25" height="25" fill="{fill}"/>')
Ksvg.append('</svg>');(P/'figures/cosmoda-K.svg').write_text(''.join(Ksvg))
recent_cosmoda['textures']['interaction-matrix']=dict(width=720,height=540,artwork=dict(src='figures/cosmoda-K.svg',x=0,y=0,width=720,height=540),text=[dict(text=v,x=x,y=y,width=0,size=sz,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0) for v,x,y,sz in [('Interaction matrix K',425,135,18),('Sparse off-diagonal entries',408,295,15)]])
for st in recent_cosmoda['states']:
 for ob in st['objects']:
  if ob['texture']=='dep':ob.update(y=115,height=190,width=240)
  if ob['texture']=='density':ob.update(y=325,height=65)
 st['objects'].append(dict(texture='interaction-matrix',x=0,y=0,width=720,height=540,visible=True,opacity=1))
recent_cosmoda['textures']['sparse-fit']=dict(width=670,height=65,artwork=None,text=[],math=r'\[\widehat\theta\in\arg\min_\theta\ \widehat L_{\rm SM}(\theta)+\lambda\|\operatorname{vec}(K_{\rm off})\|_1.\]',mathSize=20)
recent_cosmoda['states'].append(copy.deepcopy(recent_cosmoda['states'][-1]));recent_cosmoda['states'][-1]['objects'].append(dict(texture='sparse-fit',x=25,y=408,width=670,height=65,visible=True,opacity=1))
recent_cosmoda['textures']['notation-key']['text'][0].update(text='K: interactions · η₁: covariate effects · a, b > 0',y=488)
recent_cosmoda['notes']+=' Sparse K graphic is conceptual, not a fitted result. Off-diagonal regularization determines the interaction support; no generic causal or conditional-independence interpretation claimed. Density is for positive powers; log-power limits require their own integrability conditions.'
s=new('cosmoDA analysis of the infant gut microbiome','Malawi and United States · age < 2 years · 97 samples · 13 phyla',notes='Ostner, Li & Müller Fig7b (dissertation p172). Original relative-abundance boxplots and method-specific adjusted p-value stars. Reference phylum Bacteroidetes omitted from DA display. Power phi=.13 selected by Procrustes alignment; zero-replacement sensitivity is in the paper. These are associations, not causal country effects.')
image(s,'cosmoda-microbiome-result.png',35,145,650,290);finish(s)
microbiome_DA=s
s=new('cosmoDA analysis of cell-type compositions in lupus','352 observations · 11 cell types · 208 SLE and 144 control observations',notes='Ostner, Li & Müller Fig6b (dissertation p170). Original relative-abundance boxplots and method-specific adjusted p-value stars. NK reference omitted from DA display. Power phi=.22. cosmoDA did not call cM DA in this analysis; model- and reference-dependent association statement, not an absolute-count estimator.')
image(s,'cosmoda-lupus-result.png',35,145,650,290);finish(s)
lupus_DA=s
# Full mathematical formulations are distinct appendix canvases.
old_section=section;section='Appendix · cosmoDA'
s=new('cosmoDA: density and covariate effects',notes='Ostner et al. Methods Eqs2–4; Yu et al.2024. Positive a,b displayed. Zero powers are log limits with additional integrability restrictions. K fixed across covariate values. Identifiability restrictions are applied in the selected parameterization.')
math(s,r'\Delta^{p-1}=\{x\ge0:\mathbf1^\top x=1\},\quad\eta(v)=\eta_0+v\eta_1.',110,60);step(s)
math(s,r'p_\theta(x\mid v)=\frac1{Z(\theta,v)}\exp\!\left\{-\frac1{2a}(x^a)^\top Kx^a+\frac1b\eta(v)^\top x^b\right\}.',210,90,20);step(s)
math(s,r'K=K^\top,\quad K\mathbf1=0,\quad a,b>0,\quad\theta=(\operatorname{vec}K,\eta_0,\eta_1).',345,65,20)
text(s,'K: interaction matrix · η₁: covariate effects',25,465,17);finish(s);appendix.append(s)
s=new('cosmoDA: generalized score matching',notes='Profile x_p=1-sum_{j<p}x_j. Weighted score matching on the full-dimensional reduced simplex; weights min(x_j,x_p)^2 and boundary/integrability assumptions from Yu et al.2024. Derivatives are with respect to reduced coordinates. Normalizer is independent of x, though it may depend on v.')
math(s,r'x_p=1-\sum_{j<p}x_j,\qquad h_j(x)=\min\{x_j,x_p\}^2.',110,65);step(s)
math(s,r's_j(x,v;\theta)=\partial_j\log p_\theta(x\mid v)=\partial_j\log q_\theta(x,v).',205,65);step(s)
math(s,r'\widehat L_{\rm SM}(\theta)=\frac1n\sum_i\sum_{j<p}\left[\frac12h_j(x_i)s_j(x_i,v_i;\theta)^2+\partial_j(h_js_j)(x_i,v_i;\theta)\right].',305,100,18)
text(s,'Boundary conditions and integrability justify integration by parts.',25,465,16);finish(s);appendix.append(s)
s=new('cosmoDA: sparse score matching',notes='Ostner et al. Methods Eqs11–13. Gamma-delta modifies designated diagonal entries for stability. Optional l1 penalties on eta0 and eta1 are not used in the principal displayed formulation. Optimization is on the admissible identifiable parameterization.')
math(s,r'\widehat L_{\rm SM}(\theta)=\tfrac12\theta^\top\Gamma\theta-g^\top\theta+\mathrm{const}.',110,65);step(s)
math(s,r'\Gamma=\begin{bmatrix}\Gamma_{KK}&\Gamma_{K0}&\Gamma_{K1}\\\Gamma_{K0}^\top&\Gamma_{00}&\Gamma_{01}\\\Gamma_{K1}^\top&\Gamma_{01}^\top&\Gamma_{11}\end{bmatrix},\qquad g=\begin{bmatrix}g_K\\g_0\\g_1\end{bmatrix}.',205,115,20);step(s)
math(s,r'\widehat\theta\in\arg\min_\theta\left\{\tfrac12\theta^\top\Gamma_\delta\theta-g^\top\theta+\lambda\|\operatorname{vec}(K_{\rm off})\|_1\right\}.',365,85,20);finish(s);appendix.append(s)
s=new('cosmoDA: differential-abundance testing',notes='Ostner et al. Methods Sec2.3. SE is the standard error of eta1,j from the implemented studentized procedure; this notation deliberately avoids conflating a variance with its square root. Source uses approximate t_(n-3) calibration and BH adjustment. Inference depends on its assumptions; generic high-dimensional post-selection validity is not asserted.')
math(s,r'H_{0j}:\eta_{1j}=0,\qquad H_{1j}:\eta_{1j}\ne0.',115,65);step(s)
math(s,r'T_j=\frac{\widehat\eta_{1j}}{\widehat{\mathrm{SE}}(\widehat\eta_{1j})},\qquad p_j=2F_{t_{n-3}}(-|T_j|).',235,85);step(s)
text(s,'Studentized tests · Benjamini–Hochberg adjustment',25,400,20,wrap=75)
text(s,'Interpretation is conditional on the fitted interaction model.',25,460,17);finish(s);appendix.append(s)
section=old_section

workflow=choose('Multi-stage prediction and inference with trac-m')
visual=next(s for s in community if s['title'].startswith('Tree-aggregated') and not any(t.get('math') for t in s['textures'].values()))
restored_intro=json.loads((P/'wuerzburg-compositional-intro.json').read_text())

# Replace the MetaIBS source panel with American Gut Figure1A, preserving
# the other original cohort panels through source-artwork clipping.
import base64
cohort=restored_intro[1]
cohort_art=cohort['textures']['original']['artwork']
b64=base64.b64encode((P/cohort_art['src']).read_bytes()).decode()
(P/'figures/cohort-overview-without-metaibs.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="720" height="540"><defs><clipPath id="keep"><rect x="0" y="0" width="720" height="55"/><rect x="0" y="55" width="440" height="485"/><rect x="440" y="320" width="280" height="220"/></clipPath></defs><image x="0" y="0" width="720" height="540" clip-path="url(#keep)" xlink:href="data:image/webp;base64,'+b64+'"/></svg>')
cohort_art['src']='figures/cohort-overview-without-metaibs.png'
for run in cohort['textures']['original']['text']:
 if run['text']=='MetaIBS':run.update(text='American Gut',x=465,y=105,width=0,size=20)
cohort['_objects']=copy.deepcopy(cohort['states'][-1]['objects'])
image(cohort,'american-gut-cohort.png',445,120,260,185)
text(cohort,'McDonald et al. (2018)',500,318,10,wrap=50,href='https://doi.org/10.1128/mSystems.00031-18')
cohort['states']=[dict(objects=copy.deepcopy(cohort['_objects']))];cohort.pop('_objects')
cohort['notes']+=' American Gut: original McDonald et al.2018 Figure1A (map and participant report), PDFp3; replaces MetaIBS only. Original Tara, KORA and MetaCardis panels preserved. Source https://vineetp13.github.io/papers/2018-mSystems-AmericanGut.pdf.'

# Focused stabilization: original Würzburg evidence, one model per canvas.
s=new('Three statistical problems',notes='Original Würzburg matrix and network artwork. Differential abundance compares compositional distributions conditional on covariates; prediction models a response; association networks summarize dependence, not causal ecological interactions.')
for title,name,x in [('Differential abundance','wuerzburg-problem-22.png',25),('Prediction','wuerzburg-problem-22.png',260),('Network estimation','wuerzburg-problem-31.png',495)]:
 text(s,title,x,126,18,wrap=24);image(s,name,x,155,200,245);step(s)
finish(s);three_problems=s
s=new('Log-ratio regression and log contrasts',notes='All-pairs coefficients a_jk are redundant. Defining beta_j=sum_{k>j}a_jk-sum_{k<j}a_kj gives sum beta=0 and exactly the same predictor. There are p(p-1)/2 pairwise features but p coefficients with one constraint. L1 penalties on pair and contrast coefficients are not equivalent. X is a positive compositional predictor matrix; the outcome law is specified separately.')
image(s,'wuerzburg-problem-22.png',65,108,280,190)
text(s,'ηᵢ: linear predictor',395,112,16,wrap=50)
text(s,'Xᵀ: taxa × samples',395,140,18,wrap=50)
math(s,r'X\in\mathbb R_{>0}^{n\times p},\quad y\in\mathbb R^n.',155,38,18)
s['_objects'][-1].update(x=395,width=300);s['textures'][s['_objects'][-1]['texture']]['width']=300
text(s,'n samples · p taxa',395,210,18,wrap=50)
text(s,'β₀: intercept',395,245,16,wrap=50)
text(s,'aⱼₖ, βⱼ: coefficients',395,273,16,wrap=50);step(s)
math(s,r'\eta_i=\beta_0+\sum_{j<k}a_{jk}\log(x_{ij}/x_{ik}).',315,60,23);step(s)
math(s,r'\eta_i=\beta_0+\sum_{j=1}^p\beta_j\log x_{ij},\qquad\mathbf1^\top\beta=0.',395,60,23)
text(s,'p coefficients, one constraint',25,478,18);finish(s);contrast_main=s
s=new('Sparse log-contrast regression',notes='Common loss formulation: ell(y,eta)=(y-eta)^2/2 for regression and ell(y,eta)=(1-y*eta)_+^2 for binary classification in the Viet manuscript with y in {-1,+1}. Lin et al.2014 supplies sparse constrained log-contrast regression; c-lasso supplies solver/software support. Intercept unpenalized. c-lasso supports multiple losses and scale formulations. Path and proximal splitting algorithms are formulation dependent, not one universal piecewise-affine path. Screenshot is the original JOSS first-page header, not reconstructed text. Path-following/splitting statements follow the computation section of the paper.')
math(s,r'\begin{aligned}\min_{\beta_0,\beta}\quad&\frac1n\sum_i\ell(y_i,\beta_0+(\log x_i)^\top\beta)+\lambda\|\beta\|_1\\\text{subject to}\quad&\mathbf1_p^\top\beta=0.\end{aligned}',100,105,22)
text(s,'ℓ: loss · λ ≥ 0: sparsity parameter · intercept unpenalized',25,215,16,wrap=85)
text(s,'Squared error: regression · squared hinge: classification',25,245,16,wrap=95);step(s)
image(s,'classo-joss-header.png',75,265,570,165);step(s)
text(s,'c-lasso: regularization paths and proximal splitting',25,454,20,wrap=70);finish(s);sparse_main=s
s=new('Tree-aggregated predictive modelling (trac)',notes='Bien et al.2021 Figure1. Exact Bien2021 Eq2 / Viet Eqs3–6 alignment. Non-root node u; leaf set L_u; A_ju=1{j in L_u}; s_u=1/|L_u| defines the geometric mean, separately omega_u=|L_u|^-a defines the penalty. G=(log X) A diag(s), beta=A diag(s) alpha, so sum beta=sum alpha. Root excluded. Default a=1; a can be any real value. Generic loss gives squared-error regression and signed-margin squared-hinge classification. alpha0 unpenalized; covariates enter separately with gamma as in the Viet block. We do not impose an additional leaf-count divisor in the penalty.')
image(s,'trac-trees.png',30,95,660,160);step(s)
math(s,r'G=(\log X)A\operatorname{diag}(s),\qquad A_{ju}=\mathbf1\{j\in\mathcal L_u\}.',270,50,21)
math(s,r's_u=|\mathcal L_u|^{-1},\qquad\omega_u=|\mathcal L_u|^{-a},\qquad a=1.',325,45,21)
text(s,'u: non-root node · ℒᵤ: descendant leaves · α: node coefficients',25,390,15,wrap=100);step(s)
math(s,r'\begin{aligned}\min_{\alpha_0,\alpha}\quad&\frac1n\sum_{i=1}^n\ell(y_i,\alpha_0+G_{i\cdot}\alpha)+\lambda\|\omega\odot\alpha\|_1\\\text{subject to}\quad&\mathbf1^\top\alpha=0.\end{aligned}',410,90,21);finish(s);trac_main=s
s=new('A fitted trac model',notes='Bien et al.2021, Figure3A, sCD14 training/test split1. Original fitted standard trac model with OTU base level and a=1. Colored branches mark five selected taxonomic aggregations; black dots denote sparse log-contrast selected taxa. Original coefficient scale and taxonomy labels retained.',citation='Bien et al. (2021).')
image(s,'trac-fitted-model.png',50,100,620,350)
text(s,'sCD14 · five selected taxonomic groups',60,478,19,wrap=90);finish(s);trac_result=s
s=new('“Ecological” association networks',notes='Original Würzburg representative microbial abundance heat map and network artwork. Edges are estimated statistical associations; a graphical-model edge represents conditional dependence under the stated latent Gaussian model, not a causal interaction.')
image(s,'wuerzburg-problem-22.png',25,105,310,320)
text(s,'n',175,109,22);text(s,'p',30,270,22);step(s)
image(s,'wuerzburg-problem-31.png',370,115,310,285)
text(s,'Microbial features × samples',25,446,18)
text(s,'Conditional associations',380,446,18);finish(s);ecology_main=s
s=new('Gaussian graphical models',notes='ALR coordinates Z_i∈R^(p-1) are Gaussian under the logistic-normal model. Omega=Sigma^-1; nonzero off-diagonal entries encode conditional dependence of these coordinates. CLR and ALR are representations of the same compositional distribution; coordinate changes do not preserve arbitrary precision sparsity. S is the centered empirical covariance in the chosen nonsingular coordinates. Appendix contains the transformation and latent abundance distinction.')
image(s,'wuerzburg-problem-31.png',450,100,220,190)
math(s,r'z_i\sim N_{p-1}(\mu,\Sigma),\qquad\Omega=\Sigma^{-1}.',115,70,22)
# Restrict first equation to the left half, retaining native TeX.
s['_objects'][-1].update(width=420);s['textures'][s['_objects'][-1]['texture']]['width']=420
text(s,'zᵢ: log-ratio coordinates',25,235,18)
text(s,'Ω: inverse covariance · Σ: covariance',25,275,18)
text(s,'μ: mean vector',25,305,16);step(s)
math(s,r'\widehat\Omega=\arg\min_{\Omega\succ0}\{-\log\det\Omega+\operatorname{tr}(S\Omega)+\lambda\|\Omega\|_{1,\mathrm{off}}\}.',325,90,22)
text(s,'S: empirical covariance · λ: sparsity parameter',25,459,18);finish(s);ggm_main=s
s=new('SPIEC-EASI and microbial network analysis',notes='Kurtz et al.2015 Figure1. SPIEC-EASI uses CLR observations and sparse inverse-covariance/neighborhood estimation to approximate a latent log-abundance association graph. CLR covariance is singular. Its relationship to latent log-abundance covariance is an approximation justified under source assumptions; it is not an ordinary inverse of the empirical CLR matrix. NetCoMi is infrastructure for construction, comparison and analysis, not a distinct Gaussian density model.')
image(s,'spiec-prior-art.png',25,100,670,265);step(s)
math(s,r'\operatorname{clr}(x)_j=\log x_j-\frac1p\sum_{k=1}^p\log x_k.',365,65,22)
text(s,'Sparse network estimation · network comparison with NetCoMi',25,470,18,wrap=78);finish(s);spiec_main=s
s=new('High-dimensional statistics with QIIME 2',notes='Screenshot of the user-developed public tutorial, captured 9 December2026. https://bio-datascience.github.io/q2-hdstats-docs/intro.html')
image(s,'q2-tutorial-screenshot.png',25,95,670,375)
text(s,'bio-datascience.github.io/q2-hdstats-docs',25,495,14,href='https://bio-datascience.github.io/q2-hdstats-docs/intro.html');finish(s);tutorial_main=s
s=new('Cell-type compositions in lupus',notes='Perez et al.2022, Science. Title/authors from author manuscript p1 and abstract from p2, downloaded from the authors university. The cohort includes162 SLE cases and99 controls; compositions refer to immune-cell type proportions, not gene proportions.')
image(s,'perez-title.png',45,105,630,145);step(s)
image(s,'perez-abstract.png',45,265,630,220);finish(s);lupus_intro=s
s=new('Beyond sparse linear log-contrast modeling',notes='Hadamard outlook. Kolb et al.2026 Figure1 illustrates smooth optimization transfer and the paper demonstrates sparse DNN training. Combining the parametrization with model constraints is an outlook here; no claim that arbitrary constrained DNNs inherit global convergence or compositional invariance. c denotes smooth model constraints; their meaning depends on the model.')
image(s,'hadamard-transfer.png',25,105,670,185);step(s)
text(s,'Hadamard parametrization · deep learning · model constraints',25,325,20,wrap=80);step(s)
math(s,r'\begin{aligned}\min_{u,v}\quad&\mathcal L(u\odot v)+\frac\lambda2(\|u\|_2^2+\|v\|_2^2)\\\text{subject to}\quad&c(u\odot v)=0.\end{aligned}',355,95,21)
text(s,'ℒ: training loss · c: model constraints · u⊙v: model parameters',25,485,14,wrap=95);finish(s);hadamard_main=s
main_community=restored_intro+[simplex,family_intro,three_problems,contrast_main,sparse_main,trac_main,trac_result,choose('ritme'),ecology_main,ggm_main,spiec_main,choose('From methods to reproducible workflows'),tutorial_main,copy.deepcopy(three_problems),recent_cosmoda,microbiome_DA,lupus_intro,lupus_DA,workflow,comparison,minimal,scaling_main,singlecell,choose('Predicting ocean depth zones'),hadamard_main]


# Static reminder of the two cosmoDA targets, retaining prediction for context.
cosmoda_overview=main_community[main_community.index(recent_cosmoda)-1]
(P/'figures/cosmoda-target-boxes.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540"><rect x="20" y="101" width="215" height="320" rx="0" fill="none" stroke="#0a5416" stroke-width="2"/><rect x="490" y="101" width="215" height="320" rx="0" fill="none" stroke="#0a5416" stroke-width="2"/></svg>')
cosmoda_overview['textures']['target-boxes']=dict(width=720,height=540,artwork=dict(src='figures/cosmoda-target-boxes.svg',x=0,y=0,width=720,height=540),text=[])
cosmoda_overview['states']=[copy.deepcopy(cosmoda_overview['states'][-1])]
cosmoda_overview['states'][0]['objects'].append(dict(texture='target-boxes',x=0,y=0,width=720,height=540,visible=True,opacity=1))


tracm_overview=copy.deepcopy(three_problems)
tracm_overview['states']=[copy.deepcopy(tracm_overview['states'][-1])]
(P/'figures/tracm-target-boxes.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540"><rect x="20" y="101" width="215" height="320" fill="none" stroke="#0a5416" stroke-width="2"/><rect x="255" y="101" width="215" height="320" fill="none" stroke="#0a5416" stroke-width="2"/></svg>')
tracm_overview['textures']['target-boxes']=dict(width=720,height=540,artwork=dict(src='figures/tracm-target-boxes.svg',x=0,y=0,width=720,height=540),text=[])
tracm_overview['states'][0]['objects'].append(dict(texture='target-boxes',x=0,y=0,width=720,height=540,visible=True,opacity=1))
tracm_overview['notes']+=' Static trac-m introduction: inference and prediction highlighted.'
main_community.insert(main_community.index(workflow),tracm_overview)

kept_ids={id(s) for s in main_community}
community_backup=[copy.deepcopy(s) for s in community if id(s) not in kept_ids and not any(s['title']==a['title'] for a in appendix)]
slides[:]=opening+main_community

section='MolE → DGrowthR → DStressR · 11 min'
native(48);native(50)
s=new('A measured reference: the Maier dataset',notes='Maier et al.2018 screening design. Dataset cartoon reproduced from Olayo-Alarcon et al.2025 MolE Figure1b, PDFpage2. Cartoon symbolizes the compound-by-strain growth-effect matrix; it is not a quantitative heat map of all measured effects.')
image(s,'maier-mole-panel-b.png',50,115,310,350)
text(s,'1,197 compounds',395,190,22,wrap=27)
text(s,'40 human gut bacterial strains',395,245,22,wrap=27);step(s)
text(s,'Observed growth effects provide training labels.',395,350,20,wrap=27);finish(s)
native(85)
s=new('MolE: learn a reusable molecular representation','Two augmented molecular graphs → shared encoder → embeddings',notes='MolE Methods Eq.5. C is batch cross-correlation of standardized projected embeddings from two augmentations. Representation r is the pooled GIN-layer representation, not the projection-head output. Downstream predictors learn from measured compound-strain activity labels. Local notation C is distinct from c-lasso constraint matrix.',citation='Olayo-Alarcon et al. (2025), Nature Communications, Methods Eq. 5.')
math(s,r'\mathcal G^{A},\mathcal G^{B}\longmapsto z^{A},z^{B},\qquad\mathcal C_{k\ell}=\operatorname{corr}_{\rm batch}(z_k^A,z_\ell^B).',125,85,19);step(s)
math(s,r'\mathcal L_{\rm BT}=\sum_k(1-\mathcal C_{kk})^2+\lambda\sum_{k\ne\ell}\mathcal C_{k\ell}^2.',250);step(s)
text(s,'Unlabeled structures teach the representation; measured inhibition teaches the prediction task.',25,385,21,wrap=63);finish(s)
native(87);native(89)
native(title='Now we have experimental growth data');native(54);growth_intro=native(57)
for key,texture in growth_intro['textures'].items():
 for run in texture['text']:
  if run['text']=='Updated manuscript April 2026':
   run.update(text='Updated manuscript available in December 2026',size=20,width=0)
   texture['width']=650
   for state in growth_intro['states']:
    for item in state['objects']:
     if item['texture']==key:item['width']=650

s=new('DGrowthR: model the growth trajectory','Replicate curves share a latent log(OD) function',notes='Published laGP model in GP replicate-model appendix: zero-mean GP with process variance sigma² and nugget g. Replicates share a group curve; no replicate-specific random trajectories. Conditional posterior mean shown.',citation='Feldl et al. (2025), DGrowthR; current GP replicate-model appendix.')
math(s,r'y_{ri}=x(t_{ri})+\varepsilon_{ri},\qquad\varepsilon_{ri}\sim N(0,\sigma^2g).',120);step(s)
math(s,r'x\sim\mathcal{GP}(0,\sigma^2k_d),\qquad k_d(t,t^\prime)=\exp[-(t-t^\prime)^2/d].',225);step(s)
math(s,r'\widehat x(t)=k_t^\top C^{-1}y,\qquad C_{ab}=k_d(t_a,t_b)+g\,\mathbf1\{a=b\}.',335);finish(s)
s=new('DGrowthR: inference on differential growth','Compare fitted likelihoods; permute whole replicate curves',notes='Current source: alternative kernel adds condition term; statistic log-likelihood difference, not Bayes factor. Whole curves are permutation units. Exchangeability required. Empirical p shown; gamma approximation available at scale.',citation='DGrowthR GP appendix, differential-growth testing section.')
math(s,r'k_1((t,z),(t^\prime,z^\prime))=\exp[-(t-t^\prime)^2/d_t-(z-z^\prime)^2/d_z].',120,90,19);step(s)
math(s,r'T_{\rm obs}=\ell_1-\ell_0,\qquad\widehat p=\frac{1+\sum_{b=1}^{B}\mathbf1\{T_b\ge T_{\rm obs}\}}{B+1}.',245);step(s)
text(s,'Preserve the measurements within each curve when permuting labels.',26,405,19);finish(s)
s=new('permApprox: approximating permutation tails',notes='Peschel et al.2026 Sec2 Eqs1–6. Prospective computational link to DGrowthR, not a claim the published DGrowthR implementation uses permApprox. Repeated GP fits dominate permutation cost. Tail approximation reduces the permutation budget needed for fine p-value resolution but does not eliminate refitting or guarantee exact finite-sample testing. t_star threshold, k exceedances, B permutations, sigma scale, xi shape. Constrain fitted support beyond observed excess; full GPD conditions in companion.')
text(s,'Repeated GP fits → expensive permutations',25,108,19,wrap=70)
image(s,'permapprox-tail-workflow.png',60,125,600,235);step(s)
math(s,r'\widehat p_{\rm tail}=\frac{k}{B}\overline F_{\rm GPD}(T_{\rm obs}-t_\star;\widehat\sigma,\widehat\xi).',375,65,22)
text(s,'B: permutations · k: exceedances · t*: threshold',25,460,17,wrap=82)
text(s,'σ, ξ: GPD scale and shape · support extends beyond Tobs',25,485,15,wrap=82);finish(s)
# Growth applications directly after DGrowthR and permApprox.
for pos,title in [(66,'Salmonella: human-targeted drugs and stress responses'),(67,'Salmonella: auranofin inhibits growth'),(68,'Campylobacter: human-targeted drugs and growth'),(69,'Campylobacter: pimavanserin increases growth')]:
 app=native(pos);old_title=app['title'];app['title']=title
 for texture in app['textures'].values():
  for run in texture['text']:
   if run['text']==old_title:run['text']=title;run['size']=24;run['width']=0
 app['notes']=app.get('notes','')+' Original Würzburg application figure, retained as the visual highlight for the corresponding bioRxiv paper. The link identifies the biological study; no additional numerical findings are inferred from the title.'


native(title='Growth is only part of the response');native(61);native(62)
s=new('DStressR: statistical workflow',notes='Current manuscript Figure2, PDFpage4. Original four panels revealed cumulatively. Response construction, effect estimation/diagnostics and moderated inference are distinct stages. Total effects default; details and definitions in appendix and talk resource.')
for j in range(4):
 image(s,'dstress-workflow-'+str(j+1)+'.png',25+173*j,130,150,280);step(s)
finish(s)
s=new('DStressR: mean response and reporter heterogeneity',notes='Current manuscript Fig4c,d, PDFpage9. x axis is rank of absolute fitted panel-mean total effect, not its numerical magnitude. y axis is variance across seven fitted reporter total effects, not residual sampling variance or mean-variance trend of count observations. Left without EVC, right with EVC.')
image(s,'dstress-mean-variance.png',25,130,670,245);step(s)
text(s,'Without EVC',90,420,19);text(s,'With EVC',440,420,19)
text(s,'Mean total response · variance across reporters',25,475,18);finish(s)
s=new('DStressR: E. coli promoter–compound effects',notes='Current manuscript Fig4a only, without EVC. Seven promoters ×94compounds. Color is fitted total effect relative to water, not a significance call. Row/column labels retained as available in source panel; shared compound-axis labels belong to original panelb and are not copied here.')
image(s,'dstress-binsfeld-panel-a.png',25,145,620,200)
image(s,'dstress-binsfeld-legend.png',655,180,40,120)
text(s,'Seven promoters × 94 compounds',25,435,20);finish(s)
s=new('DStressR: PFIbox promoter activity',notes='Current manuscript Fig6a–d, PDFpage14. Integrated promoter activity responses from French et al.2018. 1796 profiles,33 treatment levels,59301 tests,5101 BH-adjusted discoveries at.05 in current manuscript. Effects model colony position; trajectory panels show four manually selected examples, not typical effects. Black/grey untreated and orange treated. Moderated inference targets integrated activity, not timewise significance.')
image(s,'dstress-pfibox-effects.png',25,110,310,230);step(s)
image(s,'dstress-pfibox-trajectories.png',365,110,330,230);step(s)
image(s,'dstress-pfibox-inference.png',100,350,520,135);finish(s)

# Close DStressR with the two biological preprints and their response networks.
for organism,prefix,author,page,panel in [('Salmonella','salmonella','Amstalden et al.2026',46,'c'),('Campylobacter','campylobacter','Zannoni et al.2026',31,'f')]:
 s=new(organism+': human-targeted drugs and stress responses',notes=f'{author}, bioRxiv. Screenshot excerpt of the actual first page: bioRxiv banner, title and authors. Full source PDF is retained in papers/. Study design:26promoters and2415compounds, Figure1 legend.')
 image(s,prefix+'-preprint-first-page.png',25,110,670,300)
 text(s,'26 promoters × 2,415 compounds',25,470,21);finish(s)
 s=new(organism+': compound–promoter interactions',notes=f'{author}, Figure1{panel}, source PDFpage{page}. Original network and legend preserved. Promoter and compound nodes; edges are significant promoter-expression responses under compound treatment. These are perturbation-response networks, not Gaussian conditional-dependence graphs. See source legend for significance and fold-change conventions.')
 image(s,prefix+'-cpi-network.png',25,115,670,320)
 text(s,'Compound–promoter responses',25,475,20);finish(s)

section='Single cell → biofilm → spatial transcriptomics · 13 min'
native(25)

s=new('BacSC: dimensionality reduction via count splitting',notes='Poisson count-splitting illustration; marginal independence holds at fixed intensity, not conditional on the observed total. BacSC also supports NB splitting. VST uses fitted whole-data dispersion, so no independence claim after all preprocessing. Rank candidates1..20; source criterion after VST/scaling.',citation='Ostner et al. (2024), BacSC; Neufeld et al. (2024), count splitting.')
math(s,r'X^{\rm tr}_{ij}\mid X_{ij}\sim\operatorname{Bin}(X_{ij},\rho),\qquad X^{\rm te}=X-X^{\rm tr}.',105,75,21)
text(s,'ρ: splitting probability · independent splits for Poisson counts',25,205,17,wrap=85);step(s)
text(s,'Yᵗʳ, Yᵗᵉ: transformed training and test counts',25,260,17,wrap=85)
math(s,r'Y^{\rm tr}=UDV^\top,\qquad\widehat Y_r=U_{:,1:r}D_{1:r,1:r}V_{:,1:r}^\top.',275,75,19);step(s)
math(s,r'\widehat r\in\arg\min_{r\in\{1,\ldots,20\}}\|Y^{\rm te}-\widehat Y_r\|_F^2.',375,75,21)
text(s,'r: embedding dimension · fit on training counts, evaluate on test counts',25,475,16,wrap=90);finish(s)
s=new('BacSC: estimated latent dimension',notes='Original BacSC supplementary TableE2, embedded in Ostner dissertation PDFp259. Latent dimension column is revealed after the other source columns. Original scientific table labels remain in the artwork; speaker text and equations stay editable.',citation='Ostner et al. (2024), Supplementary Table E2.')
image(s,'bacsc-table-e2-left.png',20,165,334*680/525,149*680/525)
image(s,'bacsc-table-e2-right.png',20+383*680/525,165,142*680/525,149*680/525);step(s)
image(s,'bacsc-table-e2-dimension.png',20+334*680/525,165,49*680/525,149*680/525)
text(s,'Estimated latent dimension: 1–8 across these datasets',25,440,21,wrap=65);finish(s)

# Highlight the minimal-media B. subtilis dataset used on the next three slides.
(P/'figures/bacsc-bsub-row-highlight.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="720" height="540"><rect x="18" y="235.8" width="684" height="12.5" fill="none" stroke="#0a5416" stroke-width="1.5"/></svg>')
s['textures']['bsub-row-highlight']=dict(width=720,height=540,artwork=dict(src='figures/bacsc-bsub-row-highlight.svg',x=0,y=0,width=720,height=540),text=[])
s['states'][-1]['objects'].append(dict(texture='bsub-row-highlight',x=0,y=0,width=720,height=540,visible=True,opacity=1))

for number,title in [(55,'Inferred cell types in B. subtilis with min. media'),(54,'Inferred cell types in B. subtilis with min. media'),(56,'Zoom into transcriptional profile of two cell types')]:
 s=new(title,notes=f'Original DGFZ-DS-2025 slide{number}: B. subtilis minimal-media scRNA-seq results from BacSC. Original scientific panels and labels retained; editable talk title and footer. These are the scRNA-seq data used later in biscot.')
 image(s,f'dgfz-bsub-{number}.png',25,100,670,380);finish(s)

detail=native(26);slides.remove(detail);detail['section']='Appendix · bacterial single-cell';appendix.append(detail)
s=new('BacSC: inference after clustering','Count splitting and double-dipping correction are distinct steps',notes='Adapted ClusterDE in BacSC: negative control preserves fitted gene marginals/dependence without intrinsic cluster structure. Exact contrast/threshold intentionally not invented; source workflow visual immediately precedes.',citation='Ostner et al. (2024), Methods: Differential expression testing.')
math(s,r'\widehat c=\mathcal C(X)\quad\longrightarrow\quad\text{testing genes using the same }X.',125);step(s)
text(s,'A fitted cluster is not an independent experimental label.',28,265,23,wrap=59);step(s)
text(s,'Contrast observed evidence with a synthetic negative control: the adapted ClusterDE approach.',28,360,21,wrap=62);finish(s)
native(32);native(35)
s=new('biscot for integration of unpaired bacterial single-cell data',notes='Original DGFZ-DS-2025 slide59, diagram body cropped from the source PDF. Biofilm locations, microbial consortia and growing populations; unimodal flow cytometry and multimodal flow/scRNA-seq integration. Original scientific labels retained inside artwork; talk title and footer are native editable text.')
image(s,'dgfz-biscot-overview.png',10,100,700,380);finish(s)
native(43)
s=new('biscot: Gaussian mixtures represent cytograms','The cytometrician loves cells; the statistician loves Gaussians',notes='GMM is central representation. A component is a modeling unit; biological cell-state interpretation requires validation.',citation='biscot current source; DGFZ 2025 talk, GMM sequence.')
math(s,r'P=\sum_{k=1}^{K}\pi_k\mathcal N(\mu_k,\Sigma_k),\qquad\pi_k\ge0,\quad\sum_k\pi_k=1.',135);step(s)
text(s,'Mixture weights describe population abundance; means and covariances describe location and spread.',28,320,22,wrap=60);finish(s)
s=new('Optimal transport between cell-state distributions',notes='General Wasserstein-2 over all couplings of distributions with finite second moments. The GMM optimization is the component-restricted mixture transport problem, with exact Gaussian W2 ground costs. It is not generally the unrestricted W2 between mixtures. Gaussian costs are closed form; the remaining finite transport problem is solved numerically.',citation='biscot model; Gaussian Wasserstein-2 costs.')
math(s,r'W_2^2(P,Q)=\inf_{\gamma\in\Pi(P,Q)}\int\|x-y\|_2^2\,\mathrm d\gamma(x,y).',100,70,22)
text(s,'P, Q: distributions · Π(P,Q): couplings with marginals P and Q',25,185,16,wrap=90);step(s)
math(s,r'P=\sum_k\pi_kN(\mu_k,\Sigma_k),\qquad Q=\sum_\ell\omega_\ell N(\nu_\ell,\Lambda_\ell).',215,65,19)
math(s,r'\min_{\Gamma\ge0}\sum_{k,\ell}\Gamma_{k\ell}C_{k\ell},\qquad\Gamma\mathbf1=\pi,\quad\Gamma^\top\mathbf1=\omega.',290,65,20)
math(s,r'\begin{aligned}C_{k\ell}&=\|\mu_k-\nu_\ell\|_2^2\\&\quad+\operatorname{tr}[\Sigma_k+\Lambda_\ell-2(\Sigma_k^{1/2}\Lambda_\ell\Sigma_k^{1/2})^{1/2}].\end{aligned}',365,85,19)
text(s,'π, ω: mixture weights · μ, ν: means · Σ, Λ: covariances',25,475,14,wrap=95)
text(s,'Closed-form Gaussian costs; a finite, component-restricted transport problem',25,495,13,wrap=100);finish(s)
native(44)
bridge_path=P/'cosmoda-bridge.json'
if bridge_path.exists():
 for bridge_slide in json.loads(bridge_path.read_text())['slides']:
  
  if bridge_slide['title'] not in {recent_cosmoda['title'],'From compositional dependence to spatial interaction'}:slides.append(copy.deepcopy(bridge_slide))
spatial_start=len(slides)
s=new('Host–microbe spatial transcriptomics',notes='Original Ntekas et al.2026 Fig4b tissue images, adapted in the user-provided poster (CC-BY4.0). Normal/reference and tumor views preserve source labels and scale bars. These are source-data illustrations; do not identify their accessions from image alone. Host-cell types and microbial genera have different observation units.')
text(s,'Normal tissue',70,114,20);image(s,'spatial-ntekas-healthy.png',45,130,300,300);step(s)
text(s,'Tumor tissue',410,114,20);image(s,'spatial-ntekas-tumor.png',375,130,300,300)
text(s,'Host-cell centroids and microbial reads',25,470,19);finish(s)
s=new('Host–microbe organization at the tissue boundary',notes='Boundary-distance UMI-density profiles reproduced from Ntekas et al.2026 Fig4b through the poster. These are RNA/UMI signals, not bacterial cell densities. Source normal/reference and tumor profiles. Avoid conflating signed radial profile distance with pairwise interaction distance.')
image(s,'spatial-ntekas-boundary.png',45,105,390,330);step(s)
text(s,'Host and microbial UMI density',465,180,19,wrap=22)
text(s,'Distance from the tissue boundary',465,285,19,wrap=22);finish(s)
s=new('A latent spatial point-process model',notes='Schwarzmeier & Müller Fig1a/poster workflow. Define location u, mark c, observed configuration Xcal, local expression xi(u) and latent code z(u). The spatial autoencoder is inspired by SI-VAE (Sturm, Bensalem & Sbalzarini, ICLR2026): image-level representation there, spatial latent field here. Original diagram lettering retained; full native editable equations in appendix.')
image(s,'spatial-model-trend.png',25,115,460,155);step(s)
image(s,'spatial-model-pairs.png',25,285,460,130);step(s)
text(s,'Conditional intensity',505,137,16,wrap=24)
math(s,r'\lambda^*=\lambda_c\exp\{\Psi\}.',175,60,19)
s['_objects'][-1].update(x=505,width=190);s['textures'][s['_objects'][-1]['texture']]['width']=190
math(s,r'\Psi=g(S)-\kappa_{\rm hc}h_{\rm hc}.',255,60,16)
s['_objects'][-1].update(x=505,width=190);s['textures'][s['_objects'][-1]['texture']]['width']=190
text(s,'Fit by pseudolikelihood',505,360,16,wrap=24)
text(s,'Spatial autoencoder: SI-VAE',25,465,19,href='https://publications.mpi-cbg.de/itemConferencePaper.html?lid=9155');finish(s)
s=new('The latent field and spatial trends',notes='Reference section GSM8516368. Poster latent clusters and Figure7 type-specific first-order log10 intensity. z(u) inferred from type-corrected smoothed expression, no coordinates supplied to encoder. k-means clusters of UMAP are visualization only; they are not cell-type predictions. lambda_c is trend intensity, not complete Papangelou intensity.')
image(s,'spatial-latent-zones.png',45,110,220,300)
text(s,'Latent field z(u)',45,445,19);step(s)
image(s,'spatial-trend-types.png',355,110,300,300)
text(s,'Type-specific trends λ꜀(u)',355,445,19);finish(s)
s=new('Local spatial interactions',notes='Reference section GSM8516368. Original Figure2a representative host-host, host-microbe and microbe-microbe pair potentials. Horizontal axis is distance divided by contact diameter. Bands are SD across five initializations. Positive phi contributes attraction in this sign convention; these are fitted spatial associations. u proposed location, v observed neighbor; c,m marks; Xcal observed point configuration.')
image(s,'spatial-reference-curves.png',25,110,670,225);step(s)
math(s,r'S(u,c\mid\mathcal X)=\sum_{(v,m)\in\mathcal X}\varphi(\|u-v\|,c,m).',355,75,23)
text(s,'u, v: locations · c, m: cell types or microbial genera',25,465,18,wrap=76);finish(s)
s=new('Interaction differences: healthy and tumor tissue',notes='Figure2b,d of named-author paper. G511 healthy and E514 tumor-bearing ileum; one section each, five initialization refits each. delta I_rel=E514-G511, I_rel integral over1–2 contact diameters. Stars assess between-refit reproducibility, not biological replication. Genus-dependent read thinning, composition, density and batches differ. No causal tumor effect or population condition inference.')
image(s,'spatial-difference-strength.png',25,110,365,330);step(s)
image(s,'spatial-lactobacillus-curves.png',410,155,285,180)
text(s,'ΔI = I(tumor) − I(healthy)',405,365,17,wrap=30)
text(s,'G511 / E514 · one section per condition · five refits',25,480,16,wrap=85);finish(s)
# Detailed spatial math is retained after the main talk.
spatial_main=slides[spatial_start:]
spatial_equations=[
 ('Spatial model: variables and conditional intensity',[
 r'\mathcal X=\{(u_i,c_i)\}_{i=1}^{N},\quad u_i\in W\subset\mathbb R^2,\quad c_i\in\mathcal C.',
 r'\lambda_c(u)=\Lambda(z(u))p_c(z(u)),\qquad S(u,c\mid\mathcal X)=\sum_{(v,m)\in\mathcal X}\varphi(\|u-v\|,c,m).',
 r'\lambda^*(u,c\mid\mathcal X)=\mathbf1\{u\in S_c\}\lambda_c(u)\exp\{g(S)-\kappa_{\rm hc}h_{\rm hc}\}.']),
 ('Spatial model: pseudolikelihood',[
 r'\ell_{\rm PL}=\sum_i\log\lambda^*(u_i,c_i\mid\mathcal X\setminus\{(u_i,c_i)\})-\sum_c\int_{S_c}\lambda^*(u,c\mid\mathcal X)\,du.',
 r'I_{\rm rel}(c,m)=\int_1^2\varphi(x(\rho_c+\rho_m),c,m)\,dx,\qquad\Delta I_{\rm rel}=I_{\rm rel}^{E514}-I_{\rm rel}^{G511}.'])]
for title,eqs in spatial_equations:
 detail=new(title,notes='Named-author paper AppendixB,C,F. S_c mark support; z field; lambda trend; g saturation; kappa_hc finite host-only penalty; h_hc neighbor count. rho_c contact scale, x dimensionless distance. Case-study refits are optimization replicates, not biological replicates.')
 detail['section']='Appendix · spatial modeling'
 for j,eq in enumerate(eqs):math(detail,eq,115+j*120,95,20);step(detail)
 text(detail,'Full definitions and source crosswalk: talk-resource.tex',25,480,13);finish(detail);appendix.append(detail);slides.remove(detail)

section='Synthesis · 3 min'
s=new('Colleagues and collaborators',notes='Additional portraits from the official BioDS homepage, checked10December2026: Viet Tran, Anja Adamov, Leander Schwarzmeier, Oleg Vlasovets and Fabian Schaipp. Original Würzburg collaborator-photo slides follow intact.')
for name,file,x,y in [('Viet Tran','viet-portrait.png',35,120),('Anja Adamov','anja-portrait.png',280,120),('Leander Schwarzmeier','leander-portrait-online.png',525,120),('Oleg Vlasovets','oleg-portrait-online.png',155,320),('Fabian Schaipp','fabian-portrait-online.png',400,320)]:
 image(s,file,x,y,145,140);text(s,name,x-8,y+163,16,wrap=24)
finish(s)
native(79);native(80)

# Keep the spoken transitions, but avoid spending main-deck time on duplicate
# title-only pages or a second copy of the same tissue figure.
deferred_titles={
 'Now we have experimental growth data',
 'Growth is only part of the response',
 'Bacterial scRNA-seq characteristics',
 'BacSC: inference after clustering',
 'From biofilm heterogeneity to spatial context',
 'A marked point process for host–microbe organization',
}
deferred=[s for s in slides if s['title'] in deferred_titles]
slides[:]=[s for s in slides if s['title'] not in deferred_titles]
for s in deferred:
 s['review'].update(status='backup',reason='Optional detail or spoken transition; retained in backup to keep the main narrative within 45 minutes.')
for s in slides:
 # Keep personal attribution on the opening portrait, with provenance in notes.
 if s['title'].startswith('trac-m:') or s['title']=='Predicting ocean depth zones':
  for texture in s['textures'].values():
   texture['text']=[r for r in texture['text'] if not r['text'].startswith('Tran & Müller')]
 if s['title'].startswith('trac-m: screening'):
  for texture in s['textures'].values():
   texture['text']=[r for r in texture['text'] if not r['text'].startswith('Lock the selected log-ratios')]
 if s['title'].startswith('Microbial data inspire'):
  for r in s['textures']['title']['text']:r['size']=22
  for r in s['textures'].get('subtitle',{}).get('text',[]):r['y']=110
 if s['title'].startswith('Challenges for the statistical analysis'):
  s['notes']=s.get('notes','')+' Transition: now we have measured growth; how can we model non-canonical trajectories and test differential growth?'
 if s['title'].startswith('DStressR: construct'):
  s['notes']=s.get('notes','')+' Transition: growth is only part of the response; transcriptional reporters reveal additional perturbation responses.'
 if s['title'].startswith('Statistically valid inference'):
  s['notes']=s.get('notes','')+' Clustering and testing on the same counts creates double dipping. BacSC uses adapted ClusterDE with fitted synthetic negative controls; count splitting for rank selection is a distinct step.'

# Agreed main order: community → single cells/biofilm/spatial → robotics.
robotics=[s for s in slides if s['section'].startswith('MolE')]
slides[:]=[s for s in slides if not s['section'].startswith('MolE')]
closing_at=next(i for i,s in enumerate(slides) if s['section'].startswith('Synthesis'))
slides[closing_at:closing_at]=robotics

# DStressR workflow leads the block; complete equations remain in backup.
stress_details=[x for x in slides if x['title'].startswith(('DStressR: construct','DStressR: distinguish'))]
slides[:]=[x for x in slides if x not in stress_details]
for x in stress_details:x['section']='Appendix · reporter modeling';appendix.append(x)

# Detailed formulations follow the main talk, before the final bibliography.
detail=copy.deepcopy(choose('Predicting an outcome from compositional data'));detail['section']='Appendix · compositional modeling';appendix.append(detail)
slides.extend(appendix)

# Full references in editable prose; current manuscript/publication status explicit.
refs=json.loads((P/'references.json').read_text())
refs += [dict(authors='Tran, M. V. & Müller, C. L. (2026).',title='Multi-stage classification and inference for compositional sequencing data.',venue='Manuscript in preparation; user-supplied PDF.',url=''),dict(authors='Schwarzmeier, L. & Müller, C. L. (2026).',title='A Generative Latent Neural Spatial Point Process Model for Host–Microbe Spatial Transcriptomics Data.',venue='NeurIPS 2026 Workshop on Machine Learning for Spatially Resolved High-dimensional Biology.',url='../../papers/A Generative Latent Neural Spatial Point Process Model for Host–Microbe Spatial Transcriptomics Data_ml4spatialbio2026.pdf'),dict(authors='Müller, C. L., Alarcon, R. O., Amstalden, M. K., Zannoni, A., Sharma, C. M. & Brochado, A. R.',title='DStressR enables statistical analysis and inference of large-scale arrayed chemical genomics screens.',venue='Current manuscript.',url=''),dict(authors='Maier, L. et al. (2018).',title='Extensive impact of non-antibiotic drugs on human gut bacteria.',venue='Nature 555, 623–628.',url='https://doi.org/10.1038/nature25979'),dict(authors='Olayo-Alarcon, R. et al. (2025).',title='Pre-trained molecular representations enable antimicrobial discovery.',venue='Nature Communications.',url='https://doi.org/10.1038/s41467-025-58804-4'),dict(authors='Feldl, M., Abbaszade, G., Schattenberg, F., Stückrath, K., Müller, S. & Müller, C. L. (2025).',title='biscot: an Optimal Transport framework for multimodal bacterial single-cell data analysis.',venue='bioRxiv preprint.',url='https://doi.org/10.1101/2025.03.28.645895')]
refs=list({r['title']:r for r in refs}.values())
reference_registry=copy.deepcopy(refs)
refs=[r for r in refs if not r['authors'].startswith(('Adamov,','Tran,'))]
section='References · after the 45-minute talk'
# Keep unresolved editorial checks in source metadata, not on the slide.
for r in refs:
 if r['venue']=='Current manuscript; publication status and identifier to verify.':r['venue']='Current manuscript.'
 if r['authors']=='biscot contributors.':r['venue']='Software repository.'
refs.sort(key=lambda r:r['authors'].casefold())
metrics=json.loads((P/'reference-font-metrics.json').read_text())
def reference_lines(r,size):
 lines=[[]];width=0
 for field,italic in [('authors',False),('title',False),('venue',True)]:
  for word in r[field].split():
   token=word+' ';w=sum(metrics.get(c,.5) for c in token)*size
   if width+w>193 and lines[-1]:lines.append([]);width=0
   lines[-1].append((token,width,italic,r.get('url') if field=='title' else None,field));width+=w
 return lines
page_count=(len(refs)+15)//16
per_page=(len(refs)+page_count-1)//page_count
reference_pages=[refs[j:j+per_page] for j in range(0,len(refs),per_page)]
for page_number,page_refs in enumerate(reference_pages):
 size=11
 while True:
  layouts=[reference_lines(r,size) for r in page_refs]
  heights=[len(lines)*size*1.25+11 for lines in layouts]
  partitions=[(max(sum(heights[:a]),sum(heights[a:b]),sum(heights[b:])),a,b) for a in range(1,len(page_refs)-1) for b in range(a+1,len(page_refs))]
  height,a,b=min(partitions)
  if height<=390 or size<=9:break
  size-=.5
 s=new('References'+(f' ({page_number+1}/{len(reference_pages)})' if len(reference_pages)>1 else ''),notes='MUDS bibliography convention: alphabetic, numbered, three columns; paper titles linked; publication venue italic. Helvetica Light retained for Zurich.')
 runs=[]
 for col,(start,end) in enumerate([(0,a),(a,b),(b,len(page_refs))]):
  x=24+col*228;y=110
  for j in range(start,end):
   runs.append(dict(text=str(page_number*per_page+j+1)+'.',x=x,y=y,width=0,size=size,family='Helvetica',weight='300',style='normal',fill='#333333',angle=0))
   for line in layouts[j]:
    for token,dx,italic,href,field in line:
     run=dict(text=token,x=x+19+dx,y=y,width=0,size=size,family='Helvetica',weight='300',style='italic' if italic else 'normal',fill='#32636b' if href else '#333333',angle=0)
     if href:run['href']=href
     runs.append(run)
    y+=size*1.25
   y+=11
 obj(s,'bibliography',dict(width=720,height=540,artwork=None,text=runs),0,0,720,540)
 finish(s)
(P/'references.json').write_text(json.dumps(reference_registry,ensure_ascii=False,indent=2))

# Authored reveals begin with the first substantive visual/model, not a title-only click.
for slide in slides:
 if slide['sourceId'].startswith('zurich-authored') and len(slide['states'])>1:
  first=slide['states'][0]['objects']
  if all(o['texture'] in {'title','subtitle'} for o in first):slide['states'].pop(0)

# Reuse the technology map at block boundaries and as the closing scientific slide.
# Opening retains its Tukey reveal; transition copies show all five technologies.
def focused_overview(target):
 overview=copy.deepcopy(technology_overview)
 overview['states']=[copy.deepcopy(overview['states'][-1])]
 overview['section']=target
 overview['sourceId']+='-focus-'+target.split(' · ')[0]
 groups={
  'community':{'9E8BE371066741743F128854B23EC12C'},
  'single':{'667F5740141EC6A7E25ECAE9C61D1C9F','4AD562AF157B7FE8B45314C3B1576867','04C839F43FDC514DD4A073AEFDC64D38','B688D963FFCD26F44875CB80A3D314FA','27211C2ED04CA6708F5F19E1769DBE0A','spatial-label','spatial-credit'},
  'robotics':{'21EEEB694A00F17166241849B4ACF4EB','598CAED521FFBA4221AB359B1958B52F'},
 }
 group='community' if target.startswith('Community') else 'single' if target.startswith('Single') else 'robotics'
 all_ids=set().union(*groups.values())
 for o in overview['states'][0]['objects']:
  t=overview['textures'][o['texture']]
  art=t.get('artwork') or {}
  is_spatial='spatial-tissue' in art.get('src','')
  if o['texture'] in all_ids or is_spatial:
   active=o['texture'] in groups[group] or (is_spatial and group=='single')
   o['opacity']=1 if active else .18
 overview['notes']=overview.get('notes','')+' Repeated technology overview; active technologies emphasized for the following block.'
 return overview
with_maps=[]
for slide in slides:
 if slide['title']=='Host–microbe spatial transcriptomics':
  overview=copy.deepcopy(technology_overview);overview['states']=[copy.deepcopy(overview['states'][-1])];overview['section']=slide['section'];with_maps.append(overview)
 changed=with_maps and slide['section'].split(' · ')[0]!=with_maps[-1]['section'].split(' · ')[0]
 if changed and slide['section'].startswith(('Community','Single','MolE')):
  with_maps.append(focused_overview(slide['section']))
 with_maps.append(slide)
# Finish the main talk with the same technology map, before technical backup.
first_detail=next(i for i,s in enumerate(with_maps) if s['section'].startswith(('Appendix','References')))
overview=copy.deepcopy(technology_overview);overview['states']=[copy.deepcopy(overview['states'][-1])]
overview['section']='Synthesis · 3 min';overview['sourceId']+='-closing'
with_maps.insert(first_detail,overview)
thanks=new('Thank you for your time!',notes='Eisstockschießen group photograph from the official BioDS homepage. Homepage link is native editable text and clickable in the web deck and PowerPoint.')
thanks['section']='Synthesis · 3 min'
image(thanks,'group-eisstockschiessen.png',25,95,670,360)
text(thanks,'bio-datascience.github.io',180,490,23,href='https://bio-datascience.github.io/')
finish(thanks);slides.remove(thanks)
with_maps.insert(first_detail+1,thanks)
funding=native(81);slides.remove(funding);funding['section']='Synthesis · 3 min'
with_maps.insert(first_detail+2,funding)
ai_path=P/'ai-comment.json'
if ai_path.exists():
 content=json.loads(ai_path.read_text())
 ai=new(content.get('title','AI'),notes='Closing comment, wording supplied by the speaker.')
 ai['section']='Synthesis · 3 min'
 for j,line in enumerate(content.get('lines',[])):
  text(ai,line,40,155+j*95,24,wrap=48);step(ai)
 finish(ai);ai['states']=ai['states'][1:-1];slides.remove(ai)
 with_maps.insert(first_detail+3,ai)
slides[:]=with_maps

# Keep every unselected original slide in a separate native backup deck.
backup=copy.deepcopy(source);backup['slides']=[copy.deepcopy(s) for i,s in enumerate(original) if i not in used]
backup['slides']+=deferred+community_backup
for s in slides:
 s.pop('_objects',None)

def footers(deck):
 for i,s in enumerate(deck['slides']):
  s['id']=f'slide-{i+1:03}'
  # All native footer edits use slide coordinates; no tiny-resource clipping.
  for key,t in s['textures'].items():
   t['text']=[r for r in t['text'] if not any(w in r['text'] for w in ['DML3 seminar · Zurich','University of Zurich','December 10, 2026'])]
  tx=dict(width=720,height=540,artwork=None,text=[dict(text=v,x=x,y=535,width=0,size=11,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0) for v,x in [('DML3 seminar · University of Zurich',4),(str(i+1),359),('December 10, 2026',610)]])
  s['textures']['zurich-footer']=tx
  for st in s['states']:
   st['objects']=[o for o in st['objects'] if o['texture']!='zurich-footer'];st['objects'].append(dict(texture='zurich-footer',x=0,y=0,width=720,height=540,visible=True,opacity=1))
main=copy.deepcopy(source);main['slides']=slides;main['completionNotes']=['Original scientific plots retain their internal lettering; authored text and all new displayed equations are editable.','Interaction-paper citation and biscot manuscript citation still pending.','Acknowledgements are selected contributors, not a complete author list.','Timing plan is a target, not a rehearsed duration.']
# Reuse Würzburg header artwork on authored pages that lack native artwork headers.
header_source=next(s for s in original if s['review'].get('previousPosition')==5)
header_keys=[]
for key,t in header_source['textures'].items():
 if t.get('artwork') and not t.get('text'):
  for o in header_source['states'][-1]['objects']:
   if o['texture']==key and o['y']<30 and o['height']<40:header_keys.append((key,t,o))
for slide in main['slides']:
 if slide['sourceId'].startswith('zurich-authored'):
  for key,t,o in header_keys:
   k='native-header-'+key;slide['textures'][k]=copy.deepcopy(t)
   for st in slide['states']:
    ob=copy.deepcopy(o);ob['texture']=k;st['objects'].insert(0,ob)
footers(main);footers(backup)
# Small navigation links connect the main model to its complete formulation.
for main_slide,detail in [(family_intro,family_details),(choose('Predicting an outcome from compositional data'),appendix[0]),(prior_art,appendix[0]),(workflow,appendix[2]),(minimal,appendix[3]),(recent_cosmoda,next(a for a in appendix if a['title']=='cosmoDA: density and covariate effects'))]:
 for slide,label,destination in [(main_slide,'Appendix',detail),(detail,'Back',main_slide)]:
  key='appendix-link';slide['textures'][key]=dict(width=720,height=540,artwork=None,text=[dict(text=label,x=24,y=510,width=0,size=10.5,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0,href='#/'+destination['id']+'/0')])
  for state in slide['states']:state['objects'].append(dict(texture=key,x=0,y=0,width=720,height=540,visible=True,opacity=1))
# Higher-resolution source artwork uses identical native geometry and text.
highres_path=P/'highres-artwork.json'
highres=json.loads(highres_path.read_text()) if highres_path.exists() else {}
for name,deck in [('deck',main),('backup-deck',backup)]:
 for slide in deck['slides']:
  for texture in slide['textures'].values():
   art=texture.get('artwork')
   if art and Path(art['src']).name in highres:
    art['src']=highres[Path(art['src']).name]['src']
 (P/(name+'.json')).write_text(json.dumps(deck,ensure_ascii=False,indent=2));(P/(name+'-data.js')).write_text('window.ZURICH_DECK='+json.dumps(deck,ensure_ascii=False)+';\n')
h=(P/'index.html').read_text();h=h.replace('<script src="deck-data.js">','<script src="backup-deck-data.js">');(P/'backup.html').write_text(h)
# No deleting original slides. Main deck links to backups and native source.
h=(P/'index.html').read_text().replace('<a href="equation-sketch/index.html">Earlier equation sketch</a>','<a href="backup.html">Backup/source slides</a><a href="deck.json">Editable source</a>');(P/'index.html').write_text(h)
plan=['# Zurich — overview-style story pass','','Opening 4 min; community 14 min; MolE/growth/stress 11 min; single-cell/spatial 13 min; synthesis 3 min. References outside 45 min. Timing remains to be rehearsed.','','Main deck contains selected source visuals, editable prose and source-grounded math. Optional transitions and details are preserved in backup.html; the complete pre-pass deck is preserved in work/zurich/source-before-story-pass.json.','','|Slide|Block|Title|','|---|---|---|']
for i,s in enumerate(slides):plan.append(f'|{i+1}|{s["section"]}|{s["title"]}|')
plan+=['','## Remaining review items']+['- '+v for v in main['completionNotes']]
(P/'slide-review.md').write_text('\n'.join(plan)+'\n')
(P/'story-pass.json').write_text(json.dumps(dict(mainSlides=len(slides),referenceSlides=sum(s['section'].startswith('References') for s in slides),backupSlides=len(backup['slides']),mainMath=sum(bool(t.get('math')) for s in slides for t in s['textures'].values())),indent=2))
print((P/'story-pass.json').read_text())

# Keep the shared mathematical notation consistent after rebuilding.
import runpy
runpy.run_path(str(ROOT/"scripts/unify_zurich_notation.py"),run_name="__main__")
runpy.run_path(str(ROOT/"scripts/format_zurich_citations.py"),run_name="__main__")

# Offline-editable delivery accompanies every completed HTML deck rebuild.
import os,subprocess,sys
if os.environ.get("ZURICH_SKIP_PPTX")!="1":
 subprocess.run([sys.executable,str(ROOT/"scripts/export_zurich_pptx.py")],cwd=ROOT,check=True)
