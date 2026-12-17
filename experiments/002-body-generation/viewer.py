"""Local EXP-002 viewer. A single worker coalesces rapid slider changes."""
import json
import traceback
from datetime import datetime
from queue import SimpleQueue
from threading import Event
from time import perf_counter

import numpy as np
import viser

from body_lab.export import export_verified
from body_lab.measurements import LEVELS, measure
from body_lab.model import DEFAULTS, LABELS, LOCAL, ROOT, Body, limits

COLORS = [(18, 115, 178), (200, 81, 10), (131, 62, 165)]
POSITION = (0., -2.95, 1.05)
TARGET = (0., 0., .93)


def reset_camera(client):
    client.camera.position = POSITION
    client.camera.up_direction = (0., 0., 1.)
    client.camera.look_at = TARGET
    client.camera.fov = np.deg2rad(49.)


class Viewer:
    def __init__(self, body, server):
        self.body, self.server = body, server
        self.dirty = Event()
        self.pending = SimpleQueue()
        self.overlays = []
        server.scene.set_up_direction("+z")
        server.initial_camera.position = POSITION
        server.initial_camera.look_at = TARGET
        server.initial_camera.fov = np.deg2rad(49.)
        ui = server.gui
        ui.add_markdown("**EXP-002 · Adult mannequin**  \nDrag to orbit · Scroll to zoom")
        self.readout = ui.add_markdown("Preparing measurements…")
        self.sliders = {}
        for title, controls in [("Body · normalized", LABELS), ("Local offsets", LOCAL)]:
            with ui.add_folder(title, expand_by_default=controls is LABELS):
                for k, label in controls.items():
                    self.sliders[k] = ui.add_slider(label, *limits(k), .01, DEFAULTS[k], hint=k)
        ui.add_button("Reset body").on_click(lambda _: self.reset_body())
        ui.add_button("Reset camera").on_click(lambda e: reset_camera(e.client))
        self.wire = ui.add_checkbox("Wireframe", False)
        self.planes = ui.add_checkbox("Planes", True)
        self.lines = ui.add_checkbox("Contours", True)
        with ui.add_folder("Sections · % of height", expand_by_default=False):
            self.levels = [ui.add_slider(letter, 1, 99, 1, p)
                           for letter, p in zip("ABC", LEVELS)]
        for control in [*self.sliders.values(), *self.levels, self.wire, self.planes, self.lines]:
            control.on_update(lambda _: self.dirty.set())
        for fmt in ("glb", "obj"):
            ui.add_button(f"Export {fmt.upper()}").on_click(lambda _, f=fmt: self.request_export(f))
        self.status = ui.add_markdown("Exports stay on this Mac.")
        self.surface = None
        self.refresh()

    def values(self):
        return {k: s.value for k, s in self.sliders.items()}

    def request_export(self, fmt):
        self.pending.put((fmt, self.values()))
        self.dirty.set()

    def reset_body(self):
        for k, slider in self.sliders.items():
            slider.value = DEFAULTS[k]
        self.dirty.set()

    def refresh(self):
        start = perf_counter()
        mesh = self.body.generate(self.values())
        dims, slices = measure(mesh, [s.value for s in self.levels])
        scene = self.server.scene
        text = ["**Bounding box · cm**", " · ".join(
            f"{k.title()} {dims[k]:.1f}" for k in ("height", "width", "depth")),
            "**Closed loops · cm** (longest first)"]
        with self.server.atomic():
            if self.surface is None:
                self.surface = scene.add_mesh_simple("/body", mesh.vertices.astype("f4"),
                    mesh.faces.astype("uint32"), color=(184, 188, 192), material="standard")
            self.surface.vertices = mesh.vertices.astype("f4")
            self.surface.wireframe = self.wire.value
            for handle in self.overlays:
                handle.remove()
            self.overlays.clear()
            for letter, cut, color in zip("ABC", slices, COLORS):
                if self.planes.value:
                    (x, y, _), (u, v, _) = mesh.bounds
                    z = cut.z
                    corners = np.array([[x,y,z],[u,y,z],[u,v,z],[x,v,z]], dtype="f4")
                    self.overlays.append(scene.add_mesh_simple(f"/plane{letter}", corners,
                        np.array([[0,1,2],[0,2,3]], dtype="uint32"), color=color,
                        opacity=.17, side="double", cast_shadow=False))
                labels = []
                for i, loop in enumerate(cut.loops):
                    labels.append(f"{loop.cm:.2f}" if loop.cm is not None else loop.error)
                    if self.lines.value:
                        tint = color if i == 0 else [(11,149,124), (182,54,104)][i % 2]
                        self.overlays.append(scene.add_line_segments(f"/cut{letter}_{i}",
                            loop.segments.astype("f4"), tint if loop.cm else (255,0,0),
                            thickness=4, thickness_units="screen"))
                text.append(f"{letter} · {cut.percent}% — " + (cut.error or " / ".join(labels)))
            self.readout.content = "  \n".join(text)
        return 1000*(perf_counter()-start)

    def run(self):
        while self.dirty.wait():
            self.dirty.clear()
            try:
                self.refresh()
                while not self.pending.empty():
                    fmt, p = self.pending.get()
                    stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
                    path = ROOT / "exports" / f"adult-{stamp}.{fmt}"
                    export_verified(self.body.generate(p), path)
                    path.with_suffix(".json").write_text(json.dumps(p, indent=2))
                    self.status.content = f"Verified **exports/{path.name}**"
            except Exception as exc:
                traceback.print_exc()
                self.status.content = f"Update failed. Previous view may be stale. {exc}"


if __name__ == "__main__":
    print("Preparing native Anny on CPU. The first cache build can take a minute.", flush=True)
    body = Body()
    server = viser.ViserServer(host="127.0.0.1", port=8080, label="EXP-002")
    try:
        Viewer(body, server).run()
    except KeyboardInterrupt:
        pass
    finally:
        server.stop()
