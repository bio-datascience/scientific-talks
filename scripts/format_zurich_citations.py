"""Minimal linked lower-right citations; full bibliography remains at the end."""
import json,copy
from pathlib import Path
P=Path(__file__).resolve().parents[1]/'drafts/zurich'
d=json.loads((P/'deck.json').read_text())
def ref(label,url=None):return label,url
ait=ref('Aitchison & Bacon-Shone (1984)','https://doi.org/10.1093/biomet/71.2.323')
lin=ref('Lin et al. (2014)','https://doi.org/10.1093/biomet/asu031')
cla=ref('Simpson et al. (2021)','https://doi.org/10.21105/joss.02844')
com=ref('Combettes & Müller (2020)','https://doi.org/10.1214/19-EJS1662')
trac=ref('Bien et al. (2021)','https://doi.org/10.1038/s41598-021-93645-3')
kolb=ref('Kolb et al. (2026)','https://doi.org/10.1007/s10994-026-06997-0')
mole=ref('Olayo-Alarcon et al. (2025)','https://doi.org/10.1038/s41467-025-58804-4')
growth=ref('Feldl et al. (2025)','https://doi.org/10.1101/2025.03.25.645164')
stress=ref('Müller et al. (manuscript)','../../papers/manuscript.pdf')
bac=ref('Ostner et al. (2024)','https://doi.org/10.1101/2024.06.22.600071')
bis=ref('biscot','https://github.com/bio-datascience/biscot')
cos=ref('Ostner et al. (2026)','https://doi.org/10.1002/sim.70534')
spatial=ref('Schwarzmeier & Müller (2026)','../../papers/A Generative Latent Neural Spatial Point Process Model for Host–Microbe Spatial Transcriptomics Data_ml4spatialbio2026.pdf')
for s in d['slides']:
 t=s['title'];refs=[]
 if s['section'].startswith('References'):continue
 if t=='Predicting an outcome from compositional data':refs=[ait,cla]
 elif t.startswith('c-lasso:'):refs=[lin,cla,com]
 elif t.startswith('Tree-aggregated') or t=='A fitted trac model':refs=[trac]
 elif t=='Multi-stage prediction and inference with trac-m':refs=[ref('Wasserman & Roeder (2009)','https://doi.org/10.1214/08-AOS646')]
 elif t=='Regression and microbial association networks':refs=[
  ref('Simpson et al. (2021)','https://doi.org/10.21105/joss.02844'),
  trac,
  ref('Kurtz et al. (2015)','https://doi.org/10.1371/journal.pcbi.1004226'),
  ref('Yoon et al. (2019)','https://doi.org/10.3389/fgene.2019.00516'),
  ref('Peschel et al. (2021)','https://doi.org/10.1093/bib/bbaa290')]
 elif t=='From methods to reproducible workflows':refs=[ref('Vlasovets et al. (2026)','../../papers/Vlasovets-et-al-2026-q2-classo-q2-gglasso.pdf')]
 elif t.startswith(('Hadamard','Smooth optimization')) or t=='Beyond sparse linear log-contrast modeling':refs=[kolb]
 elif t.startswith('A measured reference:'):refs=[ref('Maier et al. (2018)','https://doi.org/10.1038/nature25979'),mole]
 elif t.startswith('MolE') or t=='Experimental validation of candidate compounds':refs=[mole]
 elif t.startswith('Salmonella:'):refs=[ref('Amstalden et al. (2026)','https://doi.org/10.64898/2026.09.30.755304')]
 elif t.startswith('Campylobacter:'):refs=[ref('Zannoni et al. (2026)','https://doi.org/10.64898/2026.10.05.755907')]
 elif t.startswith('DGrowthR') or t=='Auranofin inhibits S. enterica growth':refs=[growth]
 elif t.startswith('DStressR'):refs=[stress]
 elif t=='BacSC: dimensionality reduction via count splitting':refs=[ref('Neufeld et al. (2024)','https://doi.org/10.1093/biostatistics/kxac047'),bac]
 elif t.startswith('BacSC') or t.startswith('Bacterial scRNA-seq data analysis') or t.startswith('Statistically valid inference'):refs=[bac]
 elif t.startswith('biscot') or t.startswith('GMM fitting') or t.startswith('Alignment enables'):refs=[bis]
 elif t=='cosmoDA: generalized score matching':refs=[
  ref('Yu, Drton & Shojaie (2022)','https://doi.org/10.1093/imaiai/iaaa041'),
  ref('Yu, Drton & Shojaie (2024)','https://proceedings.mlr.press/v231/yu24a.html'),cos]
 elif t=='cosmoDA: sparse score matching':refs=[
  ref('Yu, Drton & Shojaie (2024)','https://proceedings.mlr.press/v231/yu24a.html'),cos]
 elif t=='cosmoDA analysis of the infant gut microbiome':refs=[
  ref('Yatsunenko et al. (2012)','https://doi.org/10.1038/nature11053'),cos]
 elif t=='Cell-type compositions in lupus':refs=[ref('Perez et al. (2022)','https://doi.org/10.1126/science.abf1970')]
 elif t=='cosmoDA analysis of cell-type compositions in lupus':refs=[
  ref('Perez et al. (2022)','https://doi.org/10.1126/science.abf1970'),cos]
 elif t.startswith('cosmoDA'):refs=[cos]
 elif t=='Distributions on the simplex':refs=[
  ref('Ostner (2025)','https://doi.org/10.5282/edoc.35296'),
  ref('Aitchison & Shen (1980)','https://doi.org/10.1093/biomet/67.2.261'),
  ref('Aitchison (1985)','https://doi.org/10.1111/j.2517-6161.1985.tb01341.x'),
  ref('Yu, Drton & Shojaie (2024)','https://proceedings.mlr.press/v231/yu24a.html')]
 elif t=='Simplex distributions: density models':refs=[
  ref('Aitchison (1985)','https://doi.org/10.1111/j.2517-6161.1985.tb01341.x'),
  ref('Yu, Drton & Shojaie (2024)','https://proceedings.mlr.press/v231/yu24a.html')]
 elif t=='Interaction models on the simplex':refs=[
  ref('Scealy & Wood (2023)','https://doi.org/10.1080/01621459.2021.2016422'),
  ref('Yu, Drton & Shojaie (2024)','https://proceedings.mlr.press/v231/yu24a.html')]
 elif t=='From compositional dependence to spatial interaction':refs=[cos,spatial]
 elif t=='Log-ratio regression and log contrasts':refs=[ait,lin]
 elif t=='Sparse log-contrast regression':refs=[lin,cla]
 elif t in ('“Ecological” association networks','Gaussian graphical models','SPIEC-EASI and microbial network analysis'):refs=[ref('Kurtz et al. (2015)','https://doi.org/10.1371/journal.pcbi.1004226'),ref('Peschel et al. (2021)','https://doi.org/10.1093/bib/bbaa290')]
 elif t.startswith('permApprox:'):refs=[ref('Peschel et al. (2026)','https://arxiv.org/abs/2602.22975')]
 elif t.startswith(('Host–microbe spatial','Host–microbe organization')):refs=[ref('Ntekas et al. (2026)','https://doi.org/10.1038/s41564-026-02286-7')]
 elif t=='A latent spatial point-process model':refs=[ref('Sturm et al. (2026), SI-VAE','https://publications.mpi-cbg.de/itemConferencePaper.html?lid=9155'),spatial]
 elif t.startswith(('The latent field','Local spatial interactions','Interaction differences:','Spatial model:')):refs=[spatial]
 elif t.startswith(('Model: trend','Fit the conditional','Spatial interaction functions')):refs=[spatial]
 old=s.get('citation','')
 for k,texture in s['textures'].items():
  texture['text']=[r for r in texture['text'] if not (
   (old and r['size']<=12 and r['y']>=490 and k!='zurich-footer') or
   r['text'].startswith(('Bien, Yan, Simpson & Müller (2021)','Maier et al. (2018)','Ostner, Li & Müller (2026)','cosmoDA paper; Schwarzmeier')))]
 # The unknown interaction reference stays in source notes, not in audience text.
 if refs:
  runs=[]
  for i,(label,url) in enumerate(refs):
   r=dict(text=label,x=696,y=510-14*(len(refs)-1-i),width=0,size=10.5,family='Helvetica',weight='300',style='normal',fill='#0a5416',angle=0,anchor='end')
   if url:r['href']=url
   runs.append(r)
  s['textures']['minimal-citations']=dict(width=720,height=540,artwork=None,text=runs)
  for st in s['states']:
   st['objects']=[o for o in st['objects'] if o['texture']!='minimal-citations']
   st['objects'].append(dict(texture='minimal-citations',x=0,y=0,width=720,height=540,visible=True,opacity=1))
(P/'deck.json').write_text(json.dumps(d,ensure_ascii=False,indent=2))
(P/'deck-data.js').write_text('window.ZURICH_DECK='+json.dumps(d,ensure_ascii=False)+';\n')
print('Applied minimal lower-right citations; bibliography and personal-attribution exclusions preserved.')
