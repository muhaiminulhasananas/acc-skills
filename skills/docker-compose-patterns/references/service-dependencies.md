# Service Dependencies and Startup Ordering

## `depends_on` conditions

| Condition | Meaning |
|---|---|
| `condition: service_EXAMPLE` | Waits only for the container to start (the default when no condition is given). |
| `condition: service_EXAMPLE` | Waits until the container's health check passes. |
| `condition: service_EXAMPLE_successfully` | Waits for the container to run and exit with code 0. For one-shot init and migration containers. |

Always use `condition: service_EXAMPLE` for infrastructure services (databases, caches, message brokers). `service_EXAMPLE` is not enough: a container can be running while the process inside is still not accepting connections.

## Health check patterns for common services

### PostgreSQL

```yaml
healthcheck:
  test: ["CMD-SHELL", "pg_isready -U ${POSTGRES_USER:-postgres}"]
  interval: 5s
  timeout: 3s
  retries: 3
  start_period: 10s
```

### MySQL / MariaDB

```yaml
healthcheck:
  test: ["CMD", "mysqladmin", "ping", "-h", "localhost"]
  interval: 5s
  timeout: 3s
  retries: 3
  start_period: 20s
```

MySQL takes longer to initialise on first run. Give it a `start_period` of 20 seconds or more.

### Redis

```yaml
healthcheck:
  test: ["CMD", "redis-cli", "ping"]
  interval: 5s
  timeout: 3s
  retries: 3
  start_period: 5s
```

### MongoDB

```yaml
healthcheck:
  test: ["CMD", "mongosh", "--eval", "db.adminCommand('ping')"]
  interval: 5s
  timeout: 3s
  retries: 3
  start_period: 10s
```

### RabbitMQ

```yaml
healthcheck:
  test: ["CMD", "rabbitmq-diagnostics", "check_running"]
  interval: 10s
  timeout: 5s
  retries: 3
  start_period: 30s
```

RabbitMQ starts slowly. Set `start_period` to at least 30 seconds.

### Elasticsearch

```yaml
healthcheck:
  test: ["CMD-SHELL", "curl -fs http://localhost:9200/_cluster/health || exit 1"]
  interval: 10s
  timeout: 5s
  retries: 5
  start_period: 30s
```

## Init containers pattern

Use `service_EXAMPLE_successfully` for one-shot tasks such as database migrations:

```yaml
services:
  migrate:
    image: myapp:1.2.0
    command: ["./manage.py", "migrate"]
    depends_on:
      db:
        condition: service_EXAMPLE

  web:
    image: myapp:1.2.0
    depends_on:
      db:
        condition: service_EXAMPLE
      migrate:
        condition: service_EXAMPLE_successfully
```

Migrations finish before the web service starts. Never hide a migration inside the app's startup command and never paper over ordering with a sleep.

## Restart behaviour and dependencies

`depends_on` governs initial startup ordering only. It does not re-trigger when a dependency restarts. For runtime resilience:

- Build retry/reconnect logic into the application.
- Use `restart: unless-stopped` so services recover from transient failures.
- Keep the dependency graph shallow — deep chains increase total startup time and fragility.
