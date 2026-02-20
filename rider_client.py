import pika
import json
import argparse
import threading

def listen_for_assignment(rider_id):
    credentials = pika.PlainCredentials('admin', 'admin123')

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='34.174.85.207',
            credentials=credentials
        )
    )
    channel = connection.channel()
    channel.queue_declare(queue="rides.assigned", durable=True)

    def callback(ch, method, properties, body):
        data = json.loads(body)
        if data["rider_id"] == rider_id:
            print(f"Rider {rider_id} got driver {data['driver_id']}")
        ch.basic_ack(delivery_tag=method.delivery_tag)

    channel.basic_consume(
        queue="rides.assigned",
        on_message_callback=callback
    )

    channel.start_consuming()

def request_ride(rider_id, x, y):
    credentials = pika.PlainCredentials('admin', 'admin123')

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='34.174.85.207',
            credentials=credentials
        )
    )
    channel = connection.channel()
    channel.queue_declare(queue="rides.request", durable=True)

    message = {
        "rider_id": rider_id,
        "location": [x, y]
    }

    channel.basic_publish(
        exchange="",
        routing_key="rides.request",
        body=json.dumps(message),
        properties=pika.BasicProperties(
            delivery_mode=2  # mensaje persistente
        )
    )

    print(f"Ride requested by {rider_id}")
    connection.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--id", required=True)
    parser.add_argument("--x", type=float, required=True)
    parser.add_argument("--y", type=float, required=True)
    args = parser.parse_args()

    listener_thread = threading.Thread(
        target=listen_for_assignment,
        args=(args.id,),
        daemon=True
    )
    listener_thread.start()

    request_ride(args.id, args.x, args.y)

    input("Waiting for assignment...\n")