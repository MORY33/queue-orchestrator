#!/bin/sh
set -e

echo "Running Alembic migrations..."

# If tables exist but alembic_version doesn't (legacy create_all DB),
# stamp at current head so Alembic knows the schema is already in place.
PYTHONPATH=/app python - <<'EOF'
import os
from sqlalchemy import create_engine, text

engine = create_engine(os.environ["DATABASE_URL_SYNC"])
has_alembic = False
has_tables = False

with engine.connect() as conn:
    try:
        conn.execute(text("SELECT 1 FROM alembic_version LIMIT 1"))
        has_alembic = True
    except Exception:
        conn.rollback()

    if not has_alembic:
        try:
            conn.execute(text("SELECT 1 FROM queues LIMIT 1"))
            has_tables = True
        except Exception:
            conn.rollback()

if not has_alembic and has_tables:
    import subprocess, sys
    print("Existing DB without Alembic history — stamping at head...")
    result = subprocess.run(
        ["alembic", "stamp", "head"],
        env={**os.environ, "PYTHONPATH": "/app"},
    )
    sys.exit(result.returncode)
EOF

PYTHONPATH=/app alembic upgrade head

echo "Starting API server..."
exec "$@"
