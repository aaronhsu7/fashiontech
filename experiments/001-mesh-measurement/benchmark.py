"""Run from the experiment root. Outputs are disposable, synthetic data only."""
import csv
from math import cos, floor, pi, sin, sqrt
from pathlib import Path
from statistics import mean
from time import perf_counter

import numpy as np

from mesh_lab.measure import dimensions, distance, section
from mesh_lab.shapes import CASES, RESOLUTIONS

OUT = Path("results")


def sphere_reference(r, n, fraction):
    step = 2*pi/n
    lo = floor(np.arcsin(fraction)/step)*step
    hi = lo + step
    t = (fraction - sin(lo))/(sin(hi) - sin(lo))
    radius = r*((1-t)*cos(lo) + t*cos(hi))
    return 2*pi*r*sqrt(1-fraction**2), 2*n*radius*sin(pi/n)


def trial(case, n):
    mesh = case.build(n)
    ideal, perimeter = case.references(n)
    faceted = dict(ideal, circumference=perimeter)
    if case.kind == "sphere":
        ideal["upper"], faceted["upper"] = sphere_reference(case.a, n, .3)
    # Resolve prescribed fiducials to actual vertices before measuring.
    indices = []
    for target in case.landmarks():
        delta = np.linalg.norm(mesh.vertices - target, axis=1)
        if delta.min() > 1e-10:
            raise ValueError("missing landmark")
        indices.append(delta.argmin())
    observed = dimensions(mesh)
    observed["landmark"] = distance(*mesh.vertices[indices])
    observed["circumference"] = section(mesh, 0.)[0]
    if case.kind == "sphere":
        observed["upper"] = section(mesh, .3*case.a)[0]
    for metric, value in observed.items():
        error = value - ideal[metric]
        yield dict(shape=case.kind, size=case.size, n=n, faces=len(mesh.faces),
                   metric=metric, reference_cm=100*ideal[metric],
                   measured_cm=100*value, signed_cm=100*error, absolute_cm=100*abs(error),
                   absolute_pct=100*abs(error)/ideal[metric],
                   tessellation_cm=100*(faceted[metric]-ideal[metric]),
                   residual_cm=100*(value-faceted[metric]))


def report(rows):
    lines = ["# EXP-001 measured errors", "",
             "All lengths in cm. Upper is the sphere slice at z = 0.3r. "
             "Residual compares extraction with the analytical faceted surface.", "",
             "| Shape | Metric | N | Count | MAE | Max absolute | Max absolute % | Max absolute residual |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]

    def summarize(shape, metric, n, group):
        errors = [r["absolute_cm"] for r in group]
        pct = max(r["absolute_pct"] for r in group)
        residual = max(abs(r["residual_cm"]) for r in group)
        lines.append(f"| {shape} | {metric} | {n} | {len(group)} | {mean(errors):.7g} "
                     f"| {max(errors):.7g} | {pct:.7g} | {residual:.4g} |")

    summarize("all", "all", "all", rows)
    for metric in dict.fromkeys(r["metric"] for r in rows):
        group = [r for r in rows if r["metric"] == metric]
        summarize("all", metric, "all", group)
        if metric in ("circumference", "upper"):
            for n in RESOLUTIONS:
                subset = [r for r in group if r["n"] == n]
                summarize("all", metric, n, subset)
                for shape in dict.fromkeys(r["shape"] for r in subset):
                    summarize(shape, metric, n, [r for r in subset if r["shape"] == shape])
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    start = perf_counter()
    rows = [row for case in CASES for n in RESOLUTIONS for row in trial(case, n)]
    print(f"Geometry and extraction including references: {perf_counter()-start:.3f} s")
    OUT.mkdir(exist_ok=True)
    with (OUT/"measurements.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0])
        writer.writeheader()
        writer.writerows(rows)
    (OUT/"report.md").write_text(report(rows))
    print(report(rows))
    if max(abs(r["residual_cm"]) for r in rows) > 1e-7:
        raise SystemExit("faceted reference tolerance exceeded")
