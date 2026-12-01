# Qareeb (قريب)

Monorepo for the shopper web app, staff dashboard, and their shared API.

```text
backend/
  app/          FastAPI application
  migrations/   Alembic database migrations
  tests/        Backend tests
apps/
  customer/
    src/        Mobile-first React PWA with English and Arabic support
  admin/
    src/        React dashboard for store staff
packages/
  shared/
    src/        TypeScript API types generated from FastAPI's OpenAPI schema
```

## Local development with Docker

From the repository root, run:

```sh
docker compose up --build --wait
docker compose run --rm --no-deps api python -m app.seed
```

Compose builds the FastAPI image, starts PostgreSQL, and applies the Alembic
migration before starting the API. The second command loads one demo store, two
aisles, and four sample products with English and Arabic names. You can run it
again without duplicating records or overwriting edited sample data.

Open [API docs](http://127.0.0.1:8000/docs) or check readiness:

```sh
curl -fsS http://127.0.0.1:8000/health
```

The API binds to localhost. Set `QAREEB_API_PORT` to use a different host port.
Compose uses local development credentials and keeps PostgreSQL data in a named
volume. Run `docker compose down` to stop the stack and retain the data.

The customer and staff apps are still scaffolds.
