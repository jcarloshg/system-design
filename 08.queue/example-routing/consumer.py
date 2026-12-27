import json
import sys

from common import connect

queue = sys.argv[1]
connection, channel = connect()


def handle(ch, method, properties, body):
    print(queue, "received order", json.loads(body)["order_id"])
    ch.basic_ack(delivery_tag=method.delivery_tag)


channel.basic_consume(queue=queue, on_message_callback=handle)
channel.start_consuming()
