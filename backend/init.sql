-- Initialize the agent_marketplace database
-- This script runs when the PostgreSQL container starts

-- Create the database if it doesn't exist
SELECT 'CREATE DATABASE agent_marketplace'
WHERE NOT EXISTS (SELECT FROM pg_database WHERE datname = 'agent_marketplace')\gexec

-- Connect to the agent_marketplace database
\c agent_marketplace;

-- Create extensions if they don't exist
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Note: Tables will be created by Alembic migrations when the backend starts
