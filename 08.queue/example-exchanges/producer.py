import json

import pika

from common import connect

connection, channel = connect()
channel.confirm_delivery()

orders = [(1, "mx", "paid"), (2, "us", "paid"), (3, "mx", "cancelled"), (4, "us", "cancelled")]

for order_id, country, status in orders:
    body = json.dumps({"order_id": order_id, "country": country, "status": status})
    # The same order goes to the three exchanges, each with its own routing key
    for exchange, key in (
        ("shop.direct", status),
        ("shop.fanout", ""),
        ("shop.topic", f"order.{country}.{status}"),
    ):
        channel.basic_publish(
            exchange=exchange,
            routing_key=key,
            body=body.encode(),
            properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
        )
    print("Published", body)

connection.close()
