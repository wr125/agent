@echo off
echo 🚀 Starting AI Agent Marketplace Backend...

echo ⏳ Waiting for database to be ready...
:wait_loop
timeout /t 1 /nobreak >nul
echo Checking database connection...
python -c "import psycopg2; psycopg2.connect('postgresql://postgres:postgres@localhost:5432/agent_marketplace')" 2>nul
if errorlevel 1 (
    echo Database is unavailable - sleeping
    goto wait_loop
)

echo ✅ Database is ready!

echo 🔄 Running database migrations...
alembic upgrade head

echo ✅ Migrations completed!

echo 🚀 Starting FastAPI server...
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
