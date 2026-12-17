"""Metric geometry. Derived from the EXP-001 and EXP-002 numerical methods."""
import numpy as np
import trimesh

# Native X right, Z up, -Y front -> glTF X right, Y up, +Z front.
TO_GLTF = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])


def closed_lengths(lines: np.ndarray) -> list[float]:
    """Return separate perimeters in cm. Reject ambiguous paths, never bridge gaps."""
    _, indices = np.unique(lines.reshape(-1, 3).round(10), axis=0, return_inverse=True)
    edges = indices.reshape(-1, 2)
    incident = {}
    for i, (a, b) in enumerate(edges):
        if a == b:
            raise ValueError("Collapsed edge")
        incident.setdefault(a, []).append(i)
        incident.setdefault(b, []).append(i)
    if not incident or any(len(pair) != 2 for pair in incident.values()):
        raise ValueError("Open or branching section")

    lengths = np.linalg.norm(lines[:, 1] - lines[:, 0], axis=1)
    remaining = set(range(len(edges)))
    perimeters = []
    while remaining:
        pending = [next(iter(remaining))]
        group = []
        while pending:
            i = pending.pop()
            if i in remaining:
                remaining.remove(i)
                group.append(i)
                for v in edges[i]:
                    pending.extend(incident[v])
        if len(group) < 3:
            raise ValueError("Duplicate section edge")
        perimeters.append(float(lengths[group].sum() * 100))
    return sorted(perimeters, reverse=True)


def measurements(mesh: trimesh.Trimesh) -> dict:
    if (not np.isfinite(mesh.vertices).all() or not mesh.is_volume
            or not mesh.referenced_vertices.all() or not mesh.nondegenerate_faces().all()):
        raise ValueError("Invalid native mesh")
    width, depth, height = mesh.extents
    sections = []
    for percent in (75, 60, 50):
        z = mesh.bounds[0, 2] + height * percent / 100
        try:
            if np.any(np.all(np.abs(mesh.triangles[:, :, 2] - z) < 1e-10, axis=1)):
                raise ValueError("Plane overlaps face")
            lines = trimesh.intersections.mesh_plane(mesh, [0, 0, 1], [0, 0, z])
            loops = closed_lengths(lines)
        except ValueError:
            loops = None
        sections.append({"percent": percent, "loops": loops})
    return {"unit": "cm", "width": float(100 * width), "depth": float(100 * depth),
            "height": float(100 * height), "sections": sections}


def as_glb(mesh: trimesh.Trimesh) -> bytes:
    gltf_mesh = trimesh.Trimesh(mesh.vertices @ TO_GLTF.T, mesh.faces, process=False)
    return gltf_mesh.export(file_type="glb")
