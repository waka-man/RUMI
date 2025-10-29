# RUMI - Roommate Expense Tracker

A Progressive Web App (PWA) for tracking and splitting expenses with roommates.

## Features

- **Household Management**: Create and join households with invite codes
- **Expense Tracking**: Add, view, and approve expenses
- **Approval Workflow**: All roommates must approve expenses and changes
- **Balance Calculation**: Automatic calculation of who owes whom
- **Smart Settlements**: Minimized transaction suggestions
- **Autocomplete**: Reuse expense names from history
- **Secure Authentication**: JWT-based auth with refresh tokens
- **Mobile Responsive**: Works great on all devices

## Tech Stack

### Backend
- **Framework**: Flask 3.0.0
- **Database**: PostgreSQL
- **ORM**: SQLAlchemy 2.0.23
- **Authentication**: Flask-JWT-Extended 4.6.0
- **Migrations**: Alembic

### Frontend
- **Framework**: React 19.1.1
- **Build Tool**: Vite 7.1.10
- **Routing**: React Router
- **State Management**: Zustand
- **HTTP Client**: Axios
- **PWA**: vite-plugin-pwa + Workbox

## Prerequisites

- Python 3.12+
- Node.js 18+
- PostgreSQL 14+

**OR**

- Docker 24.0+ and Docker Compose 2.20+ (recommended for quick setup)

## Quick Start with Docker 🐳

The fastest way to get RUMI running:

```bash
# Clone the repository
git clone <repository-url>
cd RUMI

# Copy environment file and configure
cp .env.example .env

# Start all services (backend, frontend, database)
docker-compose up -d

# View logs
docker-compose logs -f
```

**That's it!** The application will be available at:
- Frontend: http://localhost:5173
- Backend API: http://localhost:5000
- Database: localhost:5432

For detailed Docker instructions, see [DOCKER.md](DOCKER.md)

## Manual Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd RUMI
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
# Create a .env file or set these variables:
# DATABASE_URL=postgresql://username:password@localhost:5432/rumi_db
# JWT_SECRET_KEY=your-secret-key-here

# Create PostgreSQL database
createdb rumi_db

# Run migrations
cd migrations
alembic upgrade head
cd ..

# Start the backend server
python run.py
```

The backend will run on http://localhost:5000

### 3. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment variables (already set in .env)
# VITE_API_URL=http://localhost:5000/api

# Start the development server
npm run dev
```

The frontend will run on http://localhost:5173

## Usage

1. **Register**: Create an account with username, email, and password
2. **Create/Join Household**: 
   - Create a new household and share the invite code
   - Or join an existing household with an invite code
3. **Add Expenses**: 
   - Select household
   - Choose who paid
   - Enter amount and expense name (with autocomplete)
   - Add optional description and category
4. **Approve Expenses**: View and approve expenses added by roommates
5. **Check Balances**: See who owes whom and settlement suggestions

## Database Schema

### Users
- id, username, email, password_hash, created_at

### Households
- id, name, invite_code, created_at

### HouseholdMembers
- id, household_id, user_id, joined_at

### Expenses
- id, household_id, payer_id, amount, name, description, category, date, status, created_at

### ExpenseApprovals
- id, expense_id, user_id, approved, approved_at

### LineItems
- id, household_id, name, last_used

### Settlements
- id, household_id, from_user_id, to_user_id, amount, settled, settled_at, created_at

## API Endpoints

### Authentication
- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh access token
- `GET /api/auth/me` - Get current user

### Households
- `POST /api/households` - Create household
- `POST /api/households/join` - Join household
- `GET /api/households` - Get user's households
- `GET /api/households/:id/members` - Get household members
- `POST /api/households/:id/leave` - Leave household

### Expenses
- `POST /api/expenses` - Create expense
- `GET /api/expenses` - Get expenses (optional household filter)
- `POST /api/expenses/:id/approve` - Approve expense
- `GET /api/expenses/line-items/:household_id` - Get line items for autocomplete

### Settlements
- `GET /api/settlements/:household_id/balances` - Calculate balances
- `GET /api/settlements/:household_id` - Get settlement suggestions

## Testing

### Backend Tests

```bash
cd backend
pytest
```

**Or with Docker**:
```bash
docker-compose exec backend pytest
```

20 unit tests covering:
- User registration and authentication
- Household creation and joining
- Expense approval workflow
- Balance calculations
- Settlement suggestions

## Docker Deployment 🚀

### Development Environment
```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Production Deployment
```bash
# Use production configuration
docker-compose -f docker-compose.prod.yml up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Docker Commands
```bash
# Rebuild after code changes
docker-compose up -d --build

# Access backend shell
docker-compose exec backend bash

# Access database
docker-compose exec db psql -U rumi -d rumi_db

# Run migrations
docker-compose exec backend bash -c "cd migrations && alembic upgrade head"

# Backup database
docker-compose exec db pg_dump -U rumi rumi_db > backup.sql
```

For comprehensive Docker documentation, see [DOCKER.md](DOCKER.md)

## CI/CD Pipeline 🔄

The project includes a complete CI/CD pipeline using GitHub Actions:

### Pipeline Features
- ✅ **Automated Testing**: Backend (pytest) and Frontend (ESLint)
- ✅ **Docker Image Building**: Multi-stage builds for optimal size
- ✅ **Security Scanning**: Trivy vulnerability scanning
- ✅ **Container Registry**: Push to GitHub Container Registry
- ✅ **Automated Deployment**: Deploy to staging/production on merge

### Pipeline Stages
1. **Test** - Run unit tests with coverage reporting
2. **Build** - Create optimized Docker images
3. **Scan** - Security vulnerability scanning
4. **Deploy** - Deploy to target environment

### Triggering Workflows
```bash
# Trigger on push to main/develop
git push origin main

# Trigger on pull request
git push origin feature/my-feature
gh pr create
```

For detailed CI/CD documentation, see [CI_CD.md](CI_CD.md)

## Development Notes

- Frontend uses Zustand for state management (simpler than Redux)
- All expense changes require approval from all household members
- Balance calculation uses equal split among members
- Settlement algorithm minimizes number of transactions
- Line items are tracked for expense name autocomplete
- JWT tokens auto-refresh via Axios interceptors

## Future Enhancements

- [ ] PWA manifest and service worker configuration
- [ ] Offline support with sync
- [ ] Push notifications for pending approvals
- [ ] Expense editing (with re-approval)
- [ ] Custom split ratios (not just equal split)
- [ ] Recurring expenses
- [ ] Export data (CSV, PDF)
- [ ] Expense categories with icons
- [ ] Settlement marking and history
- [ ] User profile settings
- [ ] Dark mode

## License

MIT

## Contributors

Built with ❤️ for roommates who want to keep finances fair and simple.
