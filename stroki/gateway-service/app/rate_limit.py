import time
from fastapi import Request, HTTPException

from app.redis_client import redis_client


RATE_LIMIT = 60
WINDOW = 60


async def rate_limiter(request: Request):

    ip = request.client.host

    key = f"rate_limit:{ip}"

    current = await redis_client.get(key)

    if current is None:

        await redis_client.set(
            key,
            1,
            ex=WINDOW
        )

        return

    current = int(current)

    if current >= RATE_LIMIT:

        raise HTTPException(
            status_code=429,
            detail="Too many requests"
        )

    await redis_client.incr(key)