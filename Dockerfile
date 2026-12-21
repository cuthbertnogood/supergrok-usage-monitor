FROM python:3.12-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY grok_usage.py main.py ./

# Non-root user (optional, but recommended)
RUN useradd -m -u 1000 botuser && chown -R botuser:botuser /app
USER botuser

# Default: polling. Override with WEBHOOK_URL for webhook mode.
ENV PYTHONUNBUFFERED=1

CMD ["python", "main.py"]
