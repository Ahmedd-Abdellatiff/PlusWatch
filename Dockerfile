# =====================================
# Stage 1: Builder
# =====================================

FROM python:3.12-slim-bookworm AS builder

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependency definition
COPY requirements.txt .

# Install production dependencies
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# Copy application source code
COPY app/ ./app/


# =====================================
# Stage 2: Runtime
# =====================================

FROM gcr.io/distroless/cc-debian12:nonroot AS runtime

ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Copy required system libraries
COPY --from=builder /usr/lib/x86_64-linux-gnu/libz.so.1* /usr/lib/x86_64-linux-gnu/

COPY --from=builder /usr/lib/x86_64-linux-gnu/libffi.so.8* /usr/lib/x86_64-linux-gnu/

# Copy Python runtime from builder
COPY --from=builder /usr/local/ /usr/local/

# Copy installed dependencies
COPY --from=builder /install/ /usr/local/

# Copy application
COPY --from=builder --chown=nonroot:nonroot /app/app/ ./app/

# Run as non-root
USER nonroot

EXPOSE 8000

CMD ["/usr/local/bin/python3.12", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]