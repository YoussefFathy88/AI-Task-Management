#!/bin/sh
set -e

echo "Waiting for database..."
python <<'PY'
import os
import sys
import time

from sqlalchemy import create_engine, text

url = os.environ.get("DATABASE_URL")
if not url:
    print("DATABASE_URL is not set", file=sys.stderr)
    sys.exit(1)

engine = create_engine(url, pool_pre_ping=True)
deadline = time.time() + 60

while time.time() < deadline:
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        print("Database is ready")
        break
    except Exception as exc:
        print(f"Database unavailable ({exc}); retrying in 2s...")
        time.sleep(2)
else:
    print("Database did not become ready in time", file=sys.stderr)
    sys.exit(1)
PY

alembic upgrade head

if [ "${UVICORN_RELOAD:-0}" = "1" ]; then
  exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload --reload-dir /app/app
fi

exec uvicorn app.main:app --host 0.0.0.0 --port 8000
