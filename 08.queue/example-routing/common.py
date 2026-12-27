import pika

EXCHANGE = "orders"

# The routing key has one yes/no word per rule: <%3>.<%2>.<%4>
# "*" matches any single word, so each queue only checks its own position.
BINDINGS = {
    "orders.mod3": "yes.*.*",
    "orders.mod2": "*.yes.*",
    "orders.mod4": "*.*.yes",
}


def routing_key(order_id):
    return ".".join("yes" if order_id % n == 0 else "no" for n in (3, 2, 4))


def connect():
    # "rabbitmq" is the service name in docker-compose.yml
    connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
    channel = connection.channel()
    channel.exchange_declare(EXCHANGE, exchange_type="topic", durable=True)
    for queue, pattern in BINDINGS.items():
        channel.queue_declare(queue, durable=True, arguments={"x-queue-type": "quorum"})
        channel.queue_bind(queue, EXCHANGE, routing_key=pattern)
    return connection, channel
