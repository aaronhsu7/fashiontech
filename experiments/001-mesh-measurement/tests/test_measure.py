import math

import numpy as np
import pytest
import trimesh as tm

from benchmark import trial
from mesh_lab.measure import (MeasurementError, _loop, dimensions, distance,
                              load_mesh, section, validate)
from mesh_lab.shapes import CASES, RESOLUTIONS, ellipse_perimeter


@pytest.mark.parametrize("case", CASES, ids=lambda c: c.kind+c.size)
def test_resolution(case):
    previous = {}
    for n in RESOLUTIONS:
        for row in trial(case, n):
            assert abs(row["residual_cm"]) <= 1e-7
            assert row["signed_cm"] == pytest.approx(
                row["tessellation_cm"] + row["residual_cm"], abs=1e-10)
            key = row["metric"]
            if key in ("circumference", "upper") and case.kind != "box":
                assert row["signed_cm"] < 0
                assert row["absolute_cm"] < previous.get(key, math.inf)
                previous[key] = row["absolute_cm"]
            else:
                assert row["absolute_cm"] < 1e-7


def test_ellipse_reference():
    assert ellipse_perimeter(.2, .2) == pytest.approx(.4*math.pi, abs=1e-13)
    for a, b in [(.2, .14), (.36, .09)]:
        assert abs(ellipse_perimeter(a, b)-ellipse_perimeter(a, b, 128)) < 1e-13


@pytest.mark.parametrize("unit,scale", [("m", 1), ("cm", 100), ("mm", 1000)])
@pytest.mark.parametrize("suffix", ["obj", "ply"])
def test_load(tmp_path, unit, scale, suffix):
    path = tmp_path/f"box.{suffix}"
    tm.creation.box(extents=np.array([.4, .3, 1.8])*scale).export(path)
    mesh = load_mesh(path, units=unit, up="+Z", front="-Y")
    assert dimensions(mesh) == pytest.approx(dict(width=.4, depth=.3, height=1.8))
    assert section(mesh, .42)[0] == pytest.approx(1.4)


@pytest.mark.parametrize("units,up,front", [(None, "+Z", "-Y"), ("in", "+Z", "-Y"),
                                             ("m", "+Y", "-Z"), ("m", "+Z", "+Y")])
def test_metadata(units, up, front):
    with pytest.raises(MeasurementError):
        load_mesh("unused.obj", units=units, up=up, front=front)


def test_invalid_mesh():
    with pytest.raises(MeasurementError):
        validate(tm.Trimesh())
    box = tm.creation.box()
    box.invert()
    with pytest.raises(MeasurementError, match="orientation"):
        validate(box)
    box.vertices[0] = np.nan
    with pytest.raises(MeasurementError, match="vertices"):
        validate(box)
    box = tm.creation.box()
    box.update_faces(np.arange(11))
    with pytest.raises(MeasurementError, match="open"):
        section(box, 0)


@pytest.mark.parametrize("z", [-2, -.5, .5, 1, np.nan, np.inf, None, [0], "0"])
def test_bad_plane(z):
    with pytest.raises(MeasurementError, match="plane"):
        section(declare(tm.creation.box()), z)


def test_disconnected():
    box = tm.creation.box()
    with pytest.raises(MeasurementError, match="multiple"):
        section(declare(box + box.copy().apply_translation([2, 0, 0])), 0)
    with pytest.raises(MeasurementError, match="misses"):
        section(declare(box + box.copy().apply_translation([0, 0, 2])), 1)


def test_open_section():
    with pytest.raises(MeasurementError, match="open"):
        _loop(np.array([[[0, 0, 0], [1, 0, 0]], [[1, 0, 0], [1, 1, 0]]]))


def test_landmarks():
    assert distance([1, 2, 3], [3, 5, 9]) == 7
    with pytest.raises(MeasurementError):
        distance([0, 0, 0], [1, 2, np.inf])


def test_translated_and_rotated():
    mesh = declare(tm.creation.box(extents=[.3, .4, 1.2]))
    mesh.apply_transform(tm.transformations.rotation_matrix(.6, [0, 0, 1]))
    mesh.apply_translation([1., 3., 4.])
    assert section(mesh, 4.13)[0] == pytest.approx(1.4)
    assert dimensions(mesh)["width"] > .3


def declare(mesh):
    mesh.units = "m"
    mesh.metadata.update(up="+Z", front="-Y")
    return mesh


def test_direct_input_requires_frame():
    mesh = tm.creation.box()
    with pytest.raises(MeasurementError, match="units"):
        dimensions(mesh)
    mesh.units = "m"
    with pytest.raises(MeasurementError, match="orientation"):
        dimensions(mesh)


def test_visualization():
    from xml.etree import ElementTree
    from visualize import draw

    paths = ElementTree.fromstring(draw()).findall(".//{*}path")
    assert len(paths) == 12
    assert all(p.get("d").startswith("M") for p in paths)
