import json
from kafka import KafkaProducer

from app.config import KAFKA_BOOTSTRAP_SERVERS


producer = KafkaProducer(
    bootstrap_servers=KAFKA_BOOTSTRAP_SERVERS,
    value_serializer=lambda v: json.dumps(v).encode("utf-8")
)


def send_event(topic, payload):
    producer.send(topic, payload)