# Makefile for RUMI - Roommate Expense Tracker

.PHONY: help install dev-start dev-stop prod-start prod-stop logs test clean docker-build docker-push migrate backup restore

# Default target
help:
	@echo "RUMI - Available Commands:"
	@echo ""
	@echo "Development:"
	@echo "  make install        - Install all dependencies"
	@echo "  make update-ip      - Auto-detect and update frontend API URL"
	@echo "  make dev-start      - Start development environment with Docker"
	@echo "  make dev-stop       - Stop development environment"
	@echo "  make logs           - View logs from all services"
	@echo "  make test           - Run all tests"
	@echo ""
	@echo "Production:"
	@echo "  make prod-start     - Start production environment"
	@echo "  make prod-stop      - Stop production environment"
	@echo "  make docker-build   - Build Docker images"
	@echo "  make docker-push    - Push images to registry"
	@echo ""
	@echo "Database:"
	@echo "  make migrate        - Run database migrations"
	@echo "  make backup         - Backup database"
	@echo "  make restore        - Restore database from backup"
	@echo ""
	@echo "Utilities:"
	@echo "  make clean          - Clean up containers and volumes"
	@echo "  make shell-backend  - Access backend shell"
	@echo "  make shell-db       - Access database shell"

# Development setup
install:
	@echo "Setting up environment files..."
	@if [ ! -f .env ]; then cp .env.example .env; echo "Created .env file"; fi
	@if [ ! -f backend/.env ]; then cp backend/.env.example backend/.env; echo "Created backend/.env"; fi
	@if [ ! -f frontend/.env ]; then cp frontend/.env.example frontend/.env; echo "Created frontend/.env"; fi
	@echo "✅ Environment files created. Please update them with your configuration."

# Auto-detect and update IP address
update-ip:
	@echo "🔍 Auto-detecting current IP address..."
	@cd frontend && bash update-api-url.sh
	@echo "✅ Frontend API URL updated!"
	@echo "   Backend CORS will auto-detect on startup"
	@echo "   Restart servers if already running"

# Development commands
dev-start:
	@echo "🚀 Starting development environment..."
	docker-compose up -d
	@echo "✅ Services started!"
	@echo "Frontend: http://localhost:5173"
	@echo "Backend:  http://localhost:5000"
	@echo "Database: localhost:5432"

dev-stop:
	@echo "Stopping development environment..."
	docker-compose down

dev-rebuild:
	@echo "Rebuilding and starting development environment..."
	docker-compose up -d --build

logs:
	docker-compose logs -f

logs-backend:
	docker-compose logs -f backend

logs-frontend:
	docker-compose logs -f frontend

logs-db:
	docker-compose logs -f db

# Production commands
prod-start:
	@echo "🚀 Starting production environment..."
	docker-compose -f docker-compose.prod.yml up -d
	@echo "✅ Production services started!"

prod-stop:
	@echo "Stopping production environment..."
	docker-compose -f docker-compose.prod.yml down

prod-logs:
	docker-compose -f docker-compose.prod.yml logs -f

# Docker build and push
docker-build:
	@echo "Building Docker images..."
	docker build -t rumi-backend:latest ./backend
	docker build -t rumi-frontend:latest ./frontend
	@echo "✅ Images built successfully!"

docker-push:
	@echo "Pushing images to registry..."
	docker tag rumi-backend:latest ghcr.io/${GITHUB_REPOSITORY}/backend:latest
	docker tag rumi-frontend:latest ghcr.io/${GITHUB_REPOSITORY}/frontend:latest
	docker push ghcr.io/${GITHUB_REPOSITORY}/backend:latest
	docker push ghcr.io/${GITHUB_REPOSITORY}/frontend:latest
	@echo "✅ Images pushed successfully!"

# Testing
test:
	@echo "Running backend tests..."
	docker-compose exec backend pytest
	@echo "✅ Tests completed!"

test-coverage:
	@echo "Running tests with coverage..."
	docker-compose exec backend pytest --cov=app --cov-report=html
	@echo "✅ Coverage report generated in backend/htmlcov/"

test-local:
	@echo "Running tests locally (requires Python venv)..."
	cd backend && source venv/bin/activate && pytest

lint:
	@echo "Running linters..."
	docker-compose exec frontend npm run lint
	@echo "✅ Linting completed!"

# Database operations
migrate:
	@echo "Running database migrations..."
	docker-compose exec backend bash -c "cd migrations && alembic upgrade head"
	@echo "✅ Migrations completed!"

migrate-create:
	@echo "Creating new migration..."
	@read -p "Migration message: " msg; \
	docker-compose exec backend bash -c "cd migrations && alembic revision --autogenerate -m '$$msg'"

backup:
	@echo "Backing up database..."
	@mkdir -p backups
	docker-compose exec db pg_dump -U rumi rumi_db > backups/backup_$(shell date +%Y%m%d_%H%M%S).sql
	@echo "✅ Database backed up to backups/"

restore:
	@echo "⚠️  This will restore the database from backup!"
	@read -p "Backup file name: " file; \
	cat backups/$$file | docker-compose exec -T db psql -U rumi rumi_db
	@echo "✅ Database restored!"

# Shell access
shell-backend:
	docker-compose exec backend bash

shell-frontend:
	docker-compose exec frontend sh

shell-db:
	docker-compose exec db psql -U rumi -d rumi_db

# Cleanup
clean:
	@echo "⚠️  This will remove all containers and volumes!"
	@read -p "Are you sure? [y/N] " confirm; \
	if [ "$$confirm" = "y" ] || [ "$$confirm" = "Y" ]; then \
		docker-compose down -v; \
		echo "✅ Cleanup completed!"; \
	else \
		echo "Cancelled."; \
	fi

clean-images:
	@echo "Removing Docker images..."
	docker rmi rumi-backend rumi-frontend || true
	@echo "✅ Images removed!"

# Status
status:
	@echo "Docker Compose Status:"
	docker-compose ps
	@echo ""
	@echo "Resource Usage:"
	docker stats --no-stream

# Update dependencies
update-backend:
	docker-compose exec backend pip install --upgrade -r requirements.txt
	docker-compose restart backend

update-frontend:
	docker-compose exec frontend npm update
	docker-compose restart frontend
