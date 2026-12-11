---
name: leander-spatial-point-process
description: Explain, review, or present Schwarzmeier and Müller's smalti host–microbe spatial point-process paper, its latent field, interaction functions, fitting, and healthy–tumor case study. Use the named-author workshop manuscript and poster as primary sources.
---

# Leander's spatial point-process paper

Read [source and modeling notes](references/model.md) before substantive mathematical or biological claims. Prefer the 45-page named-author manuscript to the older anonymous `15.pdf`. The poster is a presentation source; check equations and qualifications against the manuscript.

Source folder: `/Users/cmueller/Documents/ChatGPT/Scientific talks/papers/`.
Main paper: `A Generative Latent Neural Spatial Point Process Model for Host–Microbe Spatial Transcriptomics Data_ml4spatialbio2026.pdf`.
Poster: `NeuRIPS26_Poster.pdf`.
SI-VAE inspiration: `Sturm-Bensalem-Sbalzarini-2026-SI-VAE.pdf`.
Do not upload user-supplied unpublished PDFs merely because slides are being published.

## Scientific invariants

- Host observations are segmented-cell centroids; microbial observations are read/bin–genus points, not identified bacterial cells. Marks combine host-cell types and microbial genera.
- Define location, window, supports, marks, observed configuration, encoder input, latent field, first-order intensity, pairwise potential, and conditional intensity before using them. Distinguish intensity from mark probability and latent-field visual clusters from cell types.
- The encoder receives type-corrected, smoothed host expression, not coordinates or local point density. The fitted latent field is not a Cox-process random intensity conditional on the input. Preserve the paper's separation between trend and interaction scales without claiming proven identifiability.
- Credit **SI-VAE**, Sturm, Bensalem & Sbalzarini (ICLR 2026), as inspiration for point-process-informed spatial autoencoding. Their image-level code and smalti's spatially resolved field are different constructions.
- Pairwise potentials describe fitted spatial associations. Positive values are attractive contributions in the paper's sign convention; do not infer causal biological interactions.
- The healthy–tumor comparison is one section per condition. Five initialization refits measure optimization variability, not biological replication or a population-level condition effect. Subsampling, density and composition differ between sections.
- Do not silently equate the paper's displayed simplified model with the implemented saturation, support restrictions and finite host-only exclusion penalty. Claims of Gibbs compatibility or integrability require the exact result and assumptions, not an informal bound alone.

## Presentation mode

Reuse paper/poster figures and the existing Würzburg visual style. For the Zurich block, introduce healthy versus tumor observations and the boundary-distance profiles, then the model overview, latent field, interaction curves, and interaction differences. Reveal panels on the same logical slide. Keep mathematical exposition native/editable; move full fitting details to appendix and the talk resource. Retain figure legends, scale bars and source credits. Label reference-section results separately from case-study results.
