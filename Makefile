.DEFAULT_GOAL := help

COMPOSE ?= docker compose
PYTHON ?= python3

VENV := .venv
BIN := $(VENV)/bin

.PHONY: help install fmt lint test check up down down-volume logs ps clean

help: ## Show this help
	@grep -E '^[a-z-]+:.*## ' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*## "}; {printf "  \033[36m%-14s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies into .venv
	$(PYTHON) -m venv $(VENV)
	$(BIN)/pip install --upgrade pip
	$(BIN)/pip install -r requirements-dev.txt

fmt: ## Auto-format code
	$(BIN)/ruff format .
	$(BIN)/ruff check --fix .

lint: ## Lint, format check, security scan
	$(BIN)/ruff check .
	$(BIN)/ruff format --check .
	$(BIN)/bandit -q -r app

test: ## Run tests
	PYTHONPATH=. $(BIN)/pytest -q

check: lint test ## Everything CI runs on code

# Compose targets below work once compose.yaml exists.

up: ## Start the full stack (db, migrate, api, worker)
	$(COMPOSE) up --build -d

down: ## Stop the stack (keeps data)
	$(COMPOSE) down

down-volume: ## Stop the stack and remove volumes
	$(COMPOSE) down -v

logs: ## Follow api + worker logs
	$(COMPOSE) logs -f api worker

ps: ## Show running services and memory usage
	$(COMPOSE) ps
	docker stats --no-stream

clean: ## Stop the stack and delete data
	$(COMPOSE) down -v