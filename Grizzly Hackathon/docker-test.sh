#!/bin/bash
# Quick script to start/stop test database

case "$1" in
  start)
    echo "Starting PostgreSQL test database..."
    docker-compose up -d db
    echo "Database running on localhost:5432"
    echo "Connection string: postgresql://grizzly_user:grizzly_password@localhost:5432/grizzly_db"
    ;;
  stop)
    echo "Stopping PostgreSQL test database..."
    docker-compose down
    ;;
  logs)
    docker-compose logs -f db
    ;;
  clean)
    echo "Removing database and volumes..."
    docker-compose down -v
    echo "All data removed!"
    ;;
  status)
    docker-compose ps
    ;;
  *)
    echo "Usage: $0 {start|stop|logs|clean|status}"
    echo ""
    echo "Commands:"
    echo "  start   - Start the database container"
    echo "  stop    - Stop the database container"
    echo "  logs    - View database logs"
    echo "  clean   - Remove database and all data"
    echo "  status  - Show container status"
    exit 1
    ;;
esac

