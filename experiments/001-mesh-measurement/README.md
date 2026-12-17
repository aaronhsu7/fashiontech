# EXP-001 — 3D mesh measurement extraction

17 December 2026 · Codex · Synthetic validation complete

**Question.** Can we extract physical lengths from a known, oriented triangle mesh and distinguish extraction error from the error incurred when a smooth surface is tessellated?

**Hypothesis.** For the fixtures below each measurement will agree with the corresponding faceted reference within 10⁻⁷ cm, and absolute curved perimeter error against the smooth solid will decrease at each tested resolution. This numerical regression threshold is deliberately well above floating point noise at these scales. It is not a product tolerance.

**Traceability.** [BRD](../../docs/BRD.md) BR-02/03, BL-03/04/07/08 and [FRD](../../docs/FRD.md) F-02/04, D2 and D4. Tests exercise unit normalization and geometry supporting AC-02a and AC-09a. UI conversion, garment coverage, the full Phase 0 fitting trial and facial likeness remain unverified. See [R-001 §3 and §10](../../docs/research/001-body-generation.md).

## Reproduce

Run from this directory with Python 3.13 and uv. If uv is missing, the following optional bootstrap keeps it local. On this machine use the first block followed by the second in the same shell.

```sh
python3.13 -m venv .venv-tools
.venv-tools/bin/python -m pip install uv==0.13.17
export PATH="$PWD/.venv-tools/bin:$PATH"
```

```sh
uv sync --locked --python 3.13
uv run --locked pytest -q
uv run --locked python benchmark.py
uv run --locked python visualize.py
```

The first sync needs package access. After sync the commands also support `uv --no-cache run --locked --offline` in place of `uv run --locked`. No model downloads, rendering server, GPU, SciPy or random seeds. Re-running overwrites only local report files. Per [experiment policy](../README.md), generated outputs stay ignored.

- [Summary report](results/report.md) groups errors by measurement, shape and resolution.
- [Measurement log](results/measurements.csv) gives input ID, face count, reference, observation, signed and absolute errors, absolute percentage, tessellation error and residual. Rows use unrounded calculations.
- [Section visualization](results/sections.svg) opens in a browser. Gray edges show the mesh and red lines show the actual section segments, projected and in plan. Panels scale independently.

## Setup and method

