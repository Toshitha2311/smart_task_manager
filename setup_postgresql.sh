#!/bin/bash

echo "=== PostgreSQL Setup Script for macOS ==="
echo ""

echo "Option 1: Install PostgreSQL using official installer"
echo "1. Download PostgreSQL from: https://www.postgresql.org/download/macosx/"
echo "2. Run the downloaded .dmg file"
echo "3. Follow the installation wizard"
echo "4. Set password for 'postgres' user (remember it!)"
echo ""

echo "Option 2: Install using MacPorts (if you have it)"
echo "sudo port install postgresql16-server"
echo "sudo port select postgresql postgresql16"
echo "sudo mkdir -p /opt/local/var/db/postgresql16/defaultdb"
echo "sudo chown postgres:postgres /opt/local/var/db/postgresql16/defaultdb"
echo "sudo su postgres -c '/opt/local/lib/postgresql16/bin/initdb -D /opt/local/var/db/postgresql16/defaultdb'"
echo ""

echo "After installation, run these commands:"
echo ""
echo "# Start PostgreSQL service"
echo "pg_ctl -D /usr/local/var/postgres start"
echo "   OR"
echo "brew services start postgresql  # if using Homebrew"
echo ""

echo "# Create database"
echo "createdb task_manager"
echo ""

echo "# Create schema (run this command):"
echo "psql -d task_manager -f schema.sql"
echo ""

echo "# Test connection"
echo "psql -d task_manager -c \"\\dt\""
echo ""

echo "=== Environment Setup ==="
echo "Copy .env.example to .env and update DATABASE_URL:"
echo "cp .env.example .env"
echo ""
echo "Update DATABASE_URL in .env with your actual password:"
echo "DATABASE_URL=postgresql://postgres:YOUR_PASSWORD@localhost:5432/task_manager"
echo ""

echo "=== Python Dependencies Fix ==="
echo "Since psycopg2-binary failed, use psycopg instead:"
echo "pip install psycopg"
echo "pip install psycopg-binary  # if needed"
echo ""

echo "=== Alternative: Use SQLite (simpler) ==="
echo "If PostgreSQL setup is too complex, you can use SQLite:"
echo "DATABASE_URL=sqlite:///task_manager.db"
echo "pip install sqlalchemy"
