#!/bin/bash

# RUMI Quick Start Script
# This script helps you get RUMI up and running quickly

set -e

echo "=========================================="
echo "    RUMI - Roommate Expense Tracker"
echo "       Quick Start Setup Script"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is installed
echo "Checking prerequisites..."
if ! command -v docker &> /dev/null; then
    echo -e "${RED}❌ Docker is not installed${NC}"
    echo "Please install Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

if ! command -v docker-compose &> /dev/null && ! docker compose version &> /dev/null; then
    echo -e "${RED}❌ Docker Compose is not installed${NC}"
    echo "Please install Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo -e "${GREEN}✅ Docker is installed${NC}"
echo -e "${GREEN}✅ Docker Compose is installed${NC}"
echo ""

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}⚠️  .env file not found${NC}"
    echo "Creating .env file from .env.example..."
    cp .env.example .env
    echo -e "${GREEN}✅ Created .env file${NC}"
    echo ""
    echo -e "${YELLOW}⚠️  Please edit .env file with your configuration${NC}"
    echo "   Important: Update SECRET_KEY and JWT_SECRET_KEY for production!"
    echo ""
    read -p "Press Enter to continue or Ctrl+C to exit and edit .env first..."
fi

# Generate random secrets if using default values
if grep -q "your-secret-key-here-change-in-production" .env; then
    echo "Generating random SECRET_KEY..."
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i.bak "s/your-secret-key-here-change-in-production/$SECRET_KEY/" .env
    echo -e "${GREEN}✅ Generated SECRET_KEY${NC}"
fi

if grep -q "your-jwt-secret-key-here-change-in-production" .env; then
    echo "Generating random JWT_SECRET_KEY..."
    JWT_SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_hex(32))")
    sed -i.bak "s/your-jwt-secret-key-here-change-in-production/$JWT_SECRET_KEY/" .env
    echo -e "${GREEN}✅ Generated JWT_SECRET_KEY${NC}"
fi

echo ""
echo "Starting RUMI services with Docker Compose..."
echo ""

# Pull images first (faster startup)
echo "Pulling Docker images..."
docker-compose pull

# Start services
echo ""
echo "Starting services..."
docker-compose up -d

echo ""
echo "Waiting for services to be ready..."
sleep 10

# Check if services are running
if docker-compose ps | grep -q "Up"; then
    echo ""
    echo -e "${GREEN}=========================================="
    echo "  ✅ RUMI is now running!"
    echo "==========================================${NC}"
    echo ""
    echo "Access the application at:"
    echo ""
    echo -e "  Frontend:  ${GREEN}http://localhost:5173${NC}"
    echo -e "  Backend:   ${GREEN}http://localhost:5000${NC}"
    echo -e "  Database:  ${GREEN}localhost:5432${NC}"
    echo ""
    echo "Useful commands:"
    echo ""
    echo "  View logs:         docker-compose logs -f"
    echo "  Stop services:     docker-compose down"
    echo "  Restart services:  docker-compose restart"
    echo "  Run tests:         docker-compose exec backend pytest"
    echo ""
    echo "For more commands, see the Makefile or run: make help"
    echo ""
    echo -e "${YELLOW}Next steps:${NC}"
    echo "  1. Open http://localhost:5173 in your browser"
    echo "  2. Register a new account"
    echo "  3. Create a household"
    echo "  4. Start tracking expenses!"
    echo ""
else
    echo -e "${RED}❌ Services failed to start${NC}"
    echo "Check logs with: docker-compose logs"
    exit 1
fi
