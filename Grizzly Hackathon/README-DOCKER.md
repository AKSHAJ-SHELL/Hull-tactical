# Docker Testing Setup (Temporary)

This Docker setup is **only for testing**. It will be removed when migrating to Flask backend.

## Quick Start

```bash
# Start database
docker-compose up -d db

# Stop database
docker-compose down

# Remove everything (including data)
docker-compose down -v
```

## Connection String

- **From host machine** (your Python code): `postgresql://grizzly_user:grizzly_password@localhost:5432/grizzly_db`
- **From Docker container** (if running API in Docker): `postgresql://grizzly_user:grizzly_password@db:5432/grizzly_db`

## Testing the Connection

```bash
# Check if database is running
docker-compose ps

# View database logs
docker-compose logs -f db

# Connect to database directly
docker-compose exec db psql -U grizzly_user -d grizzly_db
```

## To Remove Later

When switching to Flask backend:

1. Delete `docker-compose.yml`
2. Delete `README-DOCKER.md`
3. Remove database-related env vars from `.env.example` (optional - Flask can use same config)
4. That's it! Flask can connect to the same PostgreSQL database.

**Note**: The database models and connection logic stay the same - only the framework (FastAPI → Flask) changes.

