# RabbitMQ exchanges example

4 orders are published to 3 exchanges, to compare how each exchange type routes messages. Each of the 6 queues has its own consumer. Every script is standalone and manages its own connection.

| Order | Country | Status    |
| ----- | ------- | --------- |
| 1     | mx      | paid      |
| 2     | us      | paid      |
| 3     | mx      | cancelled |
| 4     | us      | cancelled |

## How it works

```mermaid
flowchart LR
    PD[exchange_direct.py]
    PF[exchange_fanout.py]
    PT[exchange_topic.py]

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

    C1[consumer_payments_paid.py]
    C2[consumer_payments_cancelled.py]
    C3[consumer_notify_email.py]
    C4[consumer_notify_analytics.py]
    C5[consumer_region_mx.py]
    C6[consumer_audit_cancelled.py]

    PD -->|"key = status"| D
    PF -->|"no key"| F
    PT -->|"key = order.country.status"| T
    D -->|"paid"| Q1
    D -->|"cancelled"| Q2
    F --> Q3
    F --> Q4
    T -->|"order.mx.*"| Q5
    T -->|"order.*.cancelled"| Q6
    Q1 --> C1
    Q2 --> C2
    Q3 --> C3
    Q4 --> C4
    Q5 --> C5
    Q6 --> C6
```

| Queue                | Exchange type      | Receives orders |
| -------------------- | ------------------ | --------------- |
| `payments.paid`      | direct: exact key  | 1, 2            |
| `payments.cancelled` | direct: exact key  | 3, 4            |
| `notify.email`       | fanout: everything | 1, 2, 3, 4      |
| `notify.analytics`   | fanout: everything | 1, 2, 3, 4      |
| `region.mx`          | topic: pattern     | 1, 3            |
| `audit.cancelled`    | topic: pattern     | 3, 4            |

## Files

| File                                                            | What it does                                                                 |
| --------------------------------------------------------------- | ---------------------------------------------------------------------------- |
| `exchange_direct.py`, `exchange_fanout.py`, `exchange_topic.py` | Each one declares an exchange with its queues and publishes the orders to it |
| `consumer_payments_paid.py`                                     | Reads `payments.paid`                                                        |
| `consumer_payments_cancelled.py`                                | Reads `payments.cancelled`                                                   |
| `consumer_notify_email.py`                                      | Reads `notify.email`                                                         |
| `consumer_notify_analytics.py`                                  | Reads `notify.analytics`                                                     |
| `consumer_region_mx.py`                                         | Reads `region.mx`                                                            |
| `consumer_audit_cancelled.py`                                   | Reads `audit.cancelled`                                                      |

## Run it

```bash
docker compose up -d --build        # start RabbitMQ, 6 consumers and 3 publishers
docker compose logs                 # see what was published and received
docker compose run --rm publisher-topic   # publish again to one exchange
docker compose down                 # stop and remove everything
```

Management UI: <http://localhost:15674> (user `guest`, password `guest`, local development only). Open **Exchanges** to see the bindings of each one.
