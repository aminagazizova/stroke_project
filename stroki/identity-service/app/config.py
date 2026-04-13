import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@postgres:5432/stroki"
)

JWT_SECRET = os.getenv("JWT_SECRET", "supersecret")

JWT_ALGORITHM = "HS256"

ACCESS_TOKEN_EXPIRE_MINUTES = 60

REFRESH_TOKEN_EXPIRE_DAYS = 7

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379")