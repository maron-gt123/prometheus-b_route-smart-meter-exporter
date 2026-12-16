FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    CONFIG_FILE=/app/config/config.yaml

WORKDIR /app

# Dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Application
COPY src/ ./src/

# External configuration mount point
RUN mkdir -p /app/config

# Non-root execution
RUN useradd --system --uid 10001 --no-create-home exporter

USER 10001

EXPOSE 9107

CMD ["python", "-u", "src/main.py"]
