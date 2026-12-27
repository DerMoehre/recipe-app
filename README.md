# Recipe Application

This project is a recipe application developed using the following technologies:

* **Frontend:** Angular (not yet included in this repository)
* **Backend:** Python 3.12 with FastAPI, SQLAlchemy 2.0, Pydantic 2.10 (`pydantic-settings`), Alembic 1.14, Uvicorn, and psycopg 3.2
* **Database:** PostgreSQL 16 (`postgres:16-alpine` in Docker)
* **Dev / Testing Tools:** pytest 8.3, httpx 0.28 (`backend/requirements-dev.txt`)

## Folder Structure

* `backend/`
    * `alembic/`
        * `versions/`
        * `env.py`
        * `script.py.mako`
    * `app/`
        * `__init__.py`
        * `config.py`
        * `database.py`
        * `initial_setup.py`
        * `main.py`
        * `models.py`
        * `routes.py`
        * `schemas.py`
    * `alembic.ini`
    * `Dockerfile`
    * `entrypoint.sh`
    * `requirements.txt`
    * `requirements-dev.txt`
* `docker-compose.yml`
* `.env.example` (copy to `.env` for local overrides; `.env` is gitignored)
* `.gitignore`
* `README.md`

## Configuration

Settings are loaded from environment variables (and `.env` when running locally) via `backend/app/config.py` and passed into the containers by `docker-compose.yml`.

Before starting the project, copy the example environment file:

```bash
cp .env.example .env
```

| Variable | Default | Purpose |
| --- | --- | --- |
| `POSTGRES_USER` | `recipe_user` | PostgreSQL username |
| `POSTGRES_PASSWORD` | `recipe_password` | PostgreSQL password |
| `POSTGRES_DB` | `recipe_db` | PostgreSQL database name |
| `DATABASE_URL` | `postgresql+psycopg://recipe_user:recipe_password@db:5432/recipe_db` | SQLAlchemy and Alembic database connection URL |
| `CORS_ORIGINS` | `["http://localhost:4200"]` | Allowed CORS origins (configured in settings; middleware not yet wired up in `main.py`) |
| `ENABLE_DEV_ENDPOINTS` | `true` | Toggle for dev endpoints (configured in settings; not yet enforced in `main.py`) |

## Getting Started

To set up the development environment, ensure you have the following installed:

* **Docker (with Docker Compose):** For containerizing the PostgreSQL database and FastAPI backend. You can download Docker Desktop from [https://www.docker.com/products/docker-desktop/](https://www.docker.com/products/docker-desktop/).
* **Git:** For version control.

### Starting the Backend & Database (Docker Compose)

1. Navigate to the project's root directory in your terminal.
2. Create your local environment file (if you haven't already):

   ```bash
   cp .env.example .env
   ```

3. Start the database and backend services:

   ```bash
   docker compose up -d --build
   ```

   * `docker compose up`: Starts the `db` and `backend` services defined in `docker-compose.yml`. The `backend` container waits until the `db` healthcheck passes.
   * `-d`: Starts the containers in detached (background) mode.
   * `--build`: Rebuilds the Docker image for the backend.

4. On startup, `backend/entrypoint.sh` automatically runs `alembic upgrade head` before launching:

   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
   ```

   The `./backend` directory is bind-mounted into `/app`, so code changes reload automatically.

### Exposed Services & Ports

* **Backend API:** `http://localhost:8000`
  * Swagger UI: `http://localhost:8000/docs`
  * ReDoc: `http://localhost:8000/redoc`
* **PostgreSQL (from host):** `localhost:5433` (mapped to container port `5432`)
* **Docker Volume / Network:** Persistent database storage uses the `pgdata` volume on the `recipe_network` bridge network.

### Common Docker Compose Commands

```bash
# View backend logs
docker compose logs -f backend

# Stop containers (preserves database volume)
docker compose down

# Stop containers and remove database volume (resets database)
docker compose down -v
```

## Database Migrations (Alembic)

Alembic reads `sqlalchemy.url` dynamically from `get_settings().database_url` in `backend/alembic/env.py`, and migrations run automatically when the backend container starts.

To manage migrations manually while the stack is running:

```bash
# Create a new migration after model changes
docker compose exec backend alembic revision --autogenerate -m "<description>"

# Apply pending migrations
docker compose exec backend alembic upgrade head

# Check current migration revision
docker compose exec backend alembic current
```

## Development & Testing

Install development dependencies (including `pytest` and `httpx`) in a local virtual environment:

```bash
pip install -r backend/requirements-dev.txt
```

### API Overview

| Group | Prefix / Endpoints | Description |
| --- | --- | --- |
| Initial Setup | `POST /init-db`, `POST /delete-db` | Insert or delete dummy test data for development |
| Ingredients | `/ingridients/` | CRUD endpoints for ingredients *(note current route spelling)* |
| Units | `/units/` | CRUD endpoints for units |
| Tags | `/tags/` | CRUD endpoints for tags |
| Recipes | `/recipes/` | Create and read recipes |
