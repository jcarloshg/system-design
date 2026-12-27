import pika

from common import connect

connection, channel = connect()
channel.confirm_delivery()  # publisher confirms

messages = [f'{{"order_id": {n}}}' for n in range(1, 10)]
messages.append("this is not a valid order")  # ends up in the DLQ

for body in messages:
    channel.basic_publish(
        exchange="",
        routing_key="orders",
        body=body.encode(),
        properties=pika.BasicProperties(delivery_mode=pika.DeliveryMode.Persistent),
        mandatory=True,
    )
    print("Published", body)

connection.close()
