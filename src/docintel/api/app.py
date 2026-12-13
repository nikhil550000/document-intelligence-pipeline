"""Makes the API: its services, a log line for each request, and its health checks."""

import logging
import time
from collections.abc import AsyncIterator, Awaitable, Callable
from contextlib import asynccontextmanager
from typing import Annotated

import psycopg
import redis
from botocore.exceptions import BotoCoreError, ClientError
from fastapi import Depends, FastAPI, Request, Response, status
from fastapi.responses import JSONResponse
from psycopg_pool import ConnectionPool
from redis.backoff import NoBackoff
from redis.retry import Retry

from docintel.api.dependencies import Services, services
from docintel.api.routes import MAX_UPLOAD_BYTES, router
from docintel.config import Settings
from docintel.storage.objects import make_s3_client

logger = logging.getLogger(__name__)

# Connections kept open to Postgres; a request holds one only while it uses it.
POOL_SIZE = 10
# How long a request waits for Redis to connect or answer.
REDIS_TIMEOUT_SECONDS = 0.25
READY_TIMEOUT_SECONDS = 2.0
# Room for the form around the file, above the largest file taken.
FORM_ROOM_BYTES = 1024 * 1024

type CallNext = Callable[[Request], Awaitable[Response]]


def make_app(settings: Settings) -> FastAPI:
    """Returns the API, which reaches the services when it starts."""

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        # Not tried again: a request not counted does no harm, a slow one does.
        redis_client = redis.Redis.from_url(
            settings.redis_url,
            socket_connect_timeout=REDIS_TIMEOUT_SECONDS,
            socket_timeout=REDIS_TIMEOUT_SECONDS,
            retry=Retry(NoBackoff(), 0),
        )
        with ConnectionPool(
            settings.database_url.get_secret_value(),
            min_size=1,
            max_size=POOL_SIZE,
            kwargs={"autocommit": True},
            open=True,
        ) as pool:
            app.state.services = Services(
                pool=pool,
                s3_client=make_s3_client(settings),
                bucket=settings.s3_bucket,
                redis_client=redis_client,
            )
            yield
        redis_client.close()

    app = FastAPI(title="docintel", lifespan=lifespan)
    app.middleware("http")(log_request)
    # Added last, so it runs first: a body too large is refused before it is read.
    app.middleware("http")(refuse_large_body)
    app.get("/healthz")(healthz)
    app.get("/readyz")(readyz)
    app.include_router(router)
    return app


async def refuse_large_body(request: Request, call_next: CallNext) -> Response:
    """Refuses a request whose declared size is above any upload taken.

    shortcut: a body sent without its size is still received before the upload
    route refuses it; a proxy in front caps every body once the API is deployed.
    """
    length = request.headers.get("content-length", "")
    if length.isdigit() and int(length) > MAX_UPLOAD_BYTES + FORM_ROOM_BYTES:
        return JSONResponse(
            {"detail": "The request is larger than any upload taken."},
            status_code=status.HTTP_413_CONTENT_TOO_LARGE,
        )
    return await call_next(request)


async def log_request(request: Request, call_next: CallNext) -> Response:
    """Writes one line for each request answered, with no contract text in it."""
    start = time.perf_counter()
    response = await call_next(request)
    logger.info(
        "Request answered.",
        extra={
            "method": request.method,
            "path": request.url.path,
            "status_code": response.status_code,
            "milliseconds": round((time.perf_counter() - start) * 1000),
            # Set once the request's key is checked.
            "client_id": getattr(request.state, "client_id", None),
        },
    )
    return response


def healthz() -> dict[str, str]:
    """Says that the process is running."""
    return {"status": "ok"}


def readyz(reached: Annotated[Services, Depends(services)]) -> JSONResponse:
    """Says whether the database and the object storage can be reached.

    Redis is not checked: requests are served without it.
    """
    checks = {"database": "ok", "object_storage": "ok"}
    try:
        with reached.pool.connection(timeout=READY_TIMEOUT_SECONDS) as connection:
            connection.execute("SELECT 1")
    except psycopg.Error:
        checks["database"] = "unreachable"
    try:
        reached.s3_client.head_bucket(Bucket=reached.bucket)
    except (BotoCoreError, ClientError):
        checks["object_storage"] = "unreachable"
    code = status.HTTP_200_OK
    if "unreachable" in checks.values():
        code = status.HTTP_503_SERVICE_UNAVAILABLE
    return JSONResponse(checks, status_code=code)
