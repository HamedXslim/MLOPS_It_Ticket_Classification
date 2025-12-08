# Makefile for CallCenterAI MLOps

.PHONY: help install test lint format docker-build docker-up docker-down clean

help:
	@echo "CallCenterAI MLOps Commands"
	@echo "============================"
	@echo "install          Install Python dependencies"
	@echo "test             Run unit tests with coverage"
	@echo "lint             Run linting checks (flake8, pylint)"
	@echo "format           Format code with black and isort"
	@echo "docker-build     Build all Docker images"
	@echo "docker-up        Start all services with docker-compose"
	@echo "docker-down      Stop all services"
	@echo "clean            Remove cache and temporary files"
	@echo "dvc-repro        Run DVC pipeline"
	@echo "mlflow-ui        Start MLflow UI"

install:
	pip install --upgrade pip
	pip install -r requirements.txt

test:
	pytest tests/ -v --cov=src --cov-report=html --cov-report=term

lint:
	flake8 src/ tests/ --max-line-length=120 --ignore=E203,W503
	pylint src/ --fail-under=7.0

format:
	black src/ tests/ --line-length=120
	isort src/ tests/

docker-build:
	docker-compose build

docker-up:
	docker-compose up -d
	@echo "Waiting for services to start..."
	@sleep 10
	@echo "Services available at:"
	@echo "  - Agent:      http://localhost:8003"
	@echo "  - API:        http://localhost:8000"
	@echo "  - MLflow:     http://localhost:5000"
	@echo "  - Prometheus: http://localhost:9090"
	@echo "  - Grafana:    http://localhost:3000"

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f

docker-restart:
	docker-compose restart

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type f -name "*.log" -delete
	rm -rf .pytest_cache htmlcov .coverage

dvc-repro:
	dvc repro

dvc-dag:
	dvc dag

mlflow-ui:
	mlflow ui --host 0.0.0.0 --port 5000

health-check:
	@echo "Checking service health..."
	@curl -f http://localhost:8000/health || echo "API: DOWN"
	@curl -f http://localhost:8003/health || echo "Agent: DOWN"
	@curl -f http://localhost:5000/health || echo "MLflow: DOWN"
