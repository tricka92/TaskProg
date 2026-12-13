FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TASKPROG_ENV=production \
    TASKPROG_HOST=0.0.0.0 \
    TASKPROG_PORT=5000 \
    TASKPROG_DEBUG=false

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    gnupg \
    unixodbc \
    unixodbc-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt

COPY . .

RUN mkdir -p /app/instance/logs /app/instance/reports

EXPOSE 5000

CMD ["python", "main.py"]
