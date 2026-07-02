.PHONY: help install dev run test test-cov lint clean docker-build docker-run init-db

help: ## Show this help message
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-15s\033[0m %s\n", $$1, $$2}'

install: ## Install dependencies
	pip install -r requirements.txt

dev: install ## Install dev dependencies and setup
	pip install pytest pytest-cov
	@echo "Development environment ready!"

run: ## Run the application in development mode
	FLASK_ENV=development python run.py

test: ## Run all tests
	pytest tests/ -v

test-cov: ## Run tests with coverage report
	pytest tests/ --cov=app --cov-report=term-missing --cov-report=html

lint: ## Run linter (requires flake8)
	flake8 app/ tests/ --max-line-length=120

clean: ## Clean up generated files
	find . -type f -name "*.pyc" -delete
	find . -type d -name "__pycache__" -delete
	rm -rf .pytest_cache htmlcov .coverage
	rm -f cloudnote.db

init-db: ## Initialize the database
	python -c "from app import create_app; from app.models import db; app=create_app(); app.app_context().push(); db.create_all(); print('Database initialized.')"

docker-build: ## Build Docker image
	docker build -t cloudnote-ai .

docker-run: ## Run with Docker Compose
	docker-compose up -d
	@echo "Application running at http://localhost:5000"
