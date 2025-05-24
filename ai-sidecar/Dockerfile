FROM python:3.11-slim-bookworm

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY pyproject.toml ./
RUN pip install --no-cache-dir -e ".[dev]" 2>/dev/null || pip install --no-cache-dir .

# Copy application code
COPY src ./src

ENV CLOUDNOTE_HOST=0.0.0.0
ENV CLOUDNOTE_PORT=3002
EXPOSE 3002

CMD ["python", "-m", "cloudnote_ai.main"]
