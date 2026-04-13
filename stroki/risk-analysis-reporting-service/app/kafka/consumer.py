import json
from kafka import KafkaConsumer

from app.config import KAFKA_BOOTSTRAP_SERVERS


consumer = KafkaConsumer(
    "documents.processed",
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_deserializer=lambda x: json.loads(x.decode("utf-8")),
    auto_offset_reset="earliest",
    group_id="risk-analysis-group"
)