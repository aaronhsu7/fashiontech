# EXP-002 · Parametric human body generation

17 December 2026 · Codex · CPU generation and geometry verified, visual review pending

**Question.** Can native Anny generate reusable, editable adult mannequin meshes locally with stable topology and measurable sections? **Hypothesis.** Eight distinct parameter sets will generate finite, repeatable meshes with identical connectivity and survive a metric export round trip. Responsiveness and anatomical acceptance thresholds remain open.

Supports [BRD](../../docs/BRD.md) BR-02/03, BL-01/03/04/06/07/08 and [FRD](../../docs/FRD.md) F-02/04/10/11, D2 and D4. This is a geometry precursor to AC-04a, AC-10a and AC-11a. It does not verify shopper likeness, garment fitting or cross-size behavior. See [R-001](../../docs/research/001-body-generation.md) and [EXP-001](../001-mesh-measurement/README.md).

## Open the viewer in VS Code

On the original Mac, choose **Terminal → New Terminal** and paste these two lines. The environment is already installed.

```sh
cd ~/Desktop/Personal/JaeProj/fashiontech/experiments/002-body-generation
.venv/bin/python viewer.py
```

Open the HTTP link printed in the terminal, normally [127.0.0.1:8080](http://127.0.0.1:8080). If that port is busy, use the port Viser prints. Leave the terminal running. Stop with **Control+C**. Only start one copy. Use a WebGL-capable desktop browser. A fresh Anny cache takes time to build before the URL appears.

1. Drag the surface to orbit, scroll to zoom, and use **Reset camera** to restore the front view. Toggle **Wireframe**, **Planes** and **Contours** independently.
2. Change **Body fullness** from 0.50 to 0.75. Compare the dimensions in centimeters with the normalized slider. Expand **Local offsets** for three regional controls. **Reset body** restores the nine shape values while retaining camera and section settings.
3. Expand **Sections · % of height**. Move A, B or C to explore different elevations. Each slash separates distinct loops in decreasing perimeter order. Each plane has its own main color. Secondary loops use contrasting colors. Invalid chains show an error instead of a perimeter. Neither color nor rank identifies a body part.
4. Select **Export GLB** or **Export OBJ**. Check the verification message and open the local `exports/` directory. Each export has a matching JSON parameter snapshot. GLB uses meters, +Y up and +Z front. OBJ uses meters, +Z up and −Y front. Set those units manually in OBJ importers. Both are static surfaces with no skeleton, viewer overlays or personalized textures.

The server binds to IPv4 loopback. Local tabs share the controls. Do not enable Viser sharing or supply personal data.

## Install or reproduce

Run in this directory with the neighboring EXP-001 source present. This Mac has uv inside EXP-001's tool environment. Only its executable is reused. Python dependencies are isolated in EXP-002's own virtual environment.

```sh
UV=../001-mesh-measurement/.venv-tools/bin/uv
"$UV" sync --locked --python 3.12
"$UV" run --locked pytest -q
"$UV" run --locked python benchmark.py --cold
"$UV" run --locked python benchmark_viewer.py
"$UV" run --locked python viewer.py
```

On another machine with uv on PATH use `UV=uv`. If uv is unavailable, use `python3.12 -m venv .venv-tools`, then `.venv-tools/bin/python -m pip install uv==0.13.17` and `UV=.venv-tools/bin/uv`. The first sync downloads packages. The native generator uses bundled data. No separate body download, credentials or cloud account. Allow roughly 1.1 GiB for the generated cache in addition to the environment, plus another 1.1 GiB temporarily with `--cold`.

## Setup and method

- MacBook Pro, M1 Pro, 10 CPU cores, 16 GiB unified memory, macOS 15.7.9 arm64. Python 3.12.10, uv 0.13.17, Anny 0.6.2, PyTorch 2.16.0, NumPy 2.5.5, Trimesh 5.2.5, Viser 1.1.1, psutil 7.2.2, pytest 9.2.0. See [licensing](docs/licensing.md) and [locked packages](uv.lock).
- [Body generation](body_lab/model.py) uses float32 CPU inference with four PyTorch threads, one sample, neutral identity joint transformations and native rest vertices. The adult baseline overrides the age default. All fixtures are synthetic. No random sampling or training.
- Anny converts source decimeters to meters and Z-up internally. Eye and toe positions check the −Y front convention. Translate the minimum Z to zero without rescaling. Preserve X and Y. X spans width, Y depth, Z height. [Measurements](body_lab/measurements.py) convert lengths to cm only for reporting. Overall width includes the arms and depth includes all extremities.
- Load the existing EXP-001 validator, dimension function and single-loop graph check read-only. After validation, intersect triangles at 75%, 60% and 50% of height above the minimum Z. Use EXP-001's 10-decimal meter endpoint rounding for connectivity, split by component and sum original segment lengths only on closed nonbranching loops. Reject boundary planes, identify coplanar faces and empty slices, and withhold invalid loop lengths. No automatic mesh repair.
- [Export](body_lab/export.py) uses (x, z, −y) for GLB. Invert the rotation on reload, check validity, face order and maximum coordinate error of 0.000001 m. Tests also check section differences within 0.001 cm on the taller fixture. Both thresholds are software regression criteria only.

## Results

| Check | Expected | Observed | Deviation | Outcome |
|---|---|---|---|---|
| Geometry | Stable native triangles | 8/8 at 13,718 vertices and 27,420 faces | No changed indices | Pass |
| Repeatability | Identical repeated vertices | 8/8 same-process repeats | Zero observed | Pass |
| Export | Preserve coordinates | 16/16 reloads | Largest extent drift below 0.000006 cm | Pass |
| Viewer | Slider changes reach server scene | HTTP 200, updated mesh and labels | Browser paint unmeasured | Server pass |
| Anatomical accuracy | Independent validation required | No physical reference | Unknown | Unverified |

[Benchmark report](docs/benchmark-report.md) · [Parameter reference](docs/parameters.md) · [Local raw results](results/benchmark.json) · [Server benchmark](results/viewer.json)

## Interpretation

CPU-based exploration is viable on this Mac. A fixed fraction of height can cross different surfaces as shape changes. Before fitting measured inputs, establish landmark placement, region masks and pose conventions. Compare against independent repeated measurements on a calibrated mannequin. Check for self-intersection and test coverage across body proportions. The experiment cannot establish real anatomy, physical ease, acceptable product latency or garment fit. Any future human data collection still depends on D5.
