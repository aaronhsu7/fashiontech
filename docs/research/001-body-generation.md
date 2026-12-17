# R-001 · 3D human body generation

Research for review · 17 December 2026 · Phase 0 · No implementation or local benchmark

## 1. Executive summary

**Test a measurement-constrained, fixed-pose mesh on CPU first.** Start with a manually calibrated MakeHuman core template as a control. Fit the native Anny model to the same measurements as the first reusable candidate. Try Meta's Momentum Human Rig (MHR) if the first two cannot represent the required shapes without distortion. Keep whichever simplest candidate passes independent geometry and garment tests. This is a proposed experiment, not a production selection.

The economic advantage is reuse. Solve once per corrected profile, bake one mesh and reuse it across every shirt, color, camera angle and side-by-side view. The proposed paths have commercially usable asset options without a negotiated model fee (§6). They still require calibration and validation. No shared benchmark establishes which is cheapest per **accepted** body.

**Keep the tape measurements authoritative for comparisons.** On the published [HBW test](https://shapy.is.tue.mpg.de/hbwleaderboard.html), SHAPY's chest error was 65 mm. In the FRD example the two sizes differ by 100 mm. A plausible image could therefore misrepresent a commercially meaningful amount of ease. This comparison illustrates scale, not the probability of recommending the wrong size.

**Personalized release remains blocked on separate evidence.** Neither a convincing mannequin nor a rig with facial controls establishes a shopper-approved photorealistic likeness. Plan a separate head trial after D5 and test the assembled result through a full rotation. Numerical comparisons can operate independently.

## 2. Problem definition

Scope follows [AGENTS](../../AGENTS.md), [README](../../README.md), [BRD v0.2](../BRD.md) and controlling [FRD v0.1](../FRD.md). The target is one regular-fit short-sleeve crew-neck T-shirt on responsive web. Advanced physics, layering and general-purpose animation are deferred. For a solo founder the relevant comparison includes capture friction, engineering and rights clearance as well as compute.

| Decision the product must support | Evidence needed | Requirements |
|---|---|---|
| How much room does this size provide? | Compatible, sourced body and garment measurements with signed differences, independent of graphics | F-02, F-06–08, BL-02–05, BL-08 |
| Where do shoulder, sleeve and hem land? | Stable metric surface, known landmarks, unscaled garment, comparison to actual worn views | BR-03, F-04, F-09 |
| What changes across sizes? | Same body, pose, material, head and synchronized cameras, even after reset | F-10–11 |
| Does this look like me? | Consented photos, reviewed body and explicit likeness approval with retry and deletion | BR-11/13, F-03–04, F-13 |

A synthetic mannequin tests the pipeline. A public mannequin option remains D1. Personalized try-on requires a front body image, facial consent, sufficient face references, approval and confirmed variant data. Whether the body solver should use those pixels is a separate technical question.

## 3. Technical background

### Separate representation, inference and display

A body model maps shape and pose controls to vertices. An estimator infers controls from measurements or images. A renderer turns a surface, materials, lights and camera into pixels. These choices can be mixed. For example, [SMPL](https://smpl.is.tue.mpg.de/) supplies a shape space while [SHAPY](https://shapy.is.tue.mpg.de/) estimates shape. An estimator's error cannot be assigned to every use of its underlying representation.

A 100 cm loop admits many cross-sections. At fixed perimeter a deep, narrow chest and a shallow, broad chest can have different shirt clearance. Shoulder slope, bust projection, back curvature and posture are also underdetermined. A frontal silhouette lacks depth and loose fabric obscures the body. Keep unobserved geometry explicitly estimated. Never write it into a missing profile field as a fact.

### Define the measurement before optimizing it

Proposed D2 protocol for testing, subject to review. Freeze posture, breathing guidance, tape tension and reference illustrations. Store original units, source, confirmation, uncertainty and landmark definition. Treat self-report as supplied, with verification status separate. Normalize lengths to cm. Keep weight optional.

| Quantity | Proposed operator and independent check |
|---|---|
| Stature and inseam | Floor to crown excluding hair, crotch to floor in specified stance. Check against physical heights. |
| Chest, waist, hips | Mark the intended levels. Intersect torso triangles with the corresponding planes, exclude arms, join closed contours and measure perimeter. Compare with a level tape. Report where a taut tape bridges concavities. |
| Shoulder, torso, arm | Record shoulder endpoint convention, straight breadth versus across-back path, neck origin, arm bend and wrist endpoint. Compare like paths only. Measure sleeve origin separately. |
| Held-out geometry | Reserve front-to-back depth, upper-arm girth, shoulder slope and side outline for validation. Do not optimize against the same data used to claim recovery. |

[SMPL-Anthropometry](https://github.com/DavidBoja/SMPL-Anthropometry) illustrates landmark and section definitions. Its vertex indices cannot simply be transferred to a different topology. Recheck after posing, head attachment, decimation and export.

### What published numbers establish

| Source and protocol | Published result | Bound on interpretation |
|---|---|---|
| [Choutas et al., CVPR 2022, HBW test leaderboard](https://shapy.is.tue.mpg.de/hbwleaderboard.html) | SHAPY height/chest/waist/hips errors 51/65/69/57 mm, P2P 20K 21 mm | Surface distance and girth error differ even on the same predictions. No guarantee for a specific shopper. |
| [Ruiz et al., BodyM, Tables 1–2](https://arxiv.org/pdf/2210.05667#page=6), Test-A, 87 subjects | Chest MAE 33.95 mm single view, 28.66 mm two views, 19.38 mm two plus height, 15.92 mm two plus height and weight | Within-study ablation using silhouettes and scan-derived targets. Weight alone with two views gave 15.22 mm, so more inputs did not uniformly help. Predicts measurements, not collision-ready bodies. |
| [Chen et al., CVPR 2025, mobile comparison](https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_A_Focused_Human_Body_Model_for_Accurate_Anthropometric_Measurements_Extraction_CVPR_2025_paper.pdf#page=7) | Focused method reports 3.32 cm chest MAE versus YouFit 5.1 cm in a six-person comparison | Small sample. The scan-based comparator did not win there. Insufficient evidence to rank phone scanning generally. |

These studies differ in capture, reference geometry, populations and outputs. Do not pool or rank across rows. No equivalent independent T-shirt coverage, mobile latency, shopper likeness or founder cost benchmark was found for the candidates below. A fitted-input residual near zero would establish constraint satisfaction only.

## 4. Individual approach evaluations

Engineering judgments below assume one neutral pose. Resource classes and costs are defined in §5. Licensing details and exceptions are in §6.

### 4.1 SMPL

[Original model and tools](https://smpl.is.tue.mpg.de/) learn shape and pose corrections from scans and apply skeletal skinning. Shape coefficients, joint rotations and global placement yield a consistent triangulated body. Fit coefficients and scale separately from the pose. Individual coefficients can change several dimensions. Limited shape variation may leave correlated residuals. Stable correspondence is useful for garment attachment and existing research such as [TailorNet](https://arxiv.org/abs/2003.04583), but learned drape depends on the training garments. No identity texture or detailed personal face follows from shape. Strong research ecosystem, significant licensing dependency for this narrow scope.

### 4.2 SMPL-X

[SMPL-X and SMPLify-X](https://smpl-x.is.tue.mpg.de/) extend the articulated surface to hands and expressive facial geometry. The fitting pipeline uses image features and priors to infer parameters. Direct parameter evaluation is much simpler than solving an image fit. A continuous neck and head simplify assembly, but expressions and finger articulation add little to a fixed T-shirt test. Skin texture, hairline and true profile still require evidence. Freeze unused joints. Validate any topology-specific garment mappings afresh. [Official implementation](https://github.com/vchoutas/smplx) supports research integration, with separate rights checks.

### 4.3 MakeHuman and MPFB

Use [authored vertex targets](https://static.makehumancommunity.org/mpfb/docs/assets/concept_targets.html) and [character controls](https://static.makehumancommunity.org/mpfb/docs/characters/modeling.html) to produce an editable, optionally rigged body from slider values. For Phase 0 an artist can place landmarks and manually match a mannequin offline. Export only audited assets. A slider setting has no inherent cm guarantee. Combined changes can shift landmarks and distort the armpit. A textured human appearance is possible, personal identity remains unverified. [Community tools and releases](https://static.makehumancommunity.org/about/license.html) reduce authoring work. Manual edits per shopper would defeat automation.

### 4.4 Custom parametric mesh deformation

Start with an owned or cleared template. Adjust longitudinal landmark spacing and local width/depth fields using smooth weighted vertex offsets or a cage. Preserve connectivity and constrain transitions at neck, shoulders and elbows. This gives direct regional control and a cheap static collider. A circular or uniformly scaled torso is a useful negative control because it can hit chest circumference while misplacing sleeves. Extreme proportions can invert triangles, collapse underarms or stretch texture. The team owns every corrective shape, regression case and asset migration. Limit custom work to a few demonstrated residuals.

### 4.5 Anny

[Brégier et al.](https://arxiv.org/abs/2511.03589) build a differentiable model from MakeHuman knowledge without fitting a proprietary scan distribution. [Native rig and local controls](https://github.com/naver/anny) map phenotype, regional changes and pose to a skinned mesh. Differentiability makes joint optimization attractive, although branching contour extraction may still require finite differences or a smooth surrogate. Test the final mesh with exact contours. Use only a small identifiable subset of controls. Avoid inferring demographic labels from photographs. Recent updates and examples help, but pin versions and retest vertex maps. It shares asset ancestry with the manual control, so agreement is not independent validation.

### 4.6 MHR

[Meta's MHR](https://github.com/facebookresearch/MHR) separates skeletal and surface variation, includes pose correctives, facial blendshapes and multiple detail levels. [Technical report](https://arxiv.org/abs/2511.15586). Inputs are identity, pose and expression parameters. Evaluate as a standalone rig without an image network. Useful if independently varying bone proportions and soft tissue solves shoulder or arm problems. More parameter coupling and level-specific landmark work than a static template. Check each level against the master collider. Official PyTorch assets make a second implementation plausible. No verified sparse-input girth advantage.

### 4.7 Single-image reconstruction

A monocular regressor such as [SHAPY](https://github.com/muelea/shapy) or [SAM 3D Body](https://arxiv.org/abs/2602.15989) infers pose and shape from RGB, optionally with prompts in SAM. [Anny-Fit](https://arxiv.org/abs/2605.04728) adds a recent camera-space optimization alternative. Their outputs can initialize a fit. Require a scale reference and check against supplied dimensions. Occlusion, lens perspective, foreshortening and clothing can change predictions. Geometry lacks observed back texture. Projected front pixels may look convincing from one angle only. The [SAM setup](https://github.com/facebookresearch/sam-3d-body/blob/main/INSTALL.md) adds checkpoint and environment management. No demonstrated benefit for this MVP over the measurement baseline.

### 4.8 Multi-image reconstruction

**Guided front and side.** Use silhouettes with height and pose checks to infer dimensions as in [BodyM](https://arxiv.org/abs/2210.05667), or fit one shape to both cameras. A measurement vector still needs a surface generator. A second outline constrains depth, but inconsistent stance, baggy clothes and segmentation errors can overwhelm that benefit. Test the marginal value of one extra capture before requiring it.

**Dense capture.** [COLMAP](https://github.com/colmap/colmap) estimates cameras and reconstructs visible surfaces from overlapping views. Add metric calibration, registration to a body template, hole repair, simplification and texture baking. Multi-view color may help appearance. Motion, featureless fabric and hidden skin make a dressed scan a poor direct collider for a second shirt. Mature general-purpose tooling leaves human-specific cleanup to us. Reserve controlled captures for references.

### 4.9 Measurement-constrained reconstruction

For compatible inputs, minimize weighted squared differences between mesh measurements and supplied values with penalties for implausible shape, roughness and self-contact. Normalize by measurement repeatability when known. Start with stature and segment lengths, jointly solve girths and widths, remeasure every constraint and reject unresolved conflicts. Do not silently compromise a confirmed value to improve the silhouette. Multiple plausible solutions indicate uncertainty even if the residual is small.

A learned inverse is an alternative. [Ludwig et al., A2B](https://arxiv.org/abs/2409.17671) predict shape from anthropometry. The [released inference interface](https://github.com/kaulquappe23/a2b) expects a much richer set including bilateral hand, foot and limb dimensions in meters. Validate a sparse variant before use. Never populate missing fields merely to run it. Training and maintaining a replacement requires rights-cleared examples and independent validation.

### 4.10 Hybrid fitting

Fit the measured template first. Use a calibrated silhouette or image-estimated pose only to distinguish otherwise acceptable solutions. Limit influence in clothed or low-confidence regions. If image evidence conflicts, explain the mismatch and request correction or retake. Keep the valid measurement result. Attach independently reconstructed head geometry at a defined neck boundary, blend materials and lock the approved assembly. This combines the strongest controls with plausible depth cues, at the expense of capture, consent, model maintenance and new failure paths. Require a measured gain on withheld geometry before adding body-image inference.

## 5. Comparative evaluation matrix

These are planning judgments for body generation only. Control describes how directly supplied measurements can constrain geometry. No row has established FashionTech accuracy or passed F-04. All mesh routes assume a validated, baked web export. Every interactive viewer still needs device graphics capability.

| Path | Metric control and main uncertainty | Visual potential before personal head work | Garment and browser integration | Compute | Solo effort and ongoing support | Rights |
|---|---|---|---|---|---|---|
| SMPL | Indirect, correlated shape | Anatomical surface | Stable mesh, established mappings, bake | C | Medium, mature tools | Negotiate |
| SMPL-X | Indirect, image and pose ambiguity | Expressive geometry | Stable mesh, retarget and simplify | C, G for image fitting | High, maintained research dependencies | Negotiate |
| MakeHuman | Manual, slider coupling | Authored skin and proportions | Inspect and clean exported mesh | L | Low for one, high per shopper, community tools | Core CC0 |
| Custom deformation | Direct locally, unknown extremes | Template dependent | Simple fixed collider and small export | L or C | Medium initially, own corrections | Source dependent |
| Anny | Optimizable, prior may miss shapes | Articulated, editable | Native maps required, bake once | C | Medium, evolving upstream | Audited subset |
| MHR | Optimizable skeleton and surface, complex inverse | Detailed rig | Multiple detail levels, check drift | C | Medium–high, official assets | Apache 2.0 |
| Single image | Weak absolute scale, unseen depth | Pose and shape, incomplete appearance | Parametric output needs metric refit | G + C | High, checkpoint stack | Model specific |
| Two views | Better depth cue, capture dependent | Silhouette only | Need fitted mesh for both uses | C for supplied masks, G optional | Medium–high, capture QA | Solver and segmentation dependent |
| Dense photos | Needs scale, captures clothing | Strong visible texture potential | Repair, register and reduce | D | High, mature tools plus cleanup | BSD core |
| Tape solve / A2B | Explicit residuals / learned approximation | Inherits base | Inherits topology, reusable mesh | C | Medium solver, high retraining | Base plus estimator |
| Hybrid | Explicit constraints, image conflict risk | Best opportunity for personal detail | Neck seam and material QA, one frozen asset | C plus optional G | High, multiple pipelines | All components |

### Infrastructure sensitivity, not measured runtimes

Use [Cloud Run instance-based list rates](https://cloud.google.com/run/pricing) as a USD example, with [L4 configuration requirements](https://docs.cloud.google.com/run/docs/configuring/services/gpu). No service selected. Rates used per second are $0.000018 per vCPU, $0.000002 per GiB and $0.0001867 per non-redundant L4. Recheck region, billing minima and capacity before budgeting.

| Class | Hypothetical allocated resources and billed time | Compute per attempt | 1,000 attempts |
|---|---|---:|---:|
| L | Existing workstation or browser CPU, no remote generation | $0 incremental cloud compute | $0 |
| C | 2 vCPU, 4 GiB, 60 s, no GPU | $0.00264 | $2.64 |
| G | 4 vCPU, 16 GiB, one L4, 60 s | $0.017442 | $17.44 |
| D | Same allocation as G, 600 s | $0.17442 | $174.42 |

These times are sensitivity points. They do not establish hardware sufficiency, VRAM fit or how long any model runs. CPU-first fitting assumes batch one and a small active parameter set. Profile forward evaluation separately from iterative fitting. For two views, include preprocessing per view. For a staged G + C run add both allocations. Do not charge three body solves for three shirts.

Estimate actual cost by dividing total billed compute including retries, startup and idle time, storage, transfer, licenses and review labor by accepted profiles. Track separate incremental garment, face and viewer costs. Tables exclude all but active example allocations, including any discounts. At these example rates, even modest manual cleanup could dominate compute. No commercial SMPL quote, head vendor cost or measured acceptance rate is available.

## 6. Commercial licensing analysis

Official terms reviewed for screening on the research date. Recheck the exact release, files, dependencies and distribution plan before use. A research paper confers no software or dataset rights.

| Component | Source and practical disposition |
|---|---|
| SMPL and SMPL-X generators | [SMPL model terms](https://smpl.is.tue.mpg.de/modellicense.html) and [SMPL-X model terms](https://smpl-x.is.tue.mpg.de/modellicense.html) restrict the research grants. Obtain commercial authorization covering startup evaluation, hosted generation, derivatives and delivery before relying on either. Do not assume a free internal prototype exemption. |
| Finished bodies | [SMPL Body](https://smpl.is.tue.mpg.de/bodylicense.html) and [SMPL-X Body](https://smpl-x.is.tue.mpg.de/bodylicense.html) specify CC BY 4.0 for defined subsets excluding shape blendshapes and creation tools. Credit, license link and change indication apply. A qualifying acquired body may be shareable. This does not authorize operating the generator or shipping its shape basis. |
| MakeHuman / MPFB | [Project license](https://static.makehumancommunity.org/about/license.html) identifies CC0 core assets, AGPL MakeHuman code and GPL MPFB code. Use audited core artwork offline. Review code obligations before integrating, modifying or distributing tools. Check community hair, textures and clothing individually. |
| Anny | [Repository license section](https://github.com/naver/anny#license) lists Apache 2.0 code, CC0 MPFB and face-unit data, and noncommercial SMPL-X topology. Free installation can fetch restricted assets. Pin native files, disable unreviewed downloads and exclude optional conversion assets. |
| MHR versus SAM 3D Body | [MHR license](https://github.com/facebookresearch/MHR/blob/main/LICENSE) and [maintainer clarification](https://github.com/facebookresearch/MHR/issues/62) cover MHR code and assets under Apache 2.0. Verify the bundled license. Preserve applicable notices and mark changes. [SAM terms](https://github.com/facebookresearch/sam-3d-body/blob/main/LICENSE) separately grant limited royalty-free rights with redistribution, acknowledgment, use and trade restrictions. Audit checkpoints and upstream models separately. |
| Research estimators | [SHAPY](https://shapy.is.tue.mpg.de/license.html) and [DECA face reconstruction](https://github.com/yfeng95/DECA/blob/master/LICENSE) have noncommercial scientific research terms. [A2B repository](https://github.com/kaulquappe23/a2b) lists MIT, which does not clear the target body model. BodyM, Chen and Anny-Fit are evidence only here. Commercial rights to their entire pipelines were not established. |
| Custom, multi-view and hybrid | [COLMAP](https://github.com/colmap/colmap#license) uses new BSD with separate dependency terms. An original solver still needs provenance for templates, training data, masks, textures, face components and exports. A hybrid inherits each applicable obligation. |

Before adoption, keep a manifest with file hashes, upstream versions, license text, notices, permitted deployment and output rights. Check server and browser distribution separately. Shopper consent for fitting does not supply training permission.

## 7. Technical risks and decision triggers

| Failure | Detection and response |
|---|---|
| Perfect chest loop, wrong shape | Compare held-out depth and side profile against the physical reference. If ambiguous, test a depth measurement versus a guided side view. |
| Inconsistent inputs or inaccessible body types | Repeat measurements, try multiple initial shapes, track residuals and rejected cases by proportion. Withhold uncertain geometry. Do not force everyone toward an average. |
| Body moves when size changes | Compare canonical vertex, transform, pose, head and material hashes. Reject stale jobs keyed to superseded inputs. |
| Plausible shirt hides impossible geometry | Measure rest dimensions, penetration depth and area, shoulder seams and hem separately. Five shirt dimensions do not uniquely define armhole, pattern or fabric stretch. Label inferred details and withhold invalid views. |
| Browser changes units or shape | Round-trip reference distances and world transforms on each detail level. Inspect normals, seams, clipping and mobile memory with two views. |
| Personal likeness fails at profile | Check held-out views, texture continuity and approval across varied features. Retake or block personalized fitting. Never substitute a generic face. |
| Private assets persist | Use owner-scoped access, exclude raw data from logs and version control, track source-to-derivative deletion including caches and provider copies. Exercise a failed removal. |

## 8. Recommended MVP and proposed architecture

1. **Profile and independent fit.** Version consent, inputs and measurement definitions. Resolve conflicts before comparison. Preserve verified, derived and estimated status. Compute signed differences only for compatible pairs. D3 must approve any ranking. F-05 ingestion and F-12 retailer return stay outside the solver.
2. **Body generation.** Start with the manual control, then evaluate native Anny plus a bounded measurement solve. Compare with a small custom deformation if most corrections are local. Use MHR if skeletal variation remains a problem. Reject meshes with unresolved residuals or invalid surfaces. Store source version, parameter set, landmark map, inferred regions and validation report.
3. **Head and review.** After D5, test calibrated face views and a rights-cleared textured 3D head against F-04, including eyes, nose, lips, jaw, hairline, skin tone, texture and distinctive features without beautification. Register at the neck without changing stature or shoulder geometry. Review beside reference photos, allow retry and require shopper approval. No production face solution is established by this report.
4. **Garment and viewer.** Freeze the approved assembly. Derive a checked collision surface and render mesh from the same master. Preserve the confirmed shirt rest geometry and apply only approximate drape. Export a private [glTF 2.0](https://registry.khronos.org/glTF/specs/2.0/glTF-2.0.html) asset in meters, converting cm once by dividing by 100. A [browser loader](https://threejs.org/docs/pages/GLTFLoader.html) can display baked geometry without shipping the solver. Share body buffers and synchronize cameras. Retain numerical comparisons during failures.
5. **Lifecycle.** Invalidate dependent approvals and renders on relevant edits. Show progress, explain missing inputs, permit retries and ignore obsolete completions. Delete affected versions under F-13.

## 9. Recommended long-term approach

Build a consented validation set spanning different torso depths, shoulder slopes, postures and body proportions. Compare repeated guided tape measurements, one additional depth measurement and calibrated front/side capture on the same participants. Keep the least burdensome method that improves held-out shape and actual coverage enough to justify its rejection rate and cost. Test MHR or a commercially licensed scan prior if template bias persists. Obtain quotes before investing in a migration.

If fitting time becomes material, evaluate a learned initializer trained on authorized data followed by the same residual checks. Keep dense scanning for reference where justified. Expand into learned or physical drape only after collecting pattern and fabric evidence. Revisit the representation if new categories require poses or contact regions the current model cannot support.

## 10. Proposed proof of concept

**Hypothesis.** A CPU-fitted, cleared mesh can preserve one mannequin's dimensions and reveal real differences among three shirts while keeping the body fixed. A second hypothesis is that fitting a richer rig improves independent coverage enough to justify integration. Neither has been tested.

**Dependencies and data.** Use a fixed mannequin, tape, marked landmarks, scale reference, tripod, three physically measured variants of one regular-fit tee and local evaluation hardware. Begin with synthetic fixtures if physical items are unavailable. Keep physical validation unverified until collected. No shopper photos, accounts or external processing in the initial test.

**Protocol.** Record hardware, versions, solver settings, camera calibration, lighting, pose, unit conversions and asset hashes. Repeat reference measurements independently and record their spread. Capture unclothed mannequin and dressed front, side and back views where available. Keep held-out measurements hidden during fitting. Fit each candidate to identical inputs, freeze its body, then run all three garments with identical garment logic. Change one variable per trial. Keep synthetic cases distinct from actual measured shirts.

| Check | Procedure and observable evidence |
|---|---|
| F-02, AC-02a/b, AC-04a/b | Round-trip 40 in to 101.6 cm. Reject zero. Edit chest mid-generation and force a failure. Verify the old result never activates and retry retains corrections. |
| BR-03, D2, D4 | Compare height plus chest alone, then add shoulders, torso, waist, hips and arm length incrementally. Test inseam for full-body proportions. Report signed and absolute error per field in cm before and after export, held-out depth and upper-arm error, landmark displacement, failed loops and self-intersections. |
| Test 1, AC-06a/b, AC-08a/b | For a 100 cm chest use 96, 110 and 120 cm fixtures. Expect −4, +10 and +20 cm offline. Accept 60 cm doubled only for confirmed flat half-chest. Reject body-chart-only ease. Inspect where room appears. Do not rank a lone measured size against unknowns. |
| Test 2, BL-04 | Reproduce 86 minus 60 giving 26 cm only for matching reference paths. Change shoulder placement separately and measure the worn sleeve endpoint against the reference. |
| Test 3, AC-09a/b | Shorten rest length by 10 cm. Verify the exact rest change and record visible hem motion separately. Induce a collision. Log maximum penetration, affected surface area and location. Withhold invalid output without enlarging the shirt. |
| AC-10a, AC-11a | Rotate 360°, zoom, reset and compare M/L at +10/+20 cm with a 10 cm difference. Check keyboard controls, shared geometry, appearance and camera on mobile and desktop. Force one render failure. Face identity remains unverified in this stage. |
| D4 operations | Record cold and warm solve, export, load and render timings, peak CPU memory and VRAM if used, payload, frame time, retries, intervention minutes and cost per accepted result. Record hardware and sample count alongside any timing summary. |

**Evaluation.** Preserve per-trial inputs, undraped dimensions, output landmarks, reference views, residuals, invalid cases and cost. Mark each check pass, fail or unverified. Exact arithmetic and immutable-body checks are invariants. For D4 propose tolerances using reference repeatability, measured error and the smallest meaningful size difference. If measurement noise obscures that difference, improve capture or withhold the claim. Freeze thresholds before independent retesting. Choose the lowest total-cost passing path. If none passes, keep numerical comparisons and isolate the failing layer.

**Separate post-D5 trial.** With consenting participants test AC-03a/b, AC-04c, facial AC-10a, AC-11a and AC-13a/b. Verify decline, bad upload, retry, revocation and failed vendor deletion. Compare front, three-quarter and both profiles to held-out photos under matched lighting. Record self-recognition, realism, seam artifacts, retakes and approval separately by participant and capture conditions. Test sign-out and cross-account isolation if D1 adopts accounts. Test body-shape generalization separately on held-out people. One mannequin cannot establish population accuracy or return reduction.

**Current outcome.** All local checks are unverified. D1 access and mannequin policy, D2 minimum inputs, D3 ranking, D4 tolerances and economics, D5 retention and D6 retailer authorization remain open. Synthetic feasibility can proceed independently. No release recommendation follows from published results alone.

## 11. References and reproduction notes

Direct links accompany claims and license dispositions above. For replication, begin with these primary artifacts.

- [HBW datasets](https://shapy.is.tue.mpg.de/datasets.html), [evaluation repository](https://github.com/muelea/shapy) and [test results](https://shapy.is.tue.mpg.de/hbwleaderboard.html). Keep the evaluation protocol and units together.
- [BodyM paper](https://arxiv.org/pdf/2210.05667) and [focused measurement paper](https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_A_Focused_Human_Body_Model_for_Accurate_Anthropometric_Measurements_Extraction_CVPR_2025_paper.pdf). Distinguish scan-derived measurements from human tape references.
- [Anny source](https://github.com/naver/anny), [MHR source](https://github.com/facebookresearch/MHR), [MakeHuman source](https://github.com/makehumancommunity/makehuman) and [SAM 3D Body source](https://github.com/facebookresearch/sam-3d-body). Pin revisions and archive applicable terms before experiments. Published values were reviewed, not reproduced.

### Publication chronology

Publication years refer to the papers. Exact dates below are first arXiv submissions, distinct from subsequent revisions and repository releases. Living documentation, pricing and license pages were consulted on 17 December 2026.

| Publication or posting | Source |
|---|---|
| 2015 | [SMPL, ACM Transactions on Graphics](https://smpl.is.tue.mpg.de/) |
| 2019 | [Expressive Body Capture, CVPR](https://smpl-x.is.tue.mpg.de/) |
| 10 March 2020 | [TailorNet](https://arxiv.org/abs/2003.04583) |
| 2022 | [SHAPY, CVPR](https://shapy.is.tue.mpg.de/) |
| 11 October 2022 | [Human Body Measurement Estimation with Adversarial Augmentation](https://arxiv.org/abs/2210.05667) |
| 26 September 2024 | [A2B](https://arxiv.org/abs/2409.17671) |
| 2025 | [Focused Human Body Model, CVPR](https://openaccess.thecvf.com/content/CVPR2025/papers/Chen_A_Focused_Human_Body_Model_for_Accurate_Anthropometric_Measurements_Extraction_CVPR_2025_paper.pdf) |
| 5 November 2025 | [Human Mesh Modeling for Anny Body](https://arxiv.org/abs/2511.03589) |
| 19 November 2025 | [Momentum Human Rig](https://arxiv.org/abs/2511.15586) |
| 17 February 2026 | [SAM 3D Body](https://arxiv.org/abs/2602.15989) |
| 6 May 2026 | [Anny-Fit](https://arxiv.org/abs/2605.04728) |
