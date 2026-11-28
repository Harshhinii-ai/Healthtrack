import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException

from .database import init_db
from .errors import describe_validation_errors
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


# Registered BEFORE CORS on purpose. Middleware added later wraps the earlier
# ones, so CORS sits outside this handler and still adds its header to our 500
# response. (FastAPI's built-in catch-all runs outside CORS, which made the
# browser hide real server errors behind a generic network failure.)
@app.middleware("http")
async def catch_unexpected_errors(request: Request, call_next):
    try:
        return await call_next(request)
    except Exception:
        # Full details go to the server log; the client only gets a generic
        # message, so file paths, SQL and stack traces never leak.
        logger.exception("Unexpected error on %s %s", request.method, request.url.path)
        return JSONResponse(
            status_code=500,
            content={"error": "Something went wrong on our side. Please try again."},
        )


# CORS: browsers block a page on one address (localhost:5173) from calling an API
# on another (localhost:8000) unless the API explicitly allows it.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[FRONTEND_ORIGIN],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

app.include_router(symptoms.router)


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request: Request, exc: RequestValidationError):
    details = describe_validation_errors(exc.errors())
    return JSONResponse(status_code=422, content={"error": details[0]["message"], "details": details})


@app.exception_handler(StarletteHTTPException)
async def http_error_handler(request: Request, exc: StarletteHTTPException):
    # Same {"error": ...} shape as every other error (e.g. 404 Not Found, 405).
    return JSONResponse(status_code=exc.status_code, content={"error": exc.detail}, headers=exc.headers)
