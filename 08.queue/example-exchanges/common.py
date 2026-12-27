import pika

# exchange name -> exchange type
EXCHANGES = {
    "shop.direct": "direct",
    "shop.fanout": "fanout",
    "shop.topic": "topic",
}

# (queue, exchange, binding key)
BINDINGS = [
    ("payments.paid", "shop.direct", "paid"),
    ("payments.cancelled", "shop.direct", "cancelled"),
    ("notify.email", "shop.fanout", ""),  # fanout ignores the key
    ("notify.analytics", "shop.fanout", ""),
    ("region.mx", "shop.topic", "order.mx.*"),
    ("audit.cancelled", "shop.topic", "order.*.cancelled"),
]


def connect():
    # "rabbitmq" is the service name in docker-compose.yml
    connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
    channel = connection.channel()
    for name, kind in EXCHANGES.items():
        channel.exchange_declare(name, exchange_type=kind, durable=True)
    for queue, exchange, key in BINDINGS:
        channel.queue_declare(queue, durable=True, arguments={"x-queue-type": "quorum"})
        channel.queue_bind(queue, exchange, routing_key=key)
    return connection, channel
