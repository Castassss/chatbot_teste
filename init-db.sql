-- Initialize the database with proper permissions
-- This script runs automatically when the PostgreSQL container starts

-- Create the database (already done by POSTGRES_DB env var)
-- CREATE DATABASE digital_twin;

-- Grant all privileges to the user (already done by POSTGRES_USER env var)
-- GRANT ALL PRIVILEGES ON DATABASE digital_twin TO chatbot_user;

-- Connect to digital_twin database and create the profiles table
\c digital_twin;

-- Create profiles table
CREATE TABLE IF NOT EXISTS profiles (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) UNIQUE NOT NULL,
    idade INTEGER,
    formacao JSONB,
    experiencia JSONB,
    habilidades JSONB,
    objetivos TEXT,
    hobbies JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_profiles_nome ON profiles(nome);
CREATE INDEX IF NOT EXISTS idx_profiles_idade ON profiles(idade);

-- Grant table permissions
GRANT ALL PRIVILEGES ON TABLE profiles TO chatbot_user;
GRANT USAGE, SELECT ON SEQUENCE profiles_id_seq TO chatbot_user;