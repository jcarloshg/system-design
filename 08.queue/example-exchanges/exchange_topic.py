"""shop.topic: a topic exchange matches the key against a pattern ("*" is one word)."""

import json

import pika

EXCHANGE = "shop.topic"
BINDINGS = {
    "region.mx": "order.mx.*",
    "audit.cancelled": "order.*.cancelled",
}
ORDERS = [
    {"order_id": 1, "country": "mx", "status": "paid"},
    {"order_id": 2, "country": "us", "status": "paid"},
    {"order_id": 3, "country": "mx", "status": "cancelled"},
    {"order_id": 4, "country": "us", "status": "cancelled"},
]

# "rabbitmq" is the service name in docker-compose.yml
connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()

channel.exchange_declare(EXCHANGE, exchange_type="topic", durable=True)
for queue, binding_key in BINDINGS.items():
    channel.queue_declare(queue, durable=True, arguments={"x-queue-type": "quorum"})
    channel.queue_bind(queue, EXCHANGE, routing_key=binding_key)

channel.confirm_delivery()
for order in ORDERS:
    key = f"order.{order['country']}.{order['status']}"
    channel.basic_publish(
        exchange=EXCHANGE,
        routing_key=key,
        body=json.dumps(order).encode(),
        properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
    )
    print(f"{EXCHANGE}: published order {order['order_id']} with key '{key}'")

connection.close()
