from fastapi import Request
from fastapi.responses import JSONResponse

from app.client import client


async def proxy_request(url: str, request: Request):

    body = await request.body()

    headers = dict(request.headers)
    headers.pop("host", None)

    response = await client.request(
        method=request.method,
        url=url,
        content=body,
        headers=headers,
        params=request.query_params
    )

    content_type = response.headers.get("content-type", "")

    if "application/json" in content_type:
        return JSONResponse(
            status_code=response.status_code,
            content=response.json()
        )

    return JSONResponse(
        status_code=response.status_code,
        content={"detail": response.text}
    )