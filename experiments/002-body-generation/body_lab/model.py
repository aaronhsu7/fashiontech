"""Pinned native Anny path. No model selection or user-supplied weights."""
from pathlib import Path
from unittest.mock import patch

import anny
import anny.paths
import numpy as np
import torch
import trimesh

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / ".cache/anny"
LABELS = {
    "height": "Stature",
    "weight": "Body fullness",
    "muscle": "Muscularity",
    "proportions": "Proportions",
    "gender": "Morphology blend",
    "age": "Adult age blend",
}
LOCAL = {
    "measure-shoulder-dist-incr": "Shoulder spacing",
    "measure-upperarm-length-incr": "Upper arm length",
    "measure-upperarm-circ-incr": "Upper arm fullness",
}
DEFAULTS = {**dict.fromkeys(LABELS, .5), "age": .75, **dict.fromkeys(LOCAL, 0.)}


def limits(key):
    if key == "age":
        return .67, 1.
    return (-1., 1.) if key in LOCAL else (0., 1.)


def parameters(changes):
    if changes.keys() - DEFAULTS.keys():
        raise ValueError("Unsupported control")
    for k, v in changes.items():
        lo, hi = limits(k)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not lo <= v <= hi:
            raise ValueError(f"{k} must be between {lo} and {hi}")
    return DEFAULTS | changes


class Body:
    def __init__(self, cache=CACHE):
        torch.set_num_threads(4)
        anny.paths.set_anny_root_dir(Path(anny.__file__).resolve().parent)
        anny.paths.set_anny_cache_path(cache)
        with patch.object(anny.paths, "download_noncommercial_data",
                          side_effect=RuntimeError("Restricted assets disabled")):
            self.model = anny.Anny(rig="anny", topology="anny", local_changes="default",
                                   phenotypes="default", facial_actions="none",
                                   skinning_method="lbs").cpu().float().eval()
        if (set(self.model.phenotype_labels) != LABELS.keys()
                or LOCAL.keys() - set(self.model.local_change_labels)):
            raise RuntimeError("Unexpected Anny controls")
        self.pose = torch.eye(4)[None, None].repeat(1, self.model.bone_count, 1, 1)
        self.faces = self.model.faces.numpy().copy()

    @torch.inference_mode()
    def generate(self, changes):
        p = parameters(changes)
        output = self.model(pose_parameters=self.pose,
                            phenotype_kwargs={k: p[k] for k in LABELS},
                            local_changes_kwargs={k: p[k] for k in LOCAL})
        heads = output["rest_bone_heads"][0]
        index = self.model.bone_labels.index
        for front, back in [("eye.L", "head"), ("toe1-1.L", "foot.L")]:
            if not heads[index(front), 1] < heads[index(back), 1]:
                raise ValueError("Unexpected orientation")
        vertices = output["rest_vertices"][0].numpy().astype(float)
        if not np.isfinite(vertices).all():
            raise ValueError("Nonfinite Anny geometry")
        vertices[:, 2] -= vertices[:, 2].min()
        mesh = trimesh.Trimesh(vertices, self.faces.copy(), process=False)
        mesh.units = "m"
        mesh.metadata.update(up="+Z", front="-Y")
        return mesh
