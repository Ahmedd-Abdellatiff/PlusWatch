# =========================
# Stage 1: Builder
# =========================
FROM python:3.12-slim-trixie AS builder

# Update system packages
RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependency definition
COPY requirements.txt .

# Install production dependencies
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Copy application source code
COPY app/ ./app/


# =========================
# Stage 2: Runtime
# =========================
FROM python:3.12-slim-trixie AS runtime

RUN apt-get update \
    && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Create non-root user
RUN groupadd --system app \
    && useradd --system --gid app --create-home app

# Copy installed dependencies
COPY --from=builder /install/ /usr/local/

# Copy application
COPY --from=builder --chown=app:app /app/app ./app/

USER app

EXPOSE 8000

CMD ["/usr/local/bin/python3.12", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]