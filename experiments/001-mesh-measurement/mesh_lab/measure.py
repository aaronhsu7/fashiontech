"""All coordinates and returned lengths are meters. Right-handed, +Z up."""
from pathlib import Path

import numpy as np
import trimesh as tm


class MeasurementError(ValueError):
    """Input cannot support an unambiguous measurement."""


def validate(mesh):
    if not isinstance(mesh, tm.Trimesh) or mesh.is_empty:
        raise MeasurementError("expected nonempty triangle mesh")
    if not np.isfinite(mesh.vertices).all():
        raise MeasurementError("invalid vertices")
    if mesh.faces.min() < 0 or mesh.faces.max() >= len(mesh.vertices):
        raise MeasurementError("invalid indices")
    if not mesh.referenced_vertices.all() or not mesh.nondegenerate_faces().all():
        raise MeasurementError("unused vertices or degenerate triangles")
    if not mesh.is_watertight:
        raise MeasurementError("open or nonmanifold mesh")
    if not mesh.is_winding_consistent or not mesh.is_volume:
        raise MeasurementError("invalid winding or inward orientation")
    if mesh.units != "m":
        raise MeasurementError("explicit meter units required")
    if mesh.metadata.get("up") != "+Z" or mesh.metadata.get("front") != "-Y":
        raise MeasurementError("expected orientation +Z up, -Y front")


def load_mesh(path, *, units=None, up=None, front=None):
    """Load one indexed OBJ/PLY without automatic topology repairs."""
    if units not in ("m", "cm", "mm"):
        raise MeasurementError("explicit units required: m, cm or mm")
    if (up, front) != ("+Z", "-Y"):
        raise MeasurementError("expected orientation +Z up, -Y front")
    if Path(path).suffix.lower() not in (".obj", ".ply"):
        raise MeasurementError("expected OBJ or PLY")
    mesh = tm.load(path, process=False)
    if not isinstance(mesh, tm.Trimesh):
        raise MeasurementError("expected a single mesh")
    mesh.apply_scale({"m": 1, "cm": 0.01, "mm": 0.001}[units])
    mesh.units = "m"
    mesh.metadata.update(up=up, front=front)
    validate(mesh)
    return mesh


def dimensions(mesh):
    validate(mesh)
    return dict(zip(("width", "depth", "height"), map(float, mesh.extents)))


def distance(a, b):
    points = np.asarray([a, b], dtype=float)
    if points.shape != (2, 3) or not np.isfinite(points).all():
        raise MeasurementError("expected two finite XYZ landmarks")
    return float(np.linalg.norm(points[1] - points[0]))


def _loop(segments):
    # Quantize only for connectivity. Keep original endpoints for lengths.
    vertices, ids = np.unique(np.round(segments.reshape(-1, 3), 10),
                              axis=0, return_inverse=True)
    edges = ids.reshape(-1, 2)
    neighbors = [set() for _ in vertices]
    for a, b in edges:
        if a == b or b in neighbors[a]:
            raise MeasurementError("collapsed or duplicate section edge")
        neighbors[a].add(b)
        neighbors[b].add(a)
    if any(len(adj) != 2 for adj in neighbors):
        raise MeasurementError("open or branching contour")
    seen = set()
    current = 0
    while current not in seen:
        seen.add(current)
        current = next((v for v in neighbors[current] if v not in seen), current)
    if len(seen) != len(vertices):
        raise MeasurementError("multiple disconnected contours")


def section(mesh, z):
    """Return perimeter and unordered line segments at world height z."""
    validate(mesh)
    if isinstance(z, bool) or not isinstance(z, (int, float, np.integer, np.floating)):
        raise MeasurementError("invalid plane")
    if not np.isfinite(z) or not mesh.bounds[0, 2] < z < mesh.bounds[1, 2]:
        raise MeasurementError("plane must be strictly inside vertical bounds")
    if np.any(np.all(np.abs(mesh.triangles[:, :, 2] - z) < 1e-10, axis=1)):
        raise MeasurementError("plane overlaps a horizontal face")
    segments = tm.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
    if not len(segments):
        raise MeasurementError("plane misses surface")
    _loop(segments)
    lengths = np.linalg.norm(segments[:, 1] - segments[:, 0], axis=1)
    return float(lengths.sum()), segments
