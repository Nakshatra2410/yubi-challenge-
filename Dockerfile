
FROM python:3.13-slim

WORKDIR /app

# Install pinned dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application source
COPY src ./src

ENV PYTHONPATH=/app/src
ENV PYTHONUNBUFFERED=1

EXPOSE 8000

CMD ["sh", "-c", "python -c 'from voxguard.database import create_tables; create_tables()' && uvicorn voxguard.main:app --host 0.0.0.0 --port 8000"]
