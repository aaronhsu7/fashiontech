# FashionTech MVP v0.1 · Fitting room

M1 and M2 · Local prototype · 17 December 2026

M1 provides a Next.js client and a FastAPI service with independent lockfiles. M2 displays an editable synthetic adult mannequin. No shopper profile, photos, garment, sizing advice or personalized try-on are involved. [BRD v0.2](BRD.md) and [FRD v0.1](FRD.md) remain the requirements for the broader product.

## Run on the original Mac

Use two VS Code terminals. The project-local environments are installed. If the services are already running, just open the URL. Starting a second copy can cause port conflicts.

**Terminal 1 · API**

```sh
cd ~/Desktop/Personal/JaeProj/fashiontech/src/backend
source .venv/bin/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Wait for startup to finish. [Health](http://127.0.0.1:8000/api/health) should return a ready status. Anny builds its local cache on the first run.

**Terminal 2 · Web**

```sh
cd ~/Desktop/Personal/JaeProj/fashiontech/src/frontend
source .nodeenv/bin/activate
npm run dev
```

Open [the fitting room](http://127.0.0.1:3000). Stop each service with Control+C. Both bind to loopback. Phone-sized layouts can be previewed in desktop browser responsive mode. A separate device cannot access these URLs on the Mac.

For a fresh checkout run [the installer](../setup.sh) with `./setup.sh` from the repository root first. See the [quick start](../README.md#run-the-fitting-room-demo) for prerequisites. The services require neither experimental project nor saved GLBs.

## Try it

1. Start at 183.2 cm. Move **Stature** from 0.50 to 0.25. The new mesh should measure about 156.0 cm. **Reset** restores the baseline. Open **Local adjustments** to inspect the shoulder and upper arm controls.
2. Drag horizontally for full rotation. Scroll or pinch to zoom. Try Front, Side, Back, reset camera, expand, Escape and the ruler. Unit changes affect the readout only.
3. Open **Cross-sections**. At 75% of stature the baseline has three loops and the shorter example has one. These outputs can include limbs. Do not interpret them as clothing measurements.

## Application boundaries

| Path | Responsibility |
| --- | --- |
| [src/backend/app/parameters.py](../src/backend/app/parameters.py) | Pydantic ranges, human-readable labels and defaults |
| [src/backend/app/avatar.py](../src/backend/app/avatar.py) | Native Anny generation, CPU lock, adult default |
| [src/backend/app/geometry.py](../src/backend/app/geometry.py) | Metric mesh checks, bounds, separate contours, glTF rotation and in-memory export |
| [src/backend/app/main.py](../src/backend/app/main.py) | Lifespan and HTTP contract |
| [src/frontend/lib](../src/frontend/lib) | Fetch, abort, debounce, GLB decoding and measurement checks |
| [src/frontend/components](../src/frontend/components) | Controls, camera, matte mesh, shadow and unavailable garment area |
| [src/frontend/app](../src/frontend/app) | Page, typography, help dialog and responsive layout |

The client calls same-origin paths. Next.js rewrites only three paths to port 8000. The backend constructs one generator per service lifespan and retains the default response. A lock serializes CPU work on the shared model. Changed shapes and their GLBs live only in request memory on the server. Nothing in the application imports experiment code.

### API

| Method | Path | Success |
|---|---|---|
| GET | `/api/health` | JSON readiness and version |
| GET | `/api/avatar/parameters` | Nine controls, each with key, group, label, hint, default, min, max and step |
| POST | `/api/avatar/generate` | Binary `model/gltf-binary` with JSON in `X-Avatar-Measurements` and `Cache-Control: private, no-store` |

POST a flat JSON object. An empty object selects the baseline. Omitted keys always use defaults. Values must be finite numbers in range. Unknown keys, numeric strings and booleans are rejected. A 422 or 500 returns a generic detail without input values. Inspect headers without saving a model using:

```sh
curl -sS -D - -o /dev/null -H 'Content-Type: application/json' \
  -d '{"height":0.25}' http://127.0.0.1:3000/api/avatar/generate
```

Metadata contains `unit` (cm), `width`, `height`, `depth` and `sections`. Each section has `percent` and `loops`, an array of perimeters in descending order or null for an invalid cross-section. The compact header couples geometry and dimensions in one response without base64 or a second lookup. Use a different container if future metadata becomes large.

### Geometry and lifecycle

- Source conventions follow [EXP-001](../experiments/001-mesh-measurement/README.md) and [EXP-002](../experiments/002-body-generation/README.md). Native rest geometry is in meters, Z up and −Y forward. Eye and toe directions are checked. The mesh is grounded at Z = 0. Export rotates (x, y, z) to (x, z, −y), giving glTF Y up and +Z forward. No scaling or front-end axis correction is needed.
- Width, depth and height are full axis-aligned extents. Horizontal sections at 75%, 60% and 50% use the original segments for length. Only connectivity uses endpoints rounded to ten decimal places in meters. Open chains, branches, duplicate edges, empty or coplanar slices are withheld. A closed loop is not proof of torso isolation.
- The viewer uses an orthographic camera, bounded zoom and horizontal orbit. It fits the view to the available space, so screen height is not a fixed physical scale. The height marker uses the projected vertical axis. Lighting and soft shadows are illustrative.
- Shape changes wait 190 ms after the latest edit. A revision check and abort signal discard stale loads. A failed request preserves the prior geometry with a warning and retry. The loader's material is released immediately. Replaced or discarded geometry is disposed, and React Three Fiber owns the studio material. Rotation, zoom, measurement units and expansion do not trigger generation.
- No persistent shape store, access logs in the documented launch command, image uploads or third-party rendering services. Keep this prototype local. Real data would require the FRD privacy and deletion decisions.

## Verification

On the M1 Pro, 13 backend cases passed including bounds, local controls, invalid requests, safe errors, topology and GLB round trips. The frontend type check and optimized production build passed. Three Playwright scenarios passed against both the development and production servers. They cover camera controls, request counts, real geometry updates, narrow layout, unit changes, delayed responses and failure recovery. Desktop and mobile screenshots and side and back views were inspected in isolated headless Chromium. This does not establish physical touchscreen or Safari compatibility.

A separate local comparison sent the eight [EXP-002 benchmark](../experiments/002-body-generation/docs/benchmark-report.md) parameter sets through the Next.js proxy. Decoded GLB vertex positions and indexed faces matched the saved experimental GLBs exactly on this machine. Bounds and sorted perimeters matched the saved JSON. These checks establish parity with synthetic geometry only. They support the stale-result rule in AC-04a and interaction subset of F-10. They do not satisfy the personalized likeness or garment requirements.

## Proposed M3 scope for review

The current requirements do not define a numbered M3 deliverable. A practical next step is to resolve D2 and D4 before treating measurements as fit inputs. Define shoulder endpoints, torso paths, posture and circumferences, verify landmarks and exclude arm regions. Compare repeated tape measurements with independent references. Keep numerical fit calculations separate from visualization. Future shopper-specific fitting also requires D5 and the approved facial likeness gate. Garment ingestion, simulation, ranking, accounts and storage remain outside M1–M2.
