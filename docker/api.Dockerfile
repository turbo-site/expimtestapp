FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    EXPIM_DB_PATH=/app/backend/data/expim.sqlite

WORKDIR /app

COPY backend/requirements.txt ./backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt

COPY docs/schema.sql ./docs/schema.sql
COPY backend ./backend

RUN mkdir -p /app/backend/data

EXPOSE 8001

CMD ["uvicorn", "app:app", "--app-dir", "backend", "--host", "0.0.0.0", "--port", "8001"]
