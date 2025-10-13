#!/bin/bash
# Docker startup script for the chatbot application

set -e  # Exit on error

echo "🐳 Starting Chatbot Application in Docker..."

# Wait for PostgreSQL to be ready
echo "⏳ Waiting for PostgreSQL to be ready..."
while ! pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER"; do
  echo "   Waiting for PostgreSQL..."
  sleep 2
done

echo "✅ PostgreSQL is ready!"

# Run database setup (will be idempotent)
echo "🗄️  Setting up database..."
python smart_db_setup.py

# Start the FastAPI application
echo "🚀 Starting FastAPI application..."
exec uvicorn src.api:app --host 0.0.0.0 --port 8000