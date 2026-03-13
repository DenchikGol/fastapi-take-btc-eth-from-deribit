#!/bin/bash

if [ -z "$(ls -A /app/alembic/versions/*.py 2>/dev/null)" ]; then
    echo "No migration files found. Generating initial migration..."
    alembic revision --autogenerate -m "initial migration"
else
    echo "Migration files found."
fi

echo "Applying migrations..."
alembic upgrade head

exec supervisord -c /etc/supervisor/conf.d/supervisord.conf