# Sources and model crosswalk

Verified against the named-author 45-page PDF, SHA256 dd67beafaa2a105982a68fee0672520080eefde1cae6778d550c2ab592f0d17d (9 December 2026). Page numbers below are PDF pages.

## Source map

- pp2–4: model summary, Figure1 workflow/latent zones, Figure2 interactions and section comparison.
- pp8–9: cohort and observed point units, Figure3 all ten sections.
- pp10–13: domain/supports, conditional intensity, encoder, shared/private latent code.
- pp14–15: first-order trends and latent visualization; Figures7–9.
- pp16–19: interaction basis, pseudolikelihood and training objective.
- pp22–23: refit tests and their limits.
- pp37–42: case-study preprocessing, composition, full curves and heatmaps.
- SI-VAE: Sturm, Bensalem & Sbalzarini, *Spatially Informed Autoencoders for Interpretable Visual Representation Learning*, ICLR2026. https://publications.mpi-cbg.de/itemConferencePaper.html?lid=9155 ; https://openreview.net/forum?id=09YSBymX6O . Read original when discussing its mathematics rather than relying solely on smalti's attribution.
- Data: Ntekas et al., Nature Microbiology11,1193–1204 (2026), DOI10.1038/s41564-026-02286-7. Poster reproduces/adapts Fig4b under CC-BY4.0.

## Notation and equations

Use u∈W⊂R² for a proposed location, v for a neighboring location, c,m∈C for marks, and 𝓧={(u_i,c_i)} for the configuration. Tissue T, lumen L, body B=T∪L. S_c=T for host marks and B for microbial marks. Support restricts placement, not cross-boundary interaction.

ξ(u)∈R^G is type-corrected host log-expression smoothed using fit cells only. Reference G=114, kernels150μm tissue/800μm lumen, interaction range90μm. The fitted encoder's posterior mean supplies z(u)∈R^d at prediction. Default d=32: shared16, private16; the microbial mark head reads both, other heads shared part. Case-study input gene sets differ (64 vs115).

λ_c(u)=Λ(z_sh(u)) p_c(z(u)): first-order marked intensity. Λ includes compartment baseline; p is softmax restricted to allowed marks, including empirical mark-frequency offset. Spatial trends are not the full conditional prediction.

φ(r,c,m)=Σ_{k=1}^8 B_k(r)M_k[c,m], symmetric learned type-pair coefficients from embeddings, Gaussian distance basis up to90μm. Coincident binned microbial pairs excluded. S(u,c|𝓧)=Σ_(v,m)∈𝓧 φ(||u−v||,c,m), excluding self at observed points.

λ*(u,c|𝓧)=1{u∈S_c} λ_c(u) exp{g(S(u,c|𝓧))−κ_hc h_hc(u,c|𝓧)}.
g(S)=S for S≤0, sat*S/(sat+S) for S>0, sat=3. κ_hc=30, h_hc counts close same-block host neighbors. This is a finite penalty, not exact zero exclusion. Reference r0=8.4μm; shared case-study r0=7.6μm.

log PL=Σ_i log λ*(u_i,c_i|𝓧\{(u_i,c_i)})−Σ_c ∫_(S_c) λ*(u,c|𝓧)du. The point-process training term is combined with reconstruction, KL, mark CE and spatial regularizers; use exact weights from the current manuscript/code if needed. No invented ELBO, likelihood normalization or uncertainty guarantee. Independent point thinning .5/.2/.3 is within-section evaluation, not independent animals.

## Results and limitations

Reference GSM8516368: 8 latent visualization clusters on UMAP of z, not model components; four lumen/four tissue. Host–host potential peak21.7±.3μm across 190 fitted pairs. Microbial placement informative; genus labels not predicted beyond marginal frequency. Numerical fits and simulations, not proved biological laws.

I_rel(c,m)=∫_1^2 φ(x(ρ_c+ρ_m),c,m)dx; x dimensionless contact-scaled distance. Hostρ is median radius of gyration; microbialρ uses bin resolution. This is a normalized-distance integral, not ∫φ(r)dr in physical units.

Case study: G511=GSM9247063_G511, tumor-free ileum; E514=GSM9456848_E514, tumor-bearing ileum. Same tissue/strain, different animals/batches. ΔI_rel=I_rel^E514−I_rel^G511. One section each, five seeds each. Welch tests compare refit variability; within-section one-sample tests assess reproducibility around zero; both BH adjusted. Neither estimates biological condition variation.

96/105 microbial pairs increase fitted short-range attraction;49 pass the refit-based adjusted threshold. This may partly reflect genus-dependent thinning, composition and density. G511 support filter removes4913/10385 cells. Do not frame the case study as a controlled tumor effect. Figure2b curves concern Lactobacillus with itself, Clostridium and Faecalibaculum; figures from reference GSM8516368 and these case-study sections must be labeled separately.
