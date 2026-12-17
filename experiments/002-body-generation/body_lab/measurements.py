"""Read EXP-001 as a module without changing that experiment or its import path."""
from dataclasses import dataclass
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np
from trimesh.intersections import mesh_plane

source = Path(__file__).resolve().parents[2] / "001-mesh-measurement/mesh_lab/measure.py"
spec = spec_from_file_location("exp001", source)
base = module_from_spec(spec)
spec.loader.exec_module(base)
MeasurementError = base.MeasurementError
LEVELS = (75, 60, 50)


@dataclass
class Loop:
    segments: np.ndarray
    cm: float | None
    error: str = ""


@dataclass
class Slice:
    percent: float
    z: float
    loops: list[Loop]
    error: str = ""


def components(lines):
    """Group edges by shared endpoints at EXP-001 precision. Never bridge a gap."""
    _, ids = np.unique(np.round(lines.reshape(-1, 3), 10), axis=0, return_inverse=True)
    edges = ids.reshape(-1, 2)
    incident = {}
    for i, edge in enumerate(edges):
        for vertex in edge:
            incident.setdefault(vertex, []).append(i)
    remaining = set(range(len(lines)))
    loops = []
    while remaining:
        todo = [min(remaining)]
        group = []
        while todo:
            i = todo.pop()
            if i not in remaining:
                continue
            remaining.remove(i)
            group.append(i)
            for v in edges[i]:
                todo.extend(incident.pop(v, []))
        segment = lines[group]
        try:
            base._loop(segment)
        except MeasurementError as e:
            loops.append(Loop(segment, None, str(e)))
        else:
            length = np.linalg.norm(segment[:, 1] - segment[:, 0], axis=1).sum()
            loops.append(Loop(segment, float(100 * length)))
    return sorted(loops, key=lambda loop: -(loop.cm or 0))


def section(mesh, percent):
    if not np.isfinite(percent) or not 0 < percent < 100:
        raise MeasurementError("Expected a plane strictly between 0 and 100%")
    z = float(mesh.bounds[0, 2] + mesh.extents[2] * percent / 100)
    if np.any(np.all(np.abs(mesh.triangles[:, :, 2] - z) < 1e-10, axis=1)):
        return Slice(percent, z, [], "plane overlaps a face")
    lines = mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    if not len(lines):
        return Slice(percent, z, [], "no intersection")
    return Slice(percent, z, components(lines))


def measure(mesh, levels=LEVELS):
    dims = base.dimensions(mesh)
    return {k: v * 100 for k, v in dims.items()}, [section(mesh, p) for p in levels]
