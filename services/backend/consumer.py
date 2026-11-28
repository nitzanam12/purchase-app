import logging
import os
import signal
from threading import Event

from confluent_kafka import Consumer, KafkaException
from database import create_client, get_collection
from models import Purchase

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

stop = Event()


def main():
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    signal.signal(signal.SIGINT, lambda *_: stop.set())

    consumer = Consumer(
        {
            "bootstrap.servers": os.environ["KAFKA_BOOTSTRAP_SERVERS"],
            "group.id": "purchase-consumer",
            "auto.offset.reset": "earliest",
            "enable.auto.commit": False,
        }
    )

    try:
        with create_client() as client:
            collection = get_collection(client)
            consumer.subscribe(["purchase-requests"])

            while not stop.is_set():
                message = consumer.poll(timeout=1.0)

                if message is None:
                    continue

                if message.error():
                    raise KafkaException(message.error())

                purchase = Purchase.model_validate_json(message.value())

                document = purchase.model_dump()
                document["purchase_id"] = str(purchase.purchase_id)

                collection.update_one(
                    {"_id": document["purchase_id"]},
                    {"$setOnInsert": document},
                    upsert=True,
                )

                offsets = consumer.commit(
                    message=message,
                    asynchronous=False,
                )

                for partition in offsets:
                    if partition.error:
                        raise KafkaException(partition.error)

                logger.info("Purchase processed: %s", purchase.purchase_id)

    finally:
        consumer.close()


if __name__ == "__main__":
    main()
