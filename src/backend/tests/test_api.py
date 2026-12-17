import io
import json
from unittest.mock import patch

import numpy as np
import pytest
import trimesh
from fastapi.testclient import TestClient

from app.geometry import closed_lengths
from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as http:
        yield http


def avatar(client, parameters):
    response = client.post("/api/avatar/generate", json=parameters)
    assert response.status_code == 200
    assert response.headers["content-type"] == "model/gltf-binary"
    assert "no-store" in response.headers["cache-control"]
    assert response.content[:4] == b"glTF"
    mesh = trimesh.load_scene(io.BytesIO(response.content), file_type="glb", process=False).to_mesh()
    metrics = json.loads(response.headers["X-Avatar-Measurements"])
    assert metrics["unit"] == "cm"
    assert mesh.is_volume and np.isfinite(mesh.vertices).all()
    assert mesh.bounds[0, 1] == pytest.approx(0, abs=1e-6)
    assert mesh.extents * 100 == pytest.approx(
        [metrics["width"], metrics["height"], metrics["depth"]], abs=.0001)
    return mesh, metrics


def test_contract(client):
    assert client.get("/api/health").json()["status"] == "ready"
    params = client.get("/api/avatar/parameters").json()["parameters"]
    assert len(params) == len({p["key"] for p in params}) == 9
    for p in params:
        assert p["min"] <= p["default"] <= p["max"]
        for value in (p["min"], p["max"]):
            avatar(client, {p["key"]: value})


def test_default_matches_exp002(client):
    mesh, data = avatar(client, {})
    assert (len(mesh.vertices), len(mesh.faces)) == (13718, 27420)
    assert mesh.bounds[1, 2] == pytest.approx(.37816, abs=.0001)  # +Z front
    assert [data[k] for k in ("width", "height", "depth")] == pytest.approx(
        [117.07275, 183.21145, 47.98683], abs=.001)
    assert [s["percent"] for s in data["sections"]] == [75, 60, 50]
    assert [len(s["loops"]) for s in data["sections"]] == [3, 3, 1]
    assert data["sections"][0]["loops"] == pytest.approx([97.542, 34.716, 34.716], abs=.001)


def test_update_and_default_reuse(client):
    generator = app.state.generator
    a, _ = avatar(client, {})
    b, data = avatar(client, {"height": .25})
    assert generator is app.state.generator
    assert np.array_equal(a.faces, b.faces)
    assert not np.allclose(a.vertices, b.vertices)
    assert data["height"] == pytest.approx(155.97552, abs=.001)
    assert len(data["sections"][0]["loops"]) == 1
    assert np.array_equal(a.vertices, avatar(client, {})[0].vertices)


@pytest.mark.parametrize("body", [{"age": .66}, {"weight": 1.01}, {"height": "0.5"},
                                  {"measure-shoulder-dist-incr": -1.1}, {"gender": True},
                                  {"private_input": 123.456}, [], None])
def test_validation(client, body):
    r = client.post("/api/avatar/generate", json=body)
    assert r.status_code == 422 and "private_input" not in r.text and "123.456" not in r.text


def test_safe_error(client, caplog):
    with patch.object(app.state.generator, "generate", side_effect=ValueError("sensitive")):
        r = client.post("/api/avatar/generate", json={})
        assert r.status_code == 500 and "sensitive" not in r.text + caplog.text


def test_invalid_sections():
    with pytest.raises(ValueError):
        closed_lengths(np.array([[[0, 0, 0], [1, 0, 0]]]))