Local CPU run on macOS 15.7.9 arm64, CPython 3.13.1, uv 0.13.17. Locked NumPy 2.5.5, Trimesh 4.12.2 and pytest 9.2.0. Installed metadata lists MIT for Trimesh and pytest and BSD-3-Clause, 0BSD, MIT, Zlib and CC0-1.0 for NumPy components. [Python](https://docs.python.org/3/license.html) uses PSF terms and [uv](https://github.com/astral-sh/uv#license) offers MIT or Apache-2.0. Fixtures are generated locally from mathematical primitives. No third-party scans or personal data.

### Inputs and coordinate contract

Right-handed world frame, +X width, +Y depth, +Z height, front −Y. Z is an absolute elevation. Fixtures are centered at the origin. Measurements are derived from mesh coordinates in meters. Multiply by 100 once for reports. The following are specified ideal full dimensions in cm, in width × depth × height order.

| Shape | A | B |
|---|---|---|
| Rectangular prism | 40 × 30 × 180 | 74 × 24 × 65 |
| Circular cylinder | 30 × 30 × 120 | 62 × 62 × 45 |
| Elliptical cylinder | 40 × 28 × 110 | 72 × 18 × 73 |
| Sphere | 24 × 24 × 24 | 70 × 70 × 70 |

[shapes.py](mesh_lab/shapes.py) creates two sizes per family at N = 8, 16, 32, 64 and 128. N counts angular segments on curved surfaces. Spheres have N/2 latitude intervals. Boxes use 0 through 4 uniform subdivision passes, preserving flat faces as a control. N is not a comparable triangle budget across families. Only resolution changes within each series.

[measure.py](mesh_lab/measure.py) accepts a single indexed OBJ or PLY with explicit source units (m, cm or mm) and axes. For example, from Python in this directory with your own conforming synthetic file,

```python
from mesh_lab.measure import load_mesh, dimensions, section, distance

mesh = load_mesh("fixture.obj", units="cm", up="+Z", front="-Y")
print({name: 100 * m for name, m in dimensions(mesh).items()})
z = float(mesh.bounds[:, 2].mean())
perimeter_m, segments_m = section(mesh, z)
print(100 * perimeter_m)
print(100 * distance(mesh.vertices[0], mesh.vertices[1]))
```

Use accurate declarations. In-memory inputs must have meter units and the same up/front metadata. The validator checks finite coordinates, valid indices, referenced vertices, triangle degeneracy, watertightness, winding and positive volume. Unsupported units and misdeclared axis conventions are rejected. It cannot infer which direction a symmetric mesh faces or catch a rotated file falsely labeled upright. No automatic realignment or hole repair. Malformed file parsing may also raise loader exceptions.

### Measurements and independent controls

- Width, depth and height are world-axis maximum minus minimum. All fixtures deliberately include axis extrema. Compare to specified dimensions.
- Landmarks are opposite corners for boxes, positive X and Y rim extrema on the top of cylinders, and the corresponding equator points on spheres. Resolve to mesh vertices within 10⁻¹⁰ m. Compare straight-line distances with the box diagonal or √(a² + b²) for semiaxes a and b. Arbitrary point pairs need no mesh lookup in the distance API.
- [Plane intersection](https://trimesh.org/trimesh.intersections.html#trimesh.intersections.mesh_plane) uses the horizontal midplane, plus z = 0.3r on spheres. Reject nonfinite, exterior, boundary, coplanar-face and empty slices. Round endpoints to 10 decimal places in meters for graph connectivity only. Require unique noncollapsed edges, degree two and one connected component. Sum unrounded segment lengths. Open shells fail before slicing. The open-chain regression exercises the contour check independently.
- Ideal central perimeters are 4(a+b) for boxes, 2πr for circles and four times the integral of √(a²sin²t + b²cos²t) over [0, π/2] for ellipses. [Gauss–Legendre quadrature](https://numpy.org/doc/stable/reference/generated/numpy.polynomial.legendre.leggauss.html) at order 64 approximates this last integral. Order 128 agrees within 10⁻¹³ m on both fixtures. This is a convergence check, not a rigorous error bound.
- Independently predict the faceted circle with 2Nr sin(π/N). For ellipses sum analytical chord lengths using interval midpoints. For the upper sphere slice the ideal radius is √(r² − z²). The faceted radius interpolates linearly in z between the bounding latitude rings before applying the polygon formula. No extracted segments enter these references.

### Error accounting

For observation M, ideal I and faceted prediction P in cm, signed error is M − I, absolute error is |M − I| and absolute percentage error is 100|M − I|/I. All references are positive. MAE and maximum are the arithmetic mean and maximum of absolute errors in each group. Each CSV row has equal weight. Spheres have one extra measurement. The pooled mean therefore depends on the chosen test mix.

Signed error decomposes into **tessellation** P − I and **extraction residual** M − P. Residual includes floating point and reference arithmetic. A large residual would trigger investigation of the implementation or reference model. The benchmark exits with an error if the residual exceeds the numerical threshold. Tests also require monotonic convergence for these particular curved fixtures.

## Results

35 automated tests passed. Three consecutive runs generated byte-identical CSV and Markdown outputs. Each run evaluated 40 meshes and 210 lengths. Timings for construction, references, validation and extraction were 0.110, 0.117 and 0.115 s per batch, excluding interpreter startup, report writing and visualization. Median amortized time was about 2.88 ms per fixture. No paid service charges. Local hardware and electricity costs were not measured.

| Check ID | Expected | Observed | Deviation | Outcome |
|---|---|---|---|---|
| E1 · axis extents and landmarks | 160 ideal lengths | 160 matches | Max 0 cm in this run | Pass |
| E2 · all faceted controls | Residual ≤ 10⁻⁷ cm | 210 within threshold | Max 1.332 × 10⁻¹³ cm | Pass |
| E3 · curved convergence | Decreasing absolute error | All 8 curved slice series decreased | See table | Pass |
| E4 · validation | Reject invalid inputs | Tested failures rejected | No unexpected acceptance in tests | Pass |
| E5 · anatomical accuracy | D2 and D4 pending | No human reference | Unknown | Unverified |

Observed ideal-surface errors in cm. Central columns cover eight meshes per N including two boxes. Upper columns cover two spheres per N.

| N | Central MAE | Central max | Upper MAE | Upper max |
|---:|---:|---:|---:|---:|
| 8 | 2.552685 | 5.608764 | 14.84501 | 22.10959 |
| 16 | 0.672086 | 1.410325 | 2.900438 | 4.319801 |
| 32 | 0.169835 | 0.353091 | 0.959990 | 1.429773 |
| 64 | 0.042483 | 0.088305 | 0.126677 | 0.188667 |
| 128 | 0.010622 | 0.022078 | 0.044906 | 0.066881 |

Pooled MAE was 0.311123 cm. The worst signed error was −22.10959 cm (10.53931% absolute) on sphere B at N = 8 above the equator. Both latitude interpolation and polygon chords reduced the perimeter. Central box sections stayed exact. At N = 128 the largest upper-slice error was 0.066881 cm. These figures characterize these fixtures only.

## Interpretation and next trial

The controlled results support extracting one closed perimeter from clean, correctly declared synthetic inputs. A very small residual can coexist with substantial physical error. The in-memory benchmark avoids serialization noise. Separate OBJ/PLY box tests cover import and scaling, without establishing accuracy for arbitrary exporters.

Before measuring people, define neutral posture, alignment landmarks, anatomical section levels, breathing and tape tension. Distinguish Euclidean chords, surface paths and a taut tape bridging concavities. Test arm and torso separation, multiple loops, near-touching surfaces, self-intersections, nonuniform sampling, holes, scan noise and incorrect metadata. The current graph check cannot establish anatomical identity or exclude every geometric crossing. Fixed rounding and library intersection tolerances may merge or split near-coincident edges.

Next, use a calibrated mannequin with independent repeated tape measurements and held-out landmarks. Vary orientation, remeshing and slice elevation one at a time. Establish repeatability and rejection thresholds under D2/D4 before evaluating varied consenting participants under D5. No evidence here establishes human accuracy, garment fit or a universal minimum resolution.
