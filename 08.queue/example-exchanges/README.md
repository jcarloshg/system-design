# RabbitMQ exchanges example

One producer publishes 4 orders to 3 exchanges, to compare how each exchange type routes messages. One consumer reads all 6 queues.

| Order | Country | Status |
|---|---|---|
| 1 | mx | paid |
| 2 | us | paid |
| 3 | mx | cancelled |
| 4 | us | cancelled |

## How it works

```mermaid
flowchart LR
    P[producer.py]

    subgraph RabbitMQ
        D{{"shop.direct (direct)"}}
        F{{"shop.fanout (fanout)"}}
        T{{"shop.topic (topic)"}}
        Q1[(payments.paid)]
        Q2[(payments.cancelled)]
        Q3[(notify.email)]
        Q4[(notify.analytics)]
        Q5[(region.mx)]
        Q6[(audit.cancelled)]
    end

    C[consumer.py]

    P -->|"key = status"| D
    P -->|"no key"| F
    P -->|"key = order.country.status"| T
    D -->|"paid"| Q1
    D -->|"cancelled"| Q2
    F --> Q3
    F --> Q4
    T -->|"order.mx.*"| Q5
    T -->|"order.*.cancelled"| Q6
    Q1 & Q2 & Q3 & Q4 & Q5 & Q6 --> C
```

| Queue | Exchange type | Receives orders |
|---|---|---|
| `payments.paid` | direct: exact key | 1, 2 |
| `payments.cancelled` | direct: exact key | 3, 4 |
| `notify.email` | fanout: everything | 1, 2, 3, 4 |
| `notify.analytics` | fanout: everything | 1, 2, 3, 4 |
| `region.mx` | topic: pattern | 1, 3 |
| `audit.cancelled` | topic: pattern | 3, 4 |

## Run it

```bash
docker compose up -d --build        # start RabbitMQ, the consumer and the producer
docker compose logs consumer        # see what each queue received
docker compose run --rm producer    # publish again
docker compose down                 # stop and remove everything
```

Management UI: <http://localhost:15674> (user `guest`, password `guest`, local development only). Open **Exchanges** to see the bindings of each one.
