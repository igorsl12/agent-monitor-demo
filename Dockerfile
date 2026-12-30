FROM python:3.12-slim

WORKDIR /app
ENV PYTHONPATH=/app/src \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt \
    && playwright install --with-deps chromium

COPY src ./src
COPY tests ./tests

EXPOSE 8000
CMD ["uvicorn", "agent_monitor.api:app", "--host", "0.0.0.0", "--port", "8000"]
