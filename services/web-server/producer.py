import json
import os
from threading import Event
from time import monotonic

from confluent_kafka import KafkaException, Producer


def create_producer():
    return Producer(
        {
            "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
            "acks": "all",
            "enable.idempotence": True,
            "message.timeout.ms": 5000,
        }
    )


def publish_purchase(producer, purchase):
    delivered = Event()
    delivery_error = None

    def on_delivery(error, message):
        nonlocal delivery_error
        delivery_error = error
        delivered.set()

    producer.produce(
        topic="purchase-requests",
        key=purchase["purchase_id"],
        value=json.dumps(purchase).encode("utf-8"),
        on_delivery=on_delivery,
    )

    deadline = monotonic() + 6

    while not delivered.is_set():
        if monotonic() >= deadline:
            raise TimeoutError("Kafka delivery confirmation timed out")

        producer.poll(0.1)

    if delivery_error is not None:
        raise KafkaException(delivery_error)
