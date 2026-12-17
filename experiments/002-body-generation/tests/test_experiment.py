from types import SimpleNamespace

import numpy as np
import pytest
import trimesh
import viser

from benchmark import CASES
from body_lab.export import export_verified
from body_lab.measurements import MeasurementError, base, components, measure, section
from body_lab.model import Body, CACHE, DEFAULTS, limits, parameters
from viewer import Viewer, reset_camera


@pytest.fixture(scope="session")
def body():
    return Body()


def test_native_only(body):
    assert body.model.faces.device.type == "cpu"
    assert body.model.bone_count == 104
    assert not (CACHE / "noncommercial").exists()
    assert len(body.model.local_change_labels) == 254


@pytest.mark.parametrize("changes", CASES.values(), ids=CASES.keys())
def test_topology_and_determinism(body, changes):
    mesh = body.generate(changes)
    base.validate(mesh)
    assert mesh.vertices.shape == (13718, 3)
    assert np.isfinite(mesh.vertices).all()
    assert mesh.faces.shape == (27420, 3)
    assert np.array_equal(mesh.faces, body.faces)
    assert mesh.bounds[0, 2] == 0
    assert np.array_equal(mesh.vertices, body.generate(changes).vertices)
    dims, cuts = measure(mesh)
    assert 140 < dims["height"] < 230
    assert all(s.loops and all(l.cm and l.cm > 0 for l in s.loops) for s in cuts)


@pytest.mark.parametrize("key", DEFAULTS)
def test_controls(body, key):
    lo, hi = limits(key)
    a, b = [body.generate({key: v}) for v in (lo, hi)]
    assert not np.allclose(a.vertices, b.vertices)
    assert np.isfinite(a.vertices).all() and np.isfinite(b.vertices).all()
    for bad in [lo-.01, hi+.01, np.inf, np.nan, True, "0"]:
        with pytest.raises(ValueError):
            parameters({key: bad})


def test_unknown():
    with pytest.raises(ValueError):
        parameters({"actual_cm": 100})


def test_single_and_multiple(body):
    mesh = body.generate({})
    d, cuts = measure(mesh)
    assert d["height"] == pytest.approx(183.21145, abs=.001)
    assert [len(s.loops) for s in cuts] == [3, 3, 1]
    assert cuts[2].loops[0].cm == pytest.approx(100 * base.section(mesh, cuts[2].z)[0])
    with pytest.raises(MeasurementError, match="multiple"):
        base.section(mesh, cuts[0].z)
    for invalid in [0, 100, -5, np.nan]:
        with pytest.raises(MeasurementError):
            section(mesh, invalid)


def test_two_known_boxes_and_open_chain():
    box = trimesh.creation.box(extents=[.1, .2, .4])
    other = trimesh.creation.box(extents=[.2, .3, .4]).apply_translation([1, 0, 0])
    assert [l.cm for l in section(box+other, 50).loops] == pytest.approx([100, 60])
    loop, = components(np.array([[[0, 0, 0], [1, 0, 0]]]))
    assert loop.cm is None and "open" in loop.error


@pytest.mark.parametrize("extension", ["obj", "glb"])
def test_reload(body, tmp_path, extension):
    mesh = body.generate(CASES["taller"])
    path = tmp_path / f"test.{extension}"
    result = export_verified(mesh, path)
    raw = trimesh.load_scene(path, process=False).to_mesh()
    expected = mesh.extents[[0, 2, 1]] if extension == "glb" else mesh.extents
    np.testing.assert_allclose(raw.extents, expected, atol=1e-6, rtol=0)
    for a, b in zip(measure(mesh)[1], measure(result)[1], strict=True):
        assert [l.cm for l in a.loops] == pytest.approx([l.cm for l in b.loops], abs=.001)


def test_viewer(body):
    server = viser.ViserServer(host="127.0.0.1", port=8099, verbose=False)
    try:
        view = Viewer(body, server)
        assert "183.2" in view.readout.content
        assert len(view.overlays) == 10
        view.sliders["height"].value = .25
        assert view.dirty.wait(2)
        view.wire.value = True
        view.planes.value = False
        view.refresh()
        assert view.surface.wireframe and len(view.overlays) == 5
        assert "156.0" in view.readout.content
        assert np.ptp(view.surface.vertices[:, 2]) == pytest.approx(1.559755)
        view.reset_body()
        assert view.values() == DEFAULTS
        view.lines.value = False
        view.levels[0].value = 65
        view.refresh()
        assert not view.overlays and "65%" in view.readout.content
        client = SimpleNamespace(camera=SimpleNamespace())
        reset_camera(client)
        assert client.camera.up_direction == (0, 0, 1)
    finally:
        server.stop()
