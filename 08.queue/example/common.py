import pika


def connect():
    # "rabbitmq" is the service name in docker-compose.yml.
    # guest/guest only works remotely because the official image allows it: local use only.
    connection = pika.BlockingConnection(pika.ConnectionParameters("rabbitmq"))
    channel = connection.channel()

    # Dead letter exchange and queue
    channel.exchange_declare("orders.dlx", exchange_type="fanout", durable=True)
    channel.queue_declare("orders.dlq", durable=True)
    channel.queue_bind("orders.dlq", "orders.dlx")

    # Main queue
    channel.queue_declare(
        "orders",
        durable=True,
        arguments={"x-queue-type": "quorum", "x-dead-letter-exchange": "orders.dlx"},
    )
    return connection, channel
