"""Deterministic fixtures. Compare clean cache construction separately with --cold."""
import argparse
import gc
import json
import resource
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np
import psutil

from body_lab.export import export_verified
from body_lab.measurements import measure
from body_lab.model import Body, ROOT, parameters

CASES = {
    "baseline": {},
    "shorter": {"height": .25},
    "taller": {"height": .75},
    "lighter": {"weight": .25},
    "fuller": {"weight": .75},
    "muscular": {"muscle": .85},
    "proportions": {"proportions": .8},
    "mixed": {"height": .35, "weight": .7, "muscle": .65, "gender": .8,
              "measure-shoulder-dist-incr": .2},
}
OUT = ROOT / "results"
PROCESS = psutil.Process()


def rss():
    return PROCESS.memory_info().rss / 2**20


def stats(values):
    return dict(zip(("median", "p95"), np.percentile(values, [50, 95]).tolist()))


def run_case(body, name, changes, repeats):
    p = parameters(changes)
    generation, extraction, total = [], [], []
    for i in range(repeats):
        # Alternate a reset and target so each timed evaluation has a different input.
        body.generate({"height": .51})
        start = perf_counter()
        mesh = body.generate(p)
        middle = perf_counter()
        dims, slices = measure(mesh)
        end = perf_counter()
        generation.append(1000*(middle-start))
        extraction.append(1000*(end-middle))
        total.append(1000*(end-start))
    if any(s.error or any(l.cm is None for l in s.loops) for s in slices):
        raise ValueError(f"Inspect invalid contours in {name}")
    exports = {}
    for fmt in ("glb", "obj"):
        path = OUT / f"{name}.{fmt}"
        loaded = export_verified(mesh, path)
        _, check = measure(loaded)
        delta = []
        for a, b in zip(slices, check, strict=True):
            for x, y in zip(a.loops, b.loops, strict=True):
                delta.append(abs(x.cm-y.cm))
        exports[fmt] = dict(bytes=path.stat().st_size,
                            max_extent_error_cm=float(100*abs(mesh.extents-loaded.extents).max()),
                            max_loop_error_cm=max(delta))
    return dict(parameters=p, dimensions_cm=dims, bounds_cm=(mesh.bounds*100).tolist(),
                vertices=len(mesh.vertices), faces=len(mesh.faces),
                loops_cm={s.percent: [l.cm for l in s.loops] for s in slices},
                generation_ms=stats(generation), measurement_ms=stats(extraction),
                update_ms=stats(total), rss_mib=rss(), exports=exports)


def main(cold, repeats):
    OUT.mkdir(exist_ok=True)
    data = dict(repeats=repeats, rss_before_mib=rss())
    if cold:
        with TemporaryDirectory(dir=OUT) as cache:
            start = perf_counter()
            first = Body(cache)
            data["clean_init_s"] = perf_counter()-start
            del first
            gc.collect()
    start = perf_counter()
    body = Body()
    data["init_s"] = perf_counter()-start
    data["rss_initialized_mib"] = rss()
    for _ in range(3):
        measure(body.generate({}))
    results = {}
    for name, changes in CASES.items():
        results[name] = run_case(body, name, changes, repeats)
        print(name, results[name]["dimensions_cm"], flush=True)
    data["cases"] = results
    # macOS getrusage reports bytes.
    data["mac_peak_mib"] = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 2**20
    (OUT / "benchmark.json").write_text(json.dumps(data, indent=2, allow_nan=False)+"\n")
    print({k:v for k,v in data.items() if k != "cases"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cold", action="store_true")
    parser.add_argument("--repeats", type=int, default=20)
    args = parser.parse_args()
    main(args.cold, args.repeats)
