# Stage 1: Builder (Installs dependencies and compiles packages)
FROM python:3.11-slim as builder

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends gcc python3-dev

COPY app/requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Stage 2: Runner (Lightweight final image, no compilers)
FROM python:3.11-slim as runner

WORKDIR /app

# Copies dependencies installed in the previous stage
COPY --from=builder /root/.local /root/.local
COPY app/ .

ENV PATH=/root/.local/bin:$PATH

# Defines default environment variables
ENV DB_HOST=db
ENV DB_PORT=5432
ENV DB_NAME=valencia_data

CMD ["python", "pipeline.py"]