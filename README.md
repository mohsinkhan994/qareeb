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

This initial scaffold contains directories and placeholders. Application code and dependency manifests will be added as each part is implemented.
