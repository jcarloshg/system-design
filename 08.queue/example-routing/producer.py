import json

import pika

from common import EXCHANGE, connect, routing_key

connection, channel = connect()
channel.confirm_delivery()

for order_id in range(1, 13):
    key = routing_key(order_id)
    # One publish: the exchange copies the message to every matching queue.
    # An order that matches no queue (1, 5, 7, 11) is discarded by the broker.
    channel.basic_publish(
        exchange=EXCHANGE,
        routing_key=key,
        body=json.dumps({"order_id": order_id}).encode(),
        properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
    )
    print("Published order", order_id, "with key", key)

connection.close()
