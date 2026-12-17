# EXP-002 · Asset and dependency notes

Reviewed 17 December 2026 against installed files and upstream sources. This covers local experimentation. Recheck any distribution or hosted use before release.

## Native generation

- [Anny 0.6.2](https://pypi.org/project/anny/0.6.2/) by NAVER. The installed distribution includes the [Apache 2.0 license](https://github.com/naver/anny/blob/main/LICENSE). [Upstream asset inventory](https://github.com/naver/anny#license) and installed [MPFB2 license](https://github.com/naver/anny/blob/main/src/anny/data/mpfb2/LICENSE.md) identify the MakeHuman-derived artwork as CC0. This selection supports local use and commercial prototyping under the stated terms. Preserve applicable copyright, license, change and notice information when distributing covered materials.
- [Native builder](https://github.com/naver/anny/blob/main/src/anny/models/full_model.py) uses bundled MPFB2 base geometry, targets and rig data with Anny's native processing. The experiment explicitly selects the anny rig, anny topology, default phenotypes, default local changes and no facial actions. The wheel contains additional optional data. Only the native generation route is requested. No MakeHuman app or MPFB application code was integrated.
- [Path handling](https://github.com/naver/anny/blob/main/src/anny/paths.py) includes optional noncommercial conversion downloads. The experiment points at the installed package, sets a project-local cache and blocks that download helper during initialization. No SMPL, SMPL-X, conversion topology, alternative rig or example extra is requested. The observed cache contained three native safetensors files and no noncommercial directory. Do not treat a free installation as permission to use optional assets.
- The virtual environment, generated caches, raw runs and exported bodies stay ignored. The benchmark and exports contain synthetic shapes only.

## Environment

The lockfile records exact package versions and hashes. Direct dependencies include [PyTorch](https://github.com/pytorch/pytorch/blob/main/LICENSE) with bundled third-party licenses, [NumPy](https://github.com/numpy/numpy/blob/main/LICENSE.txt) with BSD and additional component terms, [Trimesh](https://github.com/mikedh/trimesh/blob/main/LICENSE.md) (MIT), [psutil](https://github.com/giampaolo/psutil/blob/master/LICENSE) (BSD-3-Clause), and [pytest](https://github.com/pytest-dev/pytest/blob/main/LICENSE) (MIT). Anny also requires Warp (Apache-2.0 in installed metadata) and RoMa (BSD-3-Clause). Execution uses CPU linear blend skinning.

**Viser discrepancy.** Installed viser 1.1.1 METADATA labels the package MIT. Its bundled license and the [tagged upstream file](https://github.com/viser-project/viser/blob/v1.1.1/LICENSE) contain Apache 2.0. Both permit local experimentation. Keep the bundled text and resolve the mismatch before redistributing the viewer. This is not a full audit of all transitive components.
