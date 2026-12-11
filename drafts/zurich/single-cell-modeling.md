# Single cell → biofilm → spatial transcriptomics: mathematical storyboard

Focused review increment. Reuse DGFZ scientific figures and original reveals when reconstructing these slides. Equations below are editable source. Do not equate GMM components automatically with biological cell types; do not identify GMM-OT with unrestricted Wasserstein distance between mixtures.

## Shared conventions

n observations/cells, p measured features; observation i, feature j. X counts, Y transformed expression. Mixture component k, mixture weights pi_k, means mu_k, covariances Sigma_k. Transport coupling Gamma, cost C. Use distinct labels for experimental perturbations in the growth/stress block. Define each matrix's dimensions when introduced.

## 1. BacSC: create a model-selection split

For the Poisson illustration only:

\[X_{ij}\sim\operatorname{Poi}(\lambda_{ij}),\quad X^{\rm tr}_{ij}\mid X_{ij}\sim\operatorname{Bin}(X_{ij},\rho),\quad X^{\rm te}_{ij}=X_{ij}-X^{\rm tr}_{ij}.\]
\[X^{\rm tr}_{ij}\sim\operatorname{Poi}(\rho\lambda_{ij}),\quad X^{\rm te}_{ij}\sim\operatorname{Poi}((1-\rho)\lambda_{ij}),\quad X^{\rm tr}_{ij}\perp X^{\rm te}_{ij}.\]

Independence is marginal under the stated Poisson model, not conditional on the observed total; it does not follow for arbitrary overdispersed counts. BacSC also uses NB count splitting. Source sets rho=1/2. Placeholder: source thinning illustration. Avoid blanket independence claims after preprocessing: BacSC reuses whole-data dispersion estimates in its VST for computational speed.

## 2. BacSC: select SVD dimension using held-out reconstruction

After the stated variance stabilization/scaling:

\[Y^{\rm tr}=UDV^\top,\quad \widehat Y^{\rm tr}_r=U_{:,1:r}D_{1:r,1:r}V_{:,1:r}^\top.\]
\[L(r)=\|Y^{\rm te}-\widehat Y^{\rm tr}_r\|_F^2,\qquad \widehat r\in\arg\min_{r\in\{1,\ldots,20\}}L(r).\]

Use rank r here to avoid mixing rank with mixture component k. Preserve source train/test reconstruction comparison. Placeholder: actual held-out loss curve and selected rank from BacSC source figure; no invented curve.

## 3. BacSC: inference after clustering is a separate issue

Problem: \(\widehat c=\mathcal C(X)\), followed by testing gene expression differences using the same X. Reusing the data makes naive cluster-wise p-values problematic.

BacSC uses adapted ClusterDE: synthetic negative controls preserve fitted gene marginals and gene-gene dependence while removing intrinsic cluster structure, then contrast observed and negative-control evidence. This is separate from the SVD splitting step. Do not claim that count splitting alone implements BacSC's DE correction or that arbitrary data satisfy FDR guarantees. Placeholder: actual original/null comparison and the source contrast/threshold formula, to be checked before typesetting.

## 4. biscot: the Gaussian mixture is the central model

\[P=\sum_{k=1}^K\pi_k\,\mathcal N(\mu_k,\Sigma_k),\qquad \pi_k\ge0,\quad\sum_k\pi_k=1.\]

Show a cytogram, then Gaussian components, then the mixture. DGFZ wording: “The cytometrician loves cells. The statistician loves Gaussian distributions.” A component is a modeling unit; biological interpretation requires validation.

## 5. biscot: transport between Gaussian components

For aligned equal-dimensional Gaussian components:

\[C_{k\ell}=\|\mu_k-\nu_\ell\|_2^2+\operatorname{tr}\!\left(\Sigma_k+\Lambda_\ell-2(\Sigma_k^{1/2}\Lambda_\ell\Sigma_k^{1/2})^{1/2}\right).\]
\[\min_{\Gamma\ge0}\langle C,\Gamma\rangle,\qquad \Gamma\mathbf1=\pi,\quad\Gamma^\top\mathbf1=\omega.\]

This component-restricted Gaussian-mixture transport objective is not in general the exact unrestricted W2 distance of the two mixture distributions. Distinguish the unregularized formulation from entropic variants. Introduce alignment before comparing modalities with different original feature dimensions.

## 6. Overlay transcription onto flow-cytometric phenotypes

DGFZ source sequence: source B. subtilis FCM → target B. subtilis scRNA-seq → GMM-OT alignment → joint aligned space → gene-expression overlay, including spoVID. Preserve these source panels/reveals.

The local biscot implementation transfers gene features using nearest neighbors after coordinate transformation. An explanatory expression for default mean-based transfer is

\[\widehat g_j(x_i^{\rm FCM})=\frac1{|N_i|}\sum_{h\in N_i}g_j(x_h^{\rm RNA}).\]

Check the selected analysis's exact transfer options before attaching this formula to a result figure. The overlay is inferred expression from unpaired modalities, not a simultaneous expression measurement in each flow cell. Placeholder: original DGFZ overlay figure, not a synthetic substitute.

## Sources read

- Ostner dissertation, BacSC manuscript Methods: Dimension reduction and Differential expression testing, local extracted source in Documents/Codex/2026-05-16/check-out-the-bacsc-tutorial-https/Ostner_dissertation.txt, approximately lines8890–8955 and9008 onward.
- BacSC preprint: https://doi.org/10.1101/2024.06.22.600071
- assets/DGFZ-DS-2025.key, embedded text inventory; exact slide render/build review remains necessary before reproduction.
- Documents/GitHub/biscot/README.md and src/biscot/imputation.py. Model/OT manuscript citation still to identify.
