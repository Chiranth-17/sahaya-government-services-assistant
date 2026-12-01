import asyncio
import json
import logging
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager, suppress

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from starlette.concurrency import run_in_threadpool
from starlette.exceptions import HTTPException as StarletteHTTPException

from .core.config import settings
from .core.db import Base, engine
from .routers.api import router
from .services.retention import purge_expired

logger = logging.getLogger("sahaya")
logging.basicConfig(level=logging.INFO, format="%(message)s")
# Access logs can contain user-provided URLs. Structured application logs use route templates.
logging.getLogger("uvicorn.access").disabled = True


async def cleanup_loop():
    while True:
        await asyncio.sleep(60)
        await run_in_threadpool(purge_expired)


@asynccontextmanager
async def lifespan(app):
    Base.metadata.create_all(engine)
    await run_in_threadpool(purge_expired)
    cleanup = asyncio.create_task(cleanup_loop())
    yield
    cleanup.cancel()
    with suppress(asyncio.CancelledError):
        await cleanup


app = FastAPI(title="Sahaya Government Services Assistant", version="1.0.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "X-Session-ID"],
    expose_headers=["X-Request-ID", "Content-Disposition"],
)


class BoundedBodyMiddleware:
    """Bound chunked and multipart bodies before the framework parses/spools uploads."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] != "http":
            return await self.app(scope, receive, send)
        chunks, size = [], 0
        while True:
            message = await receive()
            if message["type"] == "http.disconnect":
                return
            size += len(message.get("body", b""))
            if size > 6 * 1024 * 1024:
                response = JSONResponse(
                    {
                        "error": {
                            "code": "UPLOAD_TOO_LARGE",
                            "message": "Use a file smaller than5 MB.",
                            "request_id": str(uuid.uuid4()),
                        }
                    },
                    status_code=413,
                    headers={"Cache-Control": "no-store"},
                )
                return await response(scope, receive, send)
            chunks.append(message.get("body", b""))
            if not message.get("more_body", False):
                break
        sent = False

        async def bounded_receive():
            nonlocal sent
            if not sent:
                sent = True
                return {"type": "http.request", "body": b"".join(chunks), "more_body": False}
            return await receive()

        await self.app(scope, bounded_receive, send)


app.add_middleware(BoundedBodyMiddleware)
requests_by_ip: dict[str, deque] = defaultdict(deque)


def error_response(request: Request, status: int, code: str, message: str):
    return JSONResponse(
        status_code=status,
        content={
            "error": {
                "code": code,
                "message": message,
                "request_id": getattr(request.state, "request_id", "unknown"),
            }
        },
    )


@app.middleware("http")
async def safety_middleware(request: Request, call_next):
    request.state.request_id = str(uuid.uuid4())
    start = time.perf_counter()
    ip = request.client.host if request.client else "unknown"
    stamp = time.monotonic()
    # Drop idle buckets to bound memory. This is a single-process development limiter.
    for key in list(requests_by_ip):
        if not requests_by_ip[key] or requests_by_ip[key][-1] < stamp - 60:
            del requests_by_ip[key]
    bucket = requests_by_ip[ip]
    while bucket and bucket[0] < stamp - 60:
        bucket.popleft()
    if request.method != "OPTIONS" and len(bucket) >= settings.rate_limit:
        response = error_response(
            request, 429, "RATE_LIMITED", "Please wait a minute and try again."
        )
        response.headers["Retry-After"] = "60"
    else:
        bucket.append(stamp)
        try:
            response = await call_next(request)
        except Exception:
            response = error_response(
                request, 500, "INTERNAL_ERROR", "Something went wrong. Please try again."
            )
    response.headers.update(
        {
            "X-Request-ID": request.state.request_id,
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "Referrer-Policy": "no-referrer",
            "X-Frame-Options": "DENY",
            "Permissions-Policy": "camera=(self), microphone=(self)",
        }
    )
    if not request.url.path.startswith(("/docs", "/redoc")):
        response.headers["Content-Security-Policy"] = "default-src 'none'; frame-ancestors 'none'"
    route = request.scope.get("route")
    logger.info(
        json.dumps(
            {
                "event": "request",
                "request_id": request.state.request_id,
                "method": request.method,
                "route": getattr(route, "path", "unmatched"),
                "status": response.status_code,
                "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            }
        )
    )
    return response


@app.exception_handler(StarletteHTTPException)
async def http_error(request: Request, exc: HTTPException):
    detail = exc.detail
    if isinstance(detail, dict):
        return error_response(
            request,
            exc.status_code,
            detail.get("code", "REQUEST_ERROR"),
            detail.get("message", "Please check your request."),
        )
    return error_response(request, exc.status_code, "REQUEST_ERROR", str(detail))


@app.exception_handler(RequestValidationError)
async def validation_error(request: Request, exc: RequestValidationError):
    # Do not echo pydantic's rejected inputs: those may contain identifiers or document text.
    fields = ", ".join(sorted({str(e["loc"][-1]) for e in exc.errors()}))
    return error_response(request, 422, "VALIDATION_ERROR", f"Please check: {fields}.")


app.include_router(router)
