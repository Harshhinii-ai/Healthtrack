import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .database import init_db
from .routers import symptoms

logger = logging.getLogger("healthtrack")

# The only website allowed to call this API from a browser. Configurable so a
# deployed frontend (or a second local copy) can be allowed without code changes.
FRONTEND_ORIGIN = os.environ.get("HEALTHTRACK_FRONTEND_ORIGIN", "http://localhost:5173")


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # create tables on startup if they don't exist yet
    yield


app = FastAPI(title="HealthTrack API", version="1.0.0", lifespan=lifespan)

# CORS: browsers block a page on one address (localhost:5173) from calling an API
# on another (localhost:8000) unless the API explicitly allows it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(symptoms.router)


def _field_name(loc: tuple) -> str:
    # Pydantic reports locations like ("body", "severity"); drop the "body" part.
    # Integers are dropped too: for broken JSON the location is a character position.
    parts = [str(p) for p in loc if p not in ("body", "path", "query") and not isinstance(p, int)]
    return ".".join(parts) or "request"


def _friendly_message(error: dict) -> str:
    """Turn one Pydantic error into a sentence a patient can understand."""
    field = _field_name(error["loc"])
    kind = error["type"]

    if kind == "json_invalid":
        return "Request body is not valid JSON."
    if kind in ("model_attributes_type", "dict_type"):
        return "Request body must be a JSON object."
    if kind == "missing":
        return f"{field} is required."
    if kind == "extra_forbidden":
        return f"{field} is not an accepted field."
    if field == "severity":
        return "Severity must be a whole number from 1 to 10."
    if field == "description":
        if kind == "string_too_short":
            return "Description must not be empty."
        if kind == "string_too_long":
            return "Description must be at most 500 characters."
    if field == "patient_id":
        if kind == "string_too_short":
            return "Patient ID must not be empty."
        if kind == "string_too_long":
            return "Patient ID must be at most 64 characters."
        if kind == "string_pattern_mismatch":
            return "Patient ID may only contain letters, numbers, hyphens and underscores."
    return f"{field}: {error['msg']}"


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    details = [
        {"field": _field_name(e["loc"]), "message": _friendly_message(e)}
        for e in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"error": details[0]["message"], "details": details})


@app.exception_handler(Exception)
async def unexpected_error_handler(request: Request, exc: Exception):
    # Full details go to the server log; the client only gets a generic message,
    # so internal information (file paths, SQL, stack traces) never leaks.
    logger.exception("Unexpected error on %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": "Something went wrong on our side. Please try again."},
    )
