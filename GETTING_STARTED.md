# 🚀 Getting Started with AI Agent Marketplace

Welcome to your AI Agent Marketplace & Orchestration Platform! This guide will help you get everything up and running.

## 📋 Prerequisites

Before you begin, make sure you have the following installed:

- **Docker & Docker Compose** - For running the development environment
- **Python 3.11+** - For backend development
- **Node.js 18+** - For frontend development
- **Git** - For version control

## 🏗️ Quick Start

### Option 1: Docker Compose (Recommended)

1. **Clone and navigate to the project:**
   ```bash
   cd agent
   ```

2. **Start all services:**
   ```bash
   docker-compose up -d
   ```

3. **Access your application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs
   - Database: localhost:5432 (postgres/postgres)

### Option 2: Manual Setup

#### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   venv\Scripts\activate
   
   # macOS/Linux
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment:**
   ```bash
   # Copy example environment file
   cp env.example .env
   
   # Edit .env with your settings
   # At minimum, update DATABASE_URL and SECRET_KEY
   ```

5. **Start PostgreSQL and Redis:**
   ```bash
   docker-compose up postgres redis -d
   ```

6. **Run database migrations:**
   ```bash
   alembic upgrade head
   ```

7. **Start the backend:**
   ```bash
   # Windows
   start.bat
   
   # macOS/Linux
   ./start.sh
   ```

#### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Set up environment:**
   ```bash
   # Copy example environment file
   cp env.example .env.local
   
   # Edit .env.local with your settings
   ```

4. **Start the frontend:**
   ```bash
   npm run dev
   ```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```bash
# Required
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/agent_marketplace
SECRET_KEY=your-super-secret-key-change-in-production

# Optional but recommended
OPENAI_API_KEY=your-openai-api-key
STRIPE_SECRET_KEY=your-stripe-secret-key
```

#### Frontend (.env.local)
```bash
NEXT_PUBLIC_API_URL=http://localhost:8000
NODE_ENV=development
```

### Database Configuration

The default database configuration:
- **Host**: localhost
- **Port**: 5432
- **Database**: agent_marketplace
- **Username**: postgres
- **Password**: postgres

## 🧪 Testing Your Setup

### Backend Health Check
```bash
curl http://localhost:8000/health
# Expected: {"status": "healthy"}
```

### Frontend Check
Visit http://localhost:3000 to see your landing page.

### API Documentation
Visit http://localhost:8000/docs to explore the interactive API documentation.

## 📚 Project Structure

```
agent/
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/           # API endpoints
│   │   ├── core/          # Configuration, security, logging
│   │   ├── db/            # Database models and sessions
│   │   ├── models/        # SQLAlchemy models
│   │   └── schemas/       # Pydantic schemas
│   ├── alembic/           # Database migrations
│   └── requirements.txt   # Python dependencies
├── frontend/               # Next.js frontend
│   ├── app/               # App router pages
│   ├── components/        # React components
│   └── package.json       # Node.js dependencies
├── docker-compose.yml      # Development environment
└── README.md              # Project overview
```

## 🚀 What's Next?

Now that you have the basic infrastructure running, you can:

1. **Explore the API** at http://localhost:8000/docs
2. **Browse the frontend** at http://localhost:3000
3. **Create your first user** using the `/auth/register` endpoint
4. **Start building AI agents** using the agent framework
5. **Implement OAuth integrations** for external services

## 🐛 Troubleshooting

### Common Issues

#### Backend won't start
- Check if PostgreSQL is running: `docker-compose ps`
- Verify database connection: Check DATABASE_URL in .env
- Check logs: `docker-compose logs backend`

#### Frontend won't start
- Verify Node.js version: `node --version` (should be 18+)
- Clear npm cache: `npm cache clean --force`
- Delete node_modules and reinstall: `rm -rf node_modules && npm install`

#### Database connection issues
- Ensure PostgreSQL container is running: `docker-compose ps postgres`
- Check database logs: `docker-compose logs postgres`
- Verify database credentials in .env

#### Port conflicts
- Check if ports 3000, 8000, or 5432 are already in use
- Stop conflicting services or change ports in docker-compose.yml

### Getting Help

- Check the logs: `docker-compose logs [service-name]`
- Verify all services are running: `docker-compose ps`
- Ensure environment variables are set correctly
- Check the API documentation at http://localhost:8000/docs

## 🎉 You're Ready!

Your AI Agent Marketplace is now running! You can start building and customizing your platform. The foundation includes:

- ✅ User authentication and management
- ✅ AI agent marketplace structure
- ✅ Workflow orchestration framework
- ✅ API integration system
- ✅ Billing and subscription management
- ✅ Beautiful, responsive frontend

Happy building! 🚀
