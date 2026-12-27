import json
import time

from common import connect

connection, channel = connect()
channel.basic_qos(prefetch_count=1)  # one unacked message at a time


def handle(ch, method, properties, body):
    try:
        order_id = json.loads(body)["order_id"]
    except (ValueError, KeyError, TypeError):
        print("Invalid message, sent to DLQ:", body.decode(errors="replace"))
        ch.basic_nack(delivery_tag=method.delivery_tag, requeue=False)
        return

    time.sleep(1)  # simulate work
    print("Processed order", order_id)
    ch.basic_ack(delivery_tag=method.delivery_tag)


channel.basic_consume(queue="orders", on_message_callback=handle)
print("Waiting for messages...")
channel.start_consuming()
