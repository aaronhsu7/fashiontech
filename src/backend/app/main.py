import json
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from .avatar import AvatarGenerator
from .parameters import Shape


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.generator = AvatarGenerator()
    yield
    del app.state.generator


app = FastAPI(title="FashionTech", version="0.1.0", lifespan=lifespan)
PRIVATE = {"Cache-Control": "private, no-store"}


@app.exception_handler(RequestValidationError)
async def invalid_input(request: Request, exc: RequestValidationError):
    # Pydantic errors can contain raw inputs. Return neither values nor arbitrary keys.
    return JSONResponse(status_code=422, headers=PRIVATE, content={
        "detail": "Use only the numeric controls and ranges from /api/avatar/parameters."
    })


@app.get("/api/health")
def health():
    return {"status": "ready", "version": app.version}


@app.get("/api/avatar/parameters")
def parameters():
    return {"parameters": Shape.controls()}


@app.post("/api/avatar/generate", response_class=Response,
          responses={200: {"content": {"model/gltf-binary": {}},
                           "headers": {"X-Avatar-Measurements": {
                               "schema": {"type": "string"}, "description": "JSON in centimeters"}}}})
def generate(shape: Shape, request: Request):
    try:
        glb, metrics = request.app.state.generator.generate(shape)
        metadata = json.dumps(metrics, separators=(",", ":"), allow_nan=False)
    except Exception:
        # Third-party geometry exceptions can include submitted data.
        return JSONResponse(status_code=500, headers=PRIVATE,
                            content={"detail": "Unable to generate this shape."})
    return Response(glb, media_type="model/gltf-binary",
                    headers={**PRIVATE, "X-Avatar-Measurements": metadata})
