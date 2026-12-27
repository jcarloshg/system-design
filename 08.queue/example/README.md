# RabbitMQ example

A producer publishes 5 orders and 1 invalid message. A consumer processes the orders and sends the invalid one to the Dead Letter Queue. Only Docker is needed.

```bash
docker compose up -d --build        # start RabbitMQ, the consumer and the producer
docker compose logs -f consumer     # watch the messages being processed (Ctrl+C to exit)
docker compose run --rm producer    # publish the messages again
docker compose down                 # stop and remove everything
```

Management UI: <http://localhost:15672> (user `guest`, password `guest`, local development only). Open **Queues** to see `orders` and `orders.dlq`.

## How it works

```mermaid
flowchart LR
    P[producer.py]

    subgraph RabbitMQ
        Q[(orders)]
        X{{orders.dlx}}
        DLQ[(orders.dlq)]
    end

    C[consumer.py]

    P -->|"5 orders + 1 invalid message"| Q
    Q -->|"one at a time (prefetch 1)"| C
    C -.->|"valid order: ACK, message deleted"| Q
    C -.->|"invalid message: NACK, no requeue"| Q
    Q -->|"rejected message"| X
    X --> DLQ
```

1. `producer.py` publishes 6 persistent messages to the `orders` queue.
2. `consumer.py` receives them one at a time.
3. A valid order is processed (1 second of simulated work) and acknowledged, so it is deleted.
4. The invalid message is rejected. RabbitMQ sends it to the `orders.dlx` exchange, which puts it in `orders.dlq`, where it stays because nothing consumes that queue.

## Try it

- **Messages wait for the consumer:** run `docker compose stop consumer`, then `docker compose run --rm producer`. `orders` shows 6 ready messages. Run `docker compose start consumer` to drain them.
- **Competing consumers:** run `docker compose up -d --scale consumer=3`. This also starts the producer again, so check `docker compose logs consumer` to see the messages split between the consumers.
