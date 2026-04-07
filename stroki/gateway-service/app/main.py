from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import httpx

app = FastAPI(title="Gateway Service")

IDENTITY_URL = "http://identity-service:8001"
DOCUMENT_URL = "http://document-processing-service:8002"
RISK_URL = "http://risk-analysis-reporting-service:8003"


@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway-service"}


@app.api_route("/api/auth/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def proxy_auth(path: str, request: Request):
    return await proxy_request(f"{IDENTITY_URL}/api/auth/{path}", request)


@app.api_route("/api/documents/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def proxy_documents(path: str, request: Request):
    return await proxy_request(f"{DOCUMENT_URL}/api/documents/{path}", request)


@app.api_route("/api/analyses/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def proxy_analyses(path: str, request: Request):
    return await proxy_request(f"{RISK_URL}/api/analyses/{path}", request)


@app.api_route("/api/reports/{path:path}", methods=["GET", "POST", "PATCH", "DELETE"])
async def proxy_reports(path: str, request: Request):
    return await proxy_request(f"{RISK_URL}/api/reports/{path}", request)


async def proxy_request(url: str, request: Request):
    async with httpx.AsyncClient(timeout=60.0) as client:
        body = await request.body()
        headers = dict(request.headers)
        headers.pop("host", None)

        response = await client.request(
            method=request.method,
            url=url,
            content=body,
            headers=headers,
            params=request.query_params,
        )

        content_type = response.headers.get("content-type", "")
        if "application/json" in content_type and response.content:
            return JSONResponse(status_code=response.status_code, content=response.json())

        return JSONResponse(
            status_code=response.status_code,
            content={"detail": response.text if response.text else "ok"}
        )
