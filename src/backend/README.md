# FashionTech API

Run these commands from the repository root on macOS. Use Python 3.12. On this Mac the local uv bootstrap and environment already exist, so the launch command alone is sufficient after changing directories.

```sh
cd src/backend
python3.12 -m venv .venv-tools
.venv-tools/bin/python -m pip install uv==0.13.17
.venv-tools/bin/uv sync --locked --python 3.12
.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

If uv is already on PATH, use `uv sync --locked --python 3.12` instead of the three bootstrap and sync commands. Stop with Control+C. To run tests from this directory:

```sh
.venv/bin/python -m pytest -q
```

- [Readiness](http://127.0.0.1:8000/api/health) and [interactive API schema](http://127.0.0.1:8000/docs)
- [Endpoints, usage and browser setup](../../docs/MVP-v0.1.md)

Use one worker. Additional workers would each load a copy of Anny. Allow time and about 1.1 GiB of disk for the first native cache in `.cache/anny` in addition to the virtual environment. Run one initial startup before running tests in parallel. This directory holds derived model data, never generated user avatars. No extra assets or NVIDIA GPU are needed on the tested Mac. The service uses native Anny 0.6.2 with four CPU threads, PyTorch, NumPy, Trimesh, Pydantic and FastAPI. Exact versions are in `uv.lock`.

Only the native Anny rig and topology are enabled. No SMPL conversion assets or facial actions are requested. The optional noncommercial downloader is blocked during model construction. Review [NAVER's license inventory](https://github.com/naver/anny#license), [Apache 2.0 code terms](https://github.com/naver/anny/blob/main/LICENSE) and [CC0 MPFB2 data](https://github.com/naver/anny/blob/main/src/anny/data/mpfb2/LICENSE.md) before changing asset paths or redistributing components. Keep the virtual environments, caches and any diagnostic model exports out of Git.
