from fastapi import Request, HTTPException

EXCLUDED_PATHS = [
    "/health",
    "/api/auth/login",
    "/api/auth/register"
]


async def verify_jwt(request: Request):

    path = request.url.path

    if path in EXCLUDED_PATHS:
        return

    token = request.headers.get("Authorization")

    if not token:
        raise HTTPException(status_code=401, detail="Missing token")