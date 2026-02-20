import pika
import json
import argparse
import random

RABBIT_HOST = "localhost"

def send_driver(driver_id, x, y):
    credentials = pika.PlainCredentials('admin', 'admin123')

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='34.174.85.207',
            credentials=credentials
        )
    )
    channel = connection.channel()

    channel.queue_declare(queue="drivers.online", durable=True)

    message = {
        "driver_id": driver_id,
        "location": [x, y]
    }

    channel.basic_publish(
        exchange="",
        routing_key="drivers.online",
        body=json.dumps(message),
        properties=pika.BasicProperties(
            delivery_mode=2  # mensaje persistente
        )
    )

    print(f"Driver {driver_id} sent")

    connection.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--x", type=float, required=True)
    parser.add_argument("--y", type=float, required=True)
    args = parser.parse_args()

    send_driver(args.id, args.x, args.y)