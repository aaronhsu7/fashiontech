"""Static mesh only. Use a proper rotation for glTF and invert after import."""
from pathlib import Path

import numpy as np
import trimesh

from .measurements import base

TO_GLTF = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]])


def export_verified(mesh, path):
    path = Path(path)
    if path.suffix not in (".obj", ".glb"):
        raise ValueError("Use .glb or .obj")
    base.validate(mesh)
    path.parent.mkdir(exist_ok=True, parents=True)
    glb = path.suffix == ".glb"
    positions = mesh.vertices @ TO_GLTF.T if glb else mesh.vertices
    copy = trimesh.Trimesh(positions, mesh.faces, process=False)
    copy.export(path)
    loaded = trimesh.load_scene(path, process=False).to_mesh()
    if glb:
        loaded.vertices = loaded.vertices @ TO_GLTF
    loaded.units = "m"
    loaded.metadata.update(up="+Z", front="-Y")
    base.validate(loaded)
    if not np.array_equal(loaded.faces, mesh.faces):
        raise ValueError("Face order changed on reload")
    if not np.allclose(loaded.vertices, mesh.vertices, rtol=0, atol=1e-6):
        raise ValueError("Vertex drift over one micrometer")
    return loaded
