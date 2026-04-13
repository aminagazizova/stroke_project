from fastapi import FastAPI, Request

from app.config import *
from app.proxy import proxy_request
from app.auth import verify_jwt
from app.rate_limit import rate_limiter
from app.redis_client import redis_client

app = FastAPI(title="Gateway Service")


@app.middleware("http")
async def security_middleware(request: Request, call_next):

    await rate_limiter(request)
    await verify_jwt(request)

    response = await call_next(request)

    return response


@app.get("/health")
def health():
    return {
        "status": "ok",
        "service": "gateway-service"
    }


@app.api_route(
    "/api/auth/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"]
)
async def proxy_auth(path: str, request: Request):

    return await proxy_request(
        f"{IDENTITY_URL}/api/auth/{path}",
        request
    )


@app.api_route(
    "/api/documents/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"]
)
async def proxy_documents(path: str, request: Request):

    return await proxy_request(
        f"{DOCUMENT_URL}/api/documents/{path}",
        request
    )


@app.api_route(
    "/api/analyses/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"]
)
async def proxy_analyses(path: str, request: Request):

    return await proxy_request(
        f"{RISK_URL}/api/analyses/{path}",
        request
    )


@app.api_route(
    "/api/reports/{path:path}",
    methods=["GET", "POST", "PATCH", "DELETE"]
)
async def proxy_reports(path: str, request: Request):

    return await proxy_request(
        f"{RISK_URL}/api/reports/{path}",
        request
    )

@app.get("/ready")
async def readiness():

    try:
        await redis_client.ping()

        return {
            "status": "ready"
        }

    except Exception:

        return {
            "status": "redis unavailable"
        }

