# Qareeb (قريب)

Monorepo for the shopper web app, staff dashboard, and their shared API.

```text
backend/
  app/          FastAPI application
  migrations/   Alembic database migrations
  tests/        Backend tests
apps/
  customer/
    src/        Shopper-facing React app
  admin/
    src/        React dashboard for store staff
packages/
  shared/
    src/        TypeScript API types generated from FastAPI's OpenAPI schema
```

## Backend structure

- `backend/app/core/` owns database configuration, connections, and readiness.
- `backend/app/routers/` defines HTTP routes and maps application results to HTTP responses.
- `backend/app/schemas/` defines API request and response contracts with Pydantic.
- `backend/app/services/` contains application use cases, such as seeding the catalog.
- `backend/app/repositories/` implements database reads and writes with SQLAlchemy.
- `backend/app/models/` defines the SQLAlchemy tables shared by repositories and Alembic.

`app/main.py` wires the HTTP app and owns the database engine lifecycle.
`app/seed.py` wires the CLI use case and owns its transaction. The seed service
depends on a small catalog writer interface, which lets it run without importing
FastAPI, SQLAlchemy, or the PostgreSQL repository.

## Frontend structure

Both React apps use the same structure. App setup composes pages, pages compose
features, and app-local shared code is available to every layer.

```text
apps/{customer,admin}/src/
  main.tsx     React entry point
  app/         App shell, routing, and providers
  pages/       Route-level screens
  features/    Feature-specific components, hooks, and API queries
  shared/
    api/       API client and cross-feature request helpers
    ui/        Reusable components within the app
packages/shared/src/
               Cross-app contracts, including generated API types
```

As a feature grows, keep its components, queries, and hooks with the feature.
Move code to `shared/` when multiple features use it, and to `packages/shared/`
when both apps need it.

From the repository root, run `npm ci` once. Start either app in its own terminal:

```sh
npm run dev:customer  # http://localhost:5173
npm run dev:admin     # http://localhost:5174
```

Run `npm run typecheck` and `npm run build` from the root to check both apps.
The starter screens are in place for the first shopper and staff features.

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

## Try the product finder

With the database seeded and the customer app running, open
[the demo aisle link](http://127.0.0.1:5173/?store=demo&aisle=07). Search for
`basmati rice` or `ارز بسمتي` to find aisle `07`, shelf `A`. Products with no
stock are excluded, and the QR aisle is ranked first across matching products
and their locations. Shoppers can switch between English and right-to-left Arabic.

To try the same link on a phone on your Wi-Fi, start the customer app with
`npm run dev --workspace @qareeb/customer -- --host 0.0.0.0` and replace
`127.0.0.1` in the link with your development machine's LAN address.

A QR link uses `?store=<store code or ID>&aisle=<aisle code>`. Without a store
parameter the app uses `VITE_DEFAULT_STORE`, which defaults to `demo`. Vite
proxies `/api` to FastAPI on port `8000` locally. Set `QAREEB_API_PORT` when
starting both Compose and Vite to use a different backend port. A deployed
frontend needs the same `/api` proxy, forwarding requests to FastAPI with
the prefix removed.

To regenerate the shared TypeScript contracts, run:

```sh
npm run generate:api -- http://127.0.0.1:8000/openapi.json
```

With a development database running, run the product finder integration tests:

```sh
docker compose run --rm --no-deps -v "$PWD/backend/tests:/tests:ro" api \
  python -m unittest discover -s /tests
```
