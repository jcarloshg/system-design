"""Reads the payments.cancelled queue, bound to shop.direct."""

import json

import pika

EXCHANGE = "shop.direct"
QUEUE = "payments.cancelled"
BINDING_KEY = "cancelled"


def handle(channel, method, properties, body):
    print(f"Refunding order {json.loads(body)['order_id']}")
    channel.basic_ack(delivery_tag=method.delivery_tag)


# "rabbitmq" is the service name in docker-compose.yml
connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
channel = connection.channel()

# declared here too, so the consumer can start before the publisher
channel.exchange_declare(EXCHANGE, exchange_type="direct", durable=True)
channel.queue_declare(QUEUE, durable=True, arguments={"x-queue-type": "quorum"})
channel.queue_bind(QUEUE, EXCHANGE, routing_key=BINDING_KEY)

channel.basic_consume(queue=QUEUE, on_message_callback=handle)
channel.start_consuming()
