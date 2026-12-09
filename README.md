# PlusWatch — a website monitoring system

A website monitoring system built with Python, FastAPI, and PostgreSQL.

PlusWatch allows users to register websites and monitor their availability. The worker checks registered websites, tracks their status and response time, and stores monitoring results in PostgreSQL.

The application runs using Docker Compose and is also deployed to Kubernetes.

```text
             ┌──────────────┐
 browser ───▶│     API      │──────┐
             │   FastAPI    │      │
             └──────────────┘      ▼
                              ┌───────────┐
             ┌──────────────┐ │           │
             │    Worker    │▶│ PostgreSQL│
             │ Website      │ │           │
             │ Monitoring   │ └───────────┘
             └──────┬───────┘
                    │
                    ▼
              External Websites
```

The API and Worker use the same application image with different commands.

## Quick start

Requirements: Docker, Docker Compose, and Make.

```bash
make install   # install dependencies
make check     # run tests and security checks
make up        # start the application on localhost:8000

curl -X POST http://localhost:8000/websites/ \
  -H "Content-Type: application/json" \
  -d '{"name":"Example","url":"https://example.com"}'

make logs      # watch application logs
make clean     # stop containers and clean up
```

Open the API documentation:

http://localhost:8000/docs

## Kubernetes

PlusWatch is also deployed to a Kubernetes cluster.

The deployment includes:

- API Deployment (1 replica)
- Worker Deployment (1 replica)
- PostgreSQL StatefulSet (1 replica)
- API Service (NodePort)
- Database Headless Service
- Persistent Volume Claim (1Gi)
- Kubernetes Secret for database credentials
- Liveness and Readiness Probes
- CPU and Memory requests and limits

Deploy the resources:

```bash
kubectl apply -f kubernetes/namespace.yaml
kubectl apply -f kubernetes/secret.yaml
kubectl apply -f kubernetes/db-service.yaml
kubectl apply -f kubernetes/db-statefulset.yaml
kubectl apply -f kubernetes/api-service.yaml
kubectl apply -f kubernetes/api-deployment.yaml
kubectl apply -f kubernetes/worker-deployment.yaml
```

Check the deployment:

```bash
kubectl get pods -n pluswatch
kubectl get services -n pluswatch
kubectl get pvc -n pluswatch
```

Access the API using port forwarding:

```bash
kubectl port-forward -n pluswatch service/api 8000:8000
```

API documentation: http://localhost:8000/docs

## Configuration

The application uses environment variables for its runtime configuration.

| Variable | Value in Kubernetes | Purpose |
|---|---|---|
| `DATABASE_URL` | From `db-secrets` | PostgreSQL connection URL |
| `CHECK_INTERVAL` | `60` | Time between monitoring checks |
| `REQUEST_TIMEOUT` | `10` | HTTP request timeout |

Database credentials are provided through Kubernetes Secrets and are not stored in the README.

## Endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| `GET` | `/health` | Application health check |
| `GET` | `/websites/` | Retrieve registered websites |
| `POST` | `/websites/` | Register a website |
| `GET` | `/websites/{id}` | Retrieve website details |
| `DELETE` | `/websites/{id}` | Delete a website |
| `GET` | `/docs` | Interactive API documentation |

## Technologies

Python · FastAPI · PostgreSQL · SQLAlchemy · Docker · Docker Compose · Kubernetes · GitHub Container Registry

## Author

Ahmed AbdelLatif