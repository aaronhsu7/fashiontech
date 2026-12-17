"""Generate the adult Anny rest mesh in memory. Never persist a submitted shape."""
from pathlib import Path
from threading import Lock
from unittest.mock import patch

import anny
import anny.paths
import numpy as np
import torch
import trimesh

from .geometry import as_glb, measurements
from .parameters import Shape

CACHE = Path(__file__).resolve().parents[1] / ".cache" / "anny"


class AvatarGenerator:
    def __init__(self):
        torch.set_num_threads(4)
        anny.paths.set_anny_root_dir(Path(anny.__file__).resolve().parent)
        anny.paths.set_anny_cache_path(CACHE)
        # Pin the native path and fail closed on optional conversion downloads.
        with patch.object(anny.paths, "download_noncommercial_data",
                          side_effect=RuntimeError("Noncommercial assets disabled")):
            self.model = anny.Anny(rig="anny", topology="anny", local_changes="default",
                                   phenotypes="default", facial_actions="none",
                                   skinning_method="lbs").cpu().float().eval()
        self.lock = Lock()
        self.pose = torch.eye(4)[None, None].repeat(1, self.model.bone_count, 1, 1)
        self.faces = self.model.faces.numpy().copy()
        controls = Shape.controls()
        self.local = {p["key"] for p in controls if p["group"] == "local"}
        if (self.local - set(self.model.local_change_labels) or
                set(self.model.phenotype_labels) != {p["key"] for p in controls} - self.local):
            raise RuntimeError("Anny controls do not match the pinned profile")
        self.baseline = Shape()
        self.default_result = self._build(self.baseline)

    def generate(self, shape: Shape) -> tuple[bytes, dict]:
        if shape == self.baseline:
            return self.default_result
        with self.lock:
            return self._build(shape)

    @torch.inference_mode()
    def _build(self, shape: Shape) -> tuple[bytes, dict]:
        values = shape.model_dump(by_alias=True)
        local = {k: values.pop(k) for k in self.local}
        output = self.model(pose_parameters=self.pose, phenotype_kwargs=values,
                            local_changes_kwargs=local)
        heads = output["rest_bone_heads"][0]
        index = self.model.bone_labels.index
        for front, back in [("eye.L", "head"), ("toe1-1.L", "foot.L")]:
            if not heads[index(front), 1] < heads[index(back), 1]:
                raise ValueError("Unexpected orientation")
        vertices = output["rest_vertices"][0].numpy().astype(np.float64)
        if vertices.shape != (13718, 3) or self.faces.shape != (27420, 3):
            raise ValueError("Unexpected native topology")
        vertices[:, 2] -= vertices[:, 2].min()
        mesh = trimesh.Trimesh(vertices, self.faces.copy(), process=False)
        metrics = measurements(mesh)
        return as_glb(mesh), metrics
