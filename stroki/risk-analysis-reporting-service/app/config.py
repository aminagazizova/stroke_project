import os

MONGO_URL = os.getenv("MONGO_URL", "mongodb://mongodb:27017")

KAFKA_BOOTSTRAP_SERVERS = os.getenv(
    "KAFKA_BOOTSTRAP_SERVERS",
    "kafka:9092"
)