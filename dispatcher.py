import pika
import json
import math
import time
import threading
import os

DISPATCHER_ID = os.getpid()

drivers = {}
is_leader = False
leader_connection = None
consuming_rides = False
channel = None


def distance(a, b):
    return math.sqrt((a[0] - b[0])**2 + (a[1] - b[1])**2)


# ==========================
# LEADER ELECTION
# ==========================
def election_loop():
    global is_leader, leader_connection, consuming_rides, channel

    while True:
        if not is_leader:
            try:
                credentials = pika.PlainCredentials('admin', 'admin123')
                leader_connection = pika.BlockingConnection(
                    pika.ConnectionParameters(
                        host='34.174.85.207',
                        credentials=credentials
                    )
                )
                leader_channel = leader_connection.channel()

                # LOCK DISTRIBUIDO
                leader_channel.queue_declare(
                    queue="leader.lock",
                    exclusive=True
                )

                is_leader = True
                print(f"[{DISPATCHER_ID}] I AM LEADER")

            except:
                is_leader = False

        # === ACTIVAR CONSUMO SI SOY LÍDER ===
        if is_leader and not consuming_rides:
            channel.basic_consume(
                queue="rides.request",
                on_message_callback=handle_ride
            )
            consuming_rides = True
            print(f"[{DISPATCHER_ID}] Started consuming rides")

        # === DESACTIVAR SI YA NO SOY LÍDER ===
        if not is_leader and consuming_rides:
            try:
                channel.stop_consuming()
            except:
                pass
            consuming_rides = False
            print(f"[{DISPATCHER_ID}] Stopped consuming rides")

        time.sleep(3)


# ==========================
# MESSAGE HANDLERS
# ==========================
def handle_driver(ch, method, properties, body):
    data = json.loads(body)
    drivers[data["driver_id"]] = tuple(data["location"])
    print(f"[{DISPATCHER_ID}] Driver online: {data['driver_id']}")
    ch.basic_ack(delivery_tag=method.delivery_tag)


def handle_ride(ch, method, properties, body):
    data = json.loads(body)
    rider_loc = tuple(data["location"])
    rider_id = data["rider_id"]

    if not drivers:
        print(f"[{DISPATCHER_ID}] No drivers available")
        ch.basic_ack(delivery_tag=method.delivery_tag)
        return

    closest = min(drivers.items(), key=lambda d: distance(d[1], rider_loc))
    driver_id = closest[0]
    del drivers[driver_id]

    print(f"[{DISPATCHER_ID}] Assigned rider {rider_id} -> driver {driver_id}")

    assignment = {
        "rider_id": rider_id,
        "driver_id": driver_id
    }

    ch.basic_publish(
        exchange="",
        routing_key="rides.assigned",
        body=json.dumps(assignment),
        properties=pika.BasicProperties(
            delivery_mode=2
        )
    )

    ch.basic_ack(delivery_tag=method.delivery_tag)


# ==========================
# START
# ==========================
def start():
    global channel

    credentials = pika.PlainCredentials('admin', 'admin123')

    connection = pika.BlockingConnection(
        pika.ConnectionParameters(
            host='34.174.85.207',
            credentials=credentials
        )
    )
    channel = connection.channel()

    channel.queue_declare(queue="drivers.online", durable=True)
    channel.queue_declare(queue="rides.request", durable=True)
    channel.queue_declare(queue="rides.assigned", durable=True)

    channel.basic_qos(prefetch_count=1)

    # SOLO drivers siempre
    channel.basic_consume(
        queue="drivers.online",
        on_message_callback=handle_driver
    )

    threading.Thread(target=election_loop, daemon=True).start()

    print(f"[{DISPATCHER_ID}] Dispatcher started")
    channel.start_consuming()


if __name__ == "__main__":
    start()