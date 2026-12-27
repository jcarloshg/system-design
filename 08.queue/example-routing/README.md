# RabbitMQ routing example

One producer publishes orders 1 to 12 to a topic exchange, which copies each one to every queue whose rule it matches.

| Queue | Rule | Receives |
|---|---|---|
| `orders.mod3` | `order_id % 3 = 0` | 3, 6, 9, 12 |
| `orders.mod2` | `order_id % 2 = 0` | 2, 4, 6, 8, 10, 12 |
| `orders.mod4` | `order_id % 4 = 0` | 4, 8, 12 |

Orders 1, 5, 7 and 11 match no rule and are discarded.

## How it works

```mermaid
flowchart LR
    P[producer.py]

    subgraph RabbitMQ
        X{{"orders (topic exchange)"}}
        Q3[(orders.mod3)]
        Q2[(orders.mod2)]
        Q4[(orders.mod4)]
    end

    C3[consumer-mod3]
    C2[consumer-mod2]
    C4[consumer-mod4]
    D([discarded])

    P -->|"orders 1 to 12, key = %3 . %2 . %4"| X
    X -->|"yes.*.*"| Q3 --> C3
    X -->|"*.yes.*"| Q2 --> C2
    X -->|"*.*.yes"| Q4 --> C4
    X -.->|"no.no.no: 1, 5, 7, 11"| D
```

1. `producer.py` builds a routing key with one `yes` or `no` for each rule, in the order `%3`, `%2`, `%4`. Order 4 gets `no.yes.yes`.
2. It publishes each order once to the `orders` exchange.
3. The exchange copies the order to every queue whose pattern matches the key (`*` matches any word).
4. Each queue has its own consumer, which prints the order and acknowledges it.

## Run it

```bash
docker compose up -d --build        # start RabbitMQ, 3 consumers and the producer
docker compose logs consumer-mod3 consumer-mod2 consumer-mod4
docker compose run --rm producer    # publish again
docker compose down                 # stop and remove everything
```

Management UI: <http://localhost:15673> (user `guest`, password `guest`, local development only).
