"""What every request is given: the services, and the client its key belongs to."""

import logging
import math
import time
import uuid
from dataclasses import dataclass
from typing import TYPE_CHECKING, Annotated
from uuid import UUID

import redis
from fastapi import Depends, Header, HTTPException, Request, status
from psycopg_pool import ConnectionPool

from docintel.storage.clients import find_client, read_requests_per_minute

if TYPE_CHECKING:
    from mypy_boto3_s3 import S3Client

logger = logging.getLogger(__name__)

WINDOW_SECONDS = 60
# Once Redis has failed, it is not asked again for this long, so while it is
# down a request does not wait for it; looking up a stopped Compose service
# takes Docker's name server 4 seconds, which no Redis time limit covers.
REDIS_PAUSE_SECONDS = 10.0


@dataclass
class Services:
    """What the routes reach, made once when the API starts."""

    pool: ConnectionPool
    s3_client: "S3Client"
    bucket: str
    redis_client: redis.Redis
    # On the clock of time.monotonic().
    redis_paused_until: float = 0.0


def services(request: Request) -> Services:
    """The services the API started with."""
    found: Services = request.app.state.services
    return found


def current_client(
    request: Request,
    services: Annotated[Services, Depends(services)],
    authorization: Annotated[str | None, Header()] = None,
) -> UUID:
    """Finds the client from the request's key, and counts the request in its limit.

    Raises:
        HTTPException: 401 without a key in use; 429 over the per-minute limit.
    """
    scheme, _, key = (authorization or "").partition(" ")
    if scheme.lower() != "bearer":
        raise unauthorized()
    with services.pool.connection() as connection:
        client_id = find_client(connection, key)
        if client_id is None:
            raise unauthorized()
        limit = read_requests_per_minute(connection, client_id)
    # For the request's log line.
    request.state.client_id = str(client_id)
    wait = None
    if time.monotonic() >= services.redis_paused_until:
        try:
            wait = wait_for_minute_limit(services.redis_client, client_id, limit)
        except redis.RedisError:
            # The count guards no money, unlike the daily upload limit, which
            # Postgres keeps; so requests go on without it.
            services.redis_paused_until = time.monotonic() + REDIS_PAUSE_SECONDS
            logger.warning(
                "Redis cannot be reached: no per-minute limit for %d seconds.",
                REDIS_PAUSE_SECONDS,
            )
    if wait is not None:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            f"More than {limit} requests in a minute.",
            headers={"Retry-After": retry_after(wait)},
        )
    return client_id


def unauthorized() -> HTTPException:
    """The answer to a request without a key in use, which says how to give one."""
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        "A key in use is needed, as: Authorization: Bearer <key>.",
        headers={"WWW-Authenticate": "Bearer"},
    )


def wait_for_minute_limit(
    redis_client: redis.Redis, client_id: UUID, limit: int
) -> float | None:
    """Counts a request; over the limit, returns the seconds until one more fits.

    Each request is kept for a minute in a sorted set, scored by its time, so
    the limit holds over any 60 seconds and not only within a clock minute.
    A refused request is taken out again, so asking again does not lengthen
    the wait.
    """
    now = time.time()
    key = f"requests:{client_id}"
    # Unique, so two requests in the same instant are both counted.
    request_id = f"{now}:{uuid.uuid4().hex}"
    # One transaction, so requests at the same time cannot both take the last place.
    pipeline = redis_client.pipeline()
    pipeline.zremrangebyscore(key, 0, now - WINDOW_SECONDS)
    pipeline.zadd(key, {request_id: now})
    pipeline.zcard(key)
    pipeline.zrange(key, 0, 0, withscores=True)
    pipeline.expire(key, WINDOW_SECONDS)
    _, _, count, oldest, _ = pipeline.execute()
    if count <= limit:
        return None
    redis_client.zrem(key, request_id)
    oldest_time: float = oldest[0][1]
    return oldest_time + WINDOW_SECONDS - now


def retry_after(wait_seconds: float) -> str:
    """The value of a Retry-After header: whole seconds, at least one."""
    return str(max(1, math.ceil(wait_seconds)))
