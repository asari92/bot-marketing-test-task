# Test task A: External API -> Postgres

Скрипт раз в N минут запрашивает курсы валют по публичному API и сохраняет данные в PostgreSQL в две связанные таблицы: `requests` и `responses`.

Используемый API: https://api.frankfurter.app

## Run

1) Создать `.env` по примеру:

```bash
cp .env.example .env
```

2) Запустить проект (приложение + PostgreSQL):

```bash
docker compose up --build
```

Приложение пишет логи в stdout, а ошибки и таймауты дополнительно в файл `errors.log` внутри контейнера приложения.

## DB schema

- `requests` — метаданные запроса (endpoint, query params, status_code, duration, error_text)
- `responses` — payload ответа, связанный с запросом по `request_id`

## SQL JOIN query (history)

```sql
SELECT
  r.id,
  r.requested_at,
  r.endpoint,
  r.query_params,
  r.status_code,
  r.duration_ms,
  r.error_text,
  s.received_at,
  s.payload
FROM requests r
LEFT JOIN responses s ON s.request_id = r.id
ORDER BY r.requested_at DESC
LIMIT 50;
```

## Notes

- Интервал опроса задается в `.env` через `INTERVAL_MINUTES`.
- Пример проверки наполнения таблиц:

```bash
docker compose exec db psql -U app -d app -c "select count(*) from requests;"
docker compose exec db psql -U app -d app -c "select count(*) from responses;"
```
- Как выполнить JOIN прямо в контейнере Postgres:

```bash
docker compose exec db psql -U app -d app -c "
SELECT r.id, r.requested_at, r.endpoint, r.query_params, r.status_code, r.duration_ms, r.error_text,
       s.received_at, s.payload
FROM requests r
LEFT JOIN responses s ON s.request_id = r.id
ORDER BY r.requested_at DESC
LIMIT 50;
"
```

- Как посмотреть файл ошибок:
```bash
docker compose exec app sh -lc "cat errors.log"
```