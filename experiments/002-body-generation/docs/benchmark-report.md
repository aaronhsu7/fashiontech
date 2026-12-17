# EXP-002 · Benchmark report

17 December 2026 · M1 Pro · Native Anny 0.6.2 · CPU only

**Decision.** Retain native Anny for the next geometry experiment. The measured update times support local exploration. Fixed percentages of height do not reliably isolate equivalent sections across shapes. Resolve that before optimizing a personalized mesh.

## Eight synthetic fixtures

All values below are measured on the native resting surface. The [parameter reference](parameters.md) defines the complete baseline. Apply only the overrides listed here. Age stays 0.75, both arm offsets stay zero, and shoulder spacing stays zero except in the mixed case. Every mesh had 13,718 vertices, 27,420 triangular faces and the same indexed connectivity. The baseline had four connected surface components, with 13,348, 226, 72 and 72 vertices. All were retained. Mesh components and plane loops are different quantities.

| Fixture | Overrides from baseline | Height cm | Width cm | Depth cm |
|---|---|---:|---:|---:|
| baseline | none | 183.21 | 117.07 | 47.99 |
| shorter | height 0.25 | 155.98 | 101.99 | 41.53 |
| taller | height 0.75 | 210.45 | 132.16 | 54.45 |
| lighter | weight 0.25 | 183.21 | 117.07 | 47.58 |
| fuller | weight 0.75 | 183.21 | 117.07 | 48.23 |
| muscular | muscle 0.85 | 183.21 | 117.07 | 47.55 |
| proportions | proportions 0.80 | 182.97 | 115.28 | 48.01 |
| mixed | height 0.35, weight 0.70, muscle 0.65, gender 0.80, measure-shoulder-dist-incr 0.20 | 163.57 | 105.04 | 42.48 |

### All closed section perimeters in cm

Each slash separates disconnected loops. Ordering is longest first within a slice. No correspondence between rows or anatomical interpretation is implied.

| Fixture | A · 75% | B · 60% | C · 50% |
|---|---|---|---|
| baseline | 97.54 / 34.72 / 34.72 | 83.87 / 32.59 / 32.59 | 107.26 |
| shorter | 127.84 | 72.68 / 25.96 / 25.96 | 94.47 |
| taller | 105.20 / 37.19 / 37.19 | 95.71 / 30.93 / 30.93 / 9.51 / 9.51 | 132.02 |
| lighter | 96.14 / 32.64 / 32.64 | 80.40 / 32.52 / 32.52 | 103.06 |
| fuller | 99.66 / 36.30 / 36.30 | 87.31 / 32.88 / 32.88 | 110.71 |
| muscular | 97.93 / 35.18 / 35.18 | 83.03 / 32.20 / 32.20 | 104.34 |
| proportions | 95.02 / 33.89 / 33.89 | 85.28 / 33.49 / 33.49 | 107.04 |
| mixed | 140.29 | 75.40 / 26.82 / 26.82 | 99.61 |

- Moving height from 0.25 to 0.75 increased stature by 54.47 cm and overall width by 30.17 cm. The shorter fixture's single 75% loop was longer than the tallest fixture's largest 75% loop. Treat a change in loop count as a correspondence warning.
- Moving weight from 0.25 to 0.75 left height effectively unchanged while the largest 60% perimeter rose by about 6.91 cm and the 50% perimeter rose by about 7.65 cm. The full bounding box barely captures these changes.
- Raising muscle to 0.85 increased the largest 75% loop slightly and reduced the 50% loop by about 2.92 cm. The mixed case cannot isolate the effect of any one parameter. These are local observations from sparse samples.

## Timings and resource use

[Benchmark script](../benchmark.py) run with `--cold`. CPython 3.12.10, four PyTorch CPU threads, batch one. Fresh temporary Anny cache construction took **27.307 s**. Subsequent model initialization from an existing local cache took **0.129 s** in that process. Imports excluded. Cache state, OS file caching and machine load affect these single observations.

Three warmup passes, then 20 measured repeats per fixture in fixed order. Before each sample an untimed generation sets a different height input. Time generation with mesh construction, then validation, bounding box and three slices. Update is the combined interval from target request through returned measurements. Each cell is median / 95th percentile in ms computed from individual trials. RSS is process resident memory sampled after the export checks. GLB size was 494,404 bytes for every case.

| Fixture | Generation | Measurement | Update | RSS MiB | OBJ bytes |
|---|---:|---:|---:|---:|---:|
| baseline | 10.07 / 12.33 | 26.82 / 28.29 | 37.16 / 40.38 | 1442 | 980867 |
| shorter | 10.78 / 14.04 | 27.43 / 33.09 | 38.64 / 44.46 | 1448 | 980877 |
| taller | 10.02 / 10.76 | 25.49 / 26.98 | 35.76 / 37.42 | 1449 | 980877 |
| lighter | 9.89 / 10.67 | 24.65 / 26.85 | 34.68 / 36.76 | 1457 | 980893 |
| fuller | 9.97 / 10.45 | 24.33 / 25.64 | 34.17 / 35.73 | 1450 | 980853 |
| muscular | 9.94 / 11.01 | 24.73 / 28.68 | 34.66 / 39.51 | 1403 | 980859 |
| proportions | 10.61 / 15.78 | 25.31 / 28.61 | 35.97 / 42.93 | 1165 | 980867 |
| mixed | 9.77 / 10.16 | 24.19 / 25.23 | 33.99 / 35.21 | 1162 | 980951 |

Process RSS was 226.34 MiB after imports, 1,379.92 MiB after both initializations and 1,791.78 MiB at peak including cold construction (macOS maximum resident size). Allocator retention makes the post-construction value unsuitable as a standalone model footprint. No paid compute or API charges. Local electricity and hardware costs unmeasured.

[Viewer benchmark](../benchmark_viewer.py) used a separate warm-cache process. Initialization took 0.022 s, RSS was 570.45 MiB after initialization and 714.81 MiB after updates. The local HTML endpoint returned HTTP 200. Alternating the stature slider between 0.25 and 0.50 for two warmups and 20 measured changes yielded **39.30 ms median and 40.74 ms p95** including callback, generation, measurement and Python scene updates. This excludes network delivery, WebGL paint and mouse handling. Browser access was unavailable for visual QA. Do not infer displayed frames per second from this test.

## Round trips and checks

For each shape write and reload both formats, invert the GLB rotation, validate the mesh, compare every vertex and face, and remeasure each section. Largest observed absolute errors across eight bodies are below.

| Format | Extent error cm | Sorted loop perimeter error cm |
|---|---:|---:|
| GLB | 0.000005961 | 0.000196768 |
| OBJ | 0.000000863 | 0.000005594 |

All 16 files retained face order, loop counts and coordinates within the vertex tolerance. Small discrepancies include floating-point serialization and slice sensitivity. Tests passed for all 24 EXP-002 cases and all 35 unchanged EXP-001 cases. The [raw run](../results/benchmark.json) records every parameter, bounding box corner, individual perimeter and file size. Local outputs are overwritten on rerun. Geometry is deterministic in the tested process, timings vary.

Next test landmark-relative planes, connected region identification and manual tape agreement. A valid loop may combine adjacent regions even when it is the only one. No independent human measurements were used.
