<div align="center">

# <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/profile-hero.svg" alt="Hey, I’m JoeCamPDB 👋" width="100%">

**Structural bioinformatics · AI for TechBio · molecular simulation**

<!-- Conformer public job desk -->
[![Conformer TechBio Job Desk. Browse industry openings in computational biophysics and drug discovery.](https://raw.githubusercontent.com/joecampdb/joecampdb/main/conformer-job-wire.svg)](https://joecampdb.github.io/conformer-job-desk/)

**[Browse all TechBio jobs ↗](https://joecampdb.github.io/conformer-job-desk/)** · [Drug design](https://joecampdb.github.io/conformer-job-desk/?track=cadd) · [AI drug discovery](https://joecampdb.github.io/conformer-job-desk/?track=ai-drug-discovery) · [Discovery informatics](https://joecampdb.github.io/conformer-job-desk/?track=discovery-informatics) · [Applications scientist](https://joecampdb.github.io/conformer-job-desk/?track=applications-science)

From the employer boards

[![Current opening at Schrödinger](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fjoecampdb.github.io%2Fconformer-job-desk%2Fdata%2Fboards.json&query=%24.schrdinger.items%5B0%5D.title&label=Schr%C3%B6dinger&color=244950&labelColor=12242e&style=flat&cacheSeconds=3600)](https://joecampdb.github.io/conformer-job-desk/) [![Current opening at Lila Sciences](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fjoecampdb.github.io%2Fconformer-job-desk%2Fdata%2Fboards.json&query=%24.lilasciences.items%5B0%5D.title&label=Lila%20Sciences&color=244950&labelColor=12242e&style=flat&cacheSeconds=3600)](https://joecampdb.github.io/conformer-job-desk/)

<!-- End Conformer public job desk -->

<br>

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/knot-study-still.webp">
  <source media="(max-width: 600px)" srcset="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/knot-study-mobile.webp">
  <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/knot-study.webp" alt="Ray-marched animation of a knotted trefoil polymer rolled out by two learned surrogates. The SSFM-style stepper holds the knot while the PaiNN-style stepper unties it, shown by the writhe traces below." width="100%">
</picture>

<sub>**A knot is a metric your structural scores can't see.** Same trefoil, two learned surrogates,
ray-marched as SDF tubes with soft self-shadows. The SSFM-style stepper (green) tracks reference writhe at |w| ≈ 3.5
for the whole rollout; the PaiNN-style stepper (red) drifts toward 0 — the ring has passed
through itself and the trefoil is gone.</sub>

</div>

I'm a bioinformatics researcher specializing in structural biology, with a focus on developing
robust, reusable tooling and scaffolding for protein structure prediction, design, and analysis
using modern AI techniques (e.g. geometric deep learning).

While I maintain interest in genomics and transcriptomics, my primary efforts are now centered on
structural bioinformatics, co-folding algorithms, and related AI methods.


<a id="selected-work"></a>

## <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/section-work.svg" alt="Selected work" width="100%">

<a id="-does-the-surrogate-keep-the-knot"></a>

### <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/project-knot.svg" alt="Does the surrogate keep the knot?" width="100%">
**Topology preservation in learned polymer-dynamics models**

Learned surrogates for molecular dynamics are graded on *structure* (radius of gyration, contacts)
and *dynamics* (diffusion, relaxation). This project asks a third question those metrics can miss
entirely: **when a surrogate rolls out a knotted polymer, does the knot survive?**

On a controlled ladder of coarse-grained Kremer–Grest systems, the model with the **best**
structural score (Rg-W2 = 0.02) retains the trefoil in only **49%** of frames — the ring breaks and
collapses into a compact tangle that still *looks* right structurally. Only a topology metric
exposes it. The stable steppers keep the knot **100%** of the time, with no topology conditioning
at all.

> Stability — not expressivity, not topology-conditioning — is what preserves topology.

<a id="-mem-calvados-membrane-pipeline"></a>

### <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/project-membrane.svg" alt="MEM-CALVADOS membrane pipeline" width="100%">
**Coarse-grained membranes, from force field to ray-traced frame**

End-to-end simulation and analysis for coarse-grained bilayers and vesicles: curvature and
electrostatics analysis, HCN1 in a membrane environment, vesicle systems up to 35 nm, and an
OVITO/Tachyon rendering path that turns trajectories into publication frames.

<a id="-dna-origami-nanoswitches"></a>

### <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/project-origami.svg" alt="DNA origami nanoswitches" width="100%">
**Characterizing the bond angle distribution of DNA origami nanoswitches — master's thesis, 2025**

Scaffold extensions on a DNA origami nanoswitch, built in oxView and simulated with the oxDNA2
force field in LAMMPS. The thesis went after one mechanical property of these devices: how the
**bond angle distribution** across a flexible linker responds to linker length.

The obvious hypothesis is that a longer linker buys more conformational freedom. It doesn't.
Across linkers of 10, 20, 30 and 40 nucleotides, angular variance *falls* as the linker grows,
decaying exponentially — longer linkers **stabilize** the joint rather than loosening it.

https://github.com/user-attachments/assets/919276d8-6a91-46fc-bdd3-2cc9d2bb8c4b


<a id="about-me"></a>

## <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/section-about.svg" alt="About me" width="100%">

- Background in structural biology, materials science, computational epigenetics, and neuroscience.
- Passionate about understanding systems at molecular, biological, and computational levels.
- 🌱 Currently learning geometric deep learning, manifold learning, and advanced docking / side-chain packing.
- 🤔 Seeking collaboration on persistent homology and optimization challenges in protein modeling.
- 💬 Ask me about protein folding algorithms, geometric deep learning on biomolecules, or AlphaFold variants.
- ⚡ Fun fact: humans are about one centimeter taller in the morning than at night, from spinal disc decompression.

<a id="toolkit"></a>

## <img src="https://raw.githubusercontent.com/joecampdb/joecampdb/main/assets/glass/section-toolkit.svg" alt="Toolkit" width="100%">

**Structure prediction & design**

<kbd>AlphaFold</kbd>
<kbd>ColabFold</kbd>
<kbd>Boltz-2</kbd>
<kbd>ProteinMPNN</kbd>
<kbd>DiffDock</kbd>
<kbd>AutoDock</kbd>

**Geometric deep learning**

<kbd>PyTorch Geometric</kbd>
<kbd>e3nn</kbd>
<kbd>CUDA</kbd>

**Simulation**

<kbd>GROMACS</kbd>
<kbd>OpenMM</kbd>
<kbd>LAMMPS</kbd>
<kbd>oxDNA</kbd>
<kbd>MDAnalysis</kbd>

---

<div align="center">

📫 **[joecamxtc@gmail.com](mailto:joecamxtc@gmail.com)** &nbsp;·&nbsp; 𝕏 **[@6ioneer](https://x.com/6ioneer)** &nbsp;·&nbsp; he/him

<sub>Several repositories are private while the work is in progress.</sub>

</div>
