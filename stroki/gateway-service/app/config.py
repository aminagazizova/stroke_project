import os

IDENTITY_URL = os.getenv("IDENTITY_URL", "http://identity-service:8001")

DOCUMENT_URL = os.getenv(
    "DOCUMENT_URL",
    "http://document-processing-service:8002"
)

RISK_URL = os.getenv(
    "RISK_URL",
    "http://risk-analysis-reporting-service:8003"
)