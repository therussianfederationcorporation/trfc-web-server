# TRFC Web Server

<p align="center">
  <!-- Replace the src below with your own image (e.g. commit readme-banner.png next to this README and set src="./readme-banner.png"). -->
  <img
    src="https://via.placeholder.com/960x280/0d1117/58a6ff?text=TRFC+Web+Server+%E2%80%94+Replace+with+your+banner"
    alt="TRFC Web Server — replace this placeholder with your project image"
    width="960"
  />
</p>

Backend API for **The Russian Federation Corporation** web presence: a production-oriented [FastAPI](https://fastapi.tiangolo.com/) service with **JWT authentication**, a **generic form submission** endpoint backed by **MongoDB**, automated tests, static analysis, and a repeatable local and deployment workflow.

---

## Table of contents

- [What this project does](#what-this-project-does)
- [Requirements](#requirements)
- [Quick start](#quick-start)
- [Configuration](#configuration)
- [Running the API](#running-the-api)
- [API overview](#api-overview)
- [MongoDB: local and production](#mongodb-local-and-production)
- [Development workflow](#development-workflow)
- [Testing](#testing)
- [Quality gates (lint, types, coverage)](#quality-gates-lint-types-coverage)
- [Operations and maintenance](#operations-and-maintenance)
- [Security notes](#security-notes)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)
- [License](#license)

---

## What this project does

- **Authenticated users:** Register with username, email, and password; log in with **either** username or email plus password; receive a **JWT** for subsequent requests. Passwords are hashed with **bcrypt**.
- **Current user profile:** Authenticated clients can retrieve the signed-in user’s public profile.
- **Public form intake:** An **unauthenticated** endpoint accepts arbitrary JSON field key/value payloads (suitable for contact or custom forms) and persists them with an optional form name and timestamp.
- **Persistence:** All application data is stored in **MongoDB** via the async **Motor** driver.
- **Observability-friendly defaults:** Health endpoint for load balancers and orchestration; OpenAPI documentation is served automatically by FastAPI.

This service is intended to sit behind a reverse proxy (or API gateway) in production, with secrets and database connectivity supplied by the environment.

---

## Requirements

- **Python** 3.11 or newer (3.12 is routinely used in development).
- **MongoDB** reachable at the URL you configure (local instance, Docker, or managed Atlas-compatible URI).
- **Docker** (optional but recommended) if you use the bundled Compose file to run MongoDB locally.

---

## Quick start

1. **Clone** the repository and enter the project directory.

2. **Create a virtual environment and install dependencies** (editable install with development tools):

   ```bash
   make build
   ```

   This creates a `.venv`, upgrades `pip`, and runs `pip install -e ".[dev]"` so the application and test/lint/type-check tools are available.

3. **Configure environment variables.** Copy the example file and edit values:

   ```bash
   cp .env.example .env
   ```

   At minimum, set a strong **`JWT_SECRET_KEY`** and confirm **`MONGODB_URL`** and **`MONGODB_DATABASE`** match your MongoDB deployment.

4. **Start MongoDB** if you rely on the local container:

   ```bash
   make mongo-up
   ```

   Ensure the host and port in `MONGODB_URL` match where MongoDB listens (defaults assume a standard local port).

5. **Run the API:**

   ```bash
   make run
   ```

   The application listens on **port 8000** on all interfaces (`0.0.0.0`) with reload enabled for development.

6. **Open the interactive docs:** visit `/docs` (Swagger UI) or `/redoc` on your server base URL to explore and try endpoints.

---

## Configuration

Configuration is read from **environment variables** and, when present, an **`.env`** file in the working directory (via Pydantic Settings). Values below list the typical variable names; see `.env.example` for the canonical list and defaults.

| Variable | Purpose |
|----------|---------|
| `MONGODB_URL` | MongoDB connection URI (e.g. local single node or Atlas SRV string). |
| `MONGODB_DATABASE` | Database name used for collections. |
| `JWT_SECRET_KEY` | **Required.** Secret used to sign JWT access tokens. Must be non-empty; use a long random value in production. |
| `JWT_ALGORITHM` | Signing algorithm (default `HS256`). |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Lifetime of issued access tokens in minutes. |

**Production:** inject secrets via your orchestrator or secrets manager; avoid committing `.env` (it should remain ignored by version control). Rotate `JWT_SECRET_KEY` only with a clear plan: existing tokens become invalid immediately after rotation.

---

## Running the API

- **Development (Makefile):** `make run` runs Uvicorn with `--reload` so code changes restart the process.
- **Manual Uvicorn:** after installing the package, you can run Uvicorn against the ASGI app object exposed by the application module (see FastAPI/Uvicorn documentation for the exact module path you deploy).

Bind address and port can be adjusted in the `Makefile` `run` target or your process manager if you do not use Make.

---

## API overview

All paths are relative to your deployment base URL (e.g. `http://localhost:8000` during local development).

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `GET` | `/health` | No | Liveness-style response for monitoring. |
| `POST` | `/auth/register` | No | Create an account (username, email, password). |
| `POST` | `/auth/login` | No | Obtain a JWT; send **either** `username` or `email` with `password`. |
| `GET` | `/auth/me` | Bearer JWT | Return the current user’s public fields. |
| `POST` | `/forms/submit` | No | Store a JSON body with `fields` (object) and optional `form_name`. |

**Interactive documentation:** FastAPI exposes OpenAPI at `/openapi.json` and Swagger UI at `/docs`. Prefer these for exact request/response schemas and to try authenticated routes with a Bearer token.

**CORS:** If a browser-based frontend on another origin calls this API, configure CORS at the reverse proxy or add application-level CORS middleware as your deployment requires (not duplicated here so security policy stays explicit per environment).

---

## MongoDB: local and production

- **Local development:** The repository includes a Compose definition to run a recent **MongoDB 7** image with a persistent volume and a health check. Use `make mongo-up` to start it, and point `MONGODB_URL` at that instance.
- **Production:** Set `MONGODB_URL` to your provider’s URI (including authentication and TLS options as query parameters or SRV records). No code changes are required when switching from local to hosted MongoDB as long as the URI and database name are correct.

Indexes for unique usernames and emails, and for form submissions, are ensured at application startup.

---

## Development workflow

Typical loop:

1. Pull latest changes and ensure your virtual environment matches current dependencies (`make build` after dependency changes).
2. Run MongoDB (local container or remote dev cluster).
3. Export or load `.env` with dev-safe secrets.
4. Run `make run` and exercise `/docs`.
5. Before pushing: `make validate` (see below).

The `Makefile` encodes the canonical commands so CI and local machines stay aligned.

---

## Testing

- **Unit tests** cover security helpers, configuration validation, schemas, and services (with mocks where appropriate).
- **Integration tests** exercise HTTP endpoints against a **real MongoDB** connection using the same environment variables as the app (defaulting to a dedicated test database name when using the Makefile exports).

**Important:** `make test` expects MongoDB to be **reachable** at `MONGODB_URL`. If the database is unavailable, integration tests may be skipped and **coverage can fall below** the configured threshold. Start MongoDB first (for example with `make mongo-up`), then run tests.

```bash
make test
```

Coverage is enforced with a **minimum percentage** (see `pyproject.toml`) so regressions in untested code are caught in CI or pre-merge checks.

---

## Quality gates (lint, types, coverage)

| Command | Purpose |
|---------|---------|
| `make lint` | Ruff lint on application and test code. |
| `make format` | Apply Ruff formatter. |
| `make format-check` | Verify formatting without writing files. |
| `make test` | Pytest with coverage report and minimum coverage gate. |
| `make validate` | Lint, format check, **mypy** (strict) on the application package, then tests. |

Contributors should run `make validate` (or equivalent CI jobs) before requesting review.

---

## Operations and maintenance

- **Process management:** Run the API under **systemd**, **Kubernetes**, or a platform-as-a-service using the same environment variables as development. Use multiple workers only if you understand shared state: JWT validation is stateless; MongoDB is the source of truth.
- **Backups:** Back up MongoDB according to your provider (snapshots, `mongodump`, Atlas backup). Form submissions and user accounts live in the configured database.
- **Logs:** Uvicorn and FastAPI log to stdout/stderr; aggregate logs in your environment (CloudWatch, Datadog, ELK, etc.).
- **Scaling:** Scale API replicas horizontally; ensure all instances share the same `JWT_SECRET_KEY` and MongoDB URI. Sticky sessions are not required for JWT-based auth.
- **Upgrades:** Pin dependency upgrades in pull requests; run `make validate` and smoke-test `/health` and a login flow after dependency bumps.

---

## Security notes

- Treat **`JWT_SECRET_KEY`** like a production credential. Never commit it.
- Use **TLS** in front of the API in production (terminate at the load balancer or reverse proxy).
- **Rate limiting** and **IP allowlists** are not built into the app; add them at the edge if you face abuse.
- The **form submit** route is intentionally public; monitor stored documents and consider retention policies or spam controls at the application or network layer.

---

## Troubleshooting

| Symptom | Things to check |
|---------|-----------------|
| Application exits on startup complaining about JWT | `JWT_SECRET_KEY` is missing or empty. |
| Cannot connect to MongoDB | `MONGODB_URL`, network access, TLS requirements, and whether the DB user has read/write on the target database. |
| `401` on `/auth/me` | Missing `Authorization: Bearer <token>`, expired token, wrong secret after rotation, or user deleted from the database. |
| Tests fail coverage or skip heavily | MongoDB not running or wrong `MONGODB_URL` for tests. |
| `409` on register | Duplicate username or email (unique indexes). |

---

## Contributing

We welcome improvements that keep the codebase small, tested, and easy to operate.

1. **Discuss** larger changes (new endpoints, auth model changes) in an issue when possible.
2. **Branch** from the default branch with a descriptive name.
3. **Develop** with `make run` and MongoDB available; add or update tests for new behavior.
4. **Run** `make validate` before opening a pull request.
5. **Describe** your pull request in complete sentences: what changed, why, and any operational notes (new env vars, migration steps).
6. Keep commits focused; avoid unrelated formatting or dependency churn in the same change as a feature fix.

Code review will consider correctness, security, test coverage, and clarity for future maintainers.

---

## License

See the `LICENSE` file in this repository for terms under which the project is distributed.
