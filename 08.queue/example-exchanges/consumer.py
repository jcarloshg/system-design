import json

from common import BINDINGS, connect

connection, channel = connect()


def handle(ch, method, properties, body):
    # The consumer tag is the queue name (set in basic_consume below)
    print(f"{method.consumer_tag:<20} received order {json.loads(body)['order_id']}")
    ch.basic_ack(delivery_tag=method.delivery_tag)


for queue, _, _ in BINDINGS:
    channel.basic_consume(queue=queue, on_message_callback=handle, consumer_tag=queue)
channel.start_consuming()
