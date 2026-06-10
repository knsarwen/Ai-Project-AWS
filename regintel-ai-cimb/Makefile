# RegIntel AI - CIMB Bank Berhad
# Build automation and task runner

.PHONY: help install install-dev run test test-cov lint format docker-build docker-run deploy seed-kb evaluate clean

PYTHON := python
PIP := pip
DOCKER_IMAGE := regintel-ai-cimb
DOCKER_TAG := latest
AWS_REGION := ap-southeast-1
TERRAFORM_DIR := infrastructure/terraform

help: ## Show this help message
	@echo "RegIntel AI - CIMB Bank Berhad"
	@echo "================================"
	@echo ""
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "\033[36m%-20s\033[0m %s\n", $$1, $$2}'

install: ## Install production dependencies
	$(PIP) install -r requirements.txt
	$(PIP) install -e .

install-dev: ## Install development dependencies
	$(PIP) install -r requirements.txt
	$(PIP) install -e ".[dev]"
	pre-commit install

run: ## Run the Streamlit application
	streamlit run app/main.py

test: ## Run the test suite
	pytest tests/ -v

test-cov: ## Run tests with coverage report
	pytest tests/ --cov=src --cov=app --cov-report=html --cov-report=term-missing

lint: ## Run linting checks
	flake8 src/ app/ tests/ --max-line-length=100
	mypy src/ app/ --ignore-missing-imports

format: ## Format code with black and isort
	black src/ app/ tests/ scripts/
	isort src/ app/ tests/ scripts/

format-check: ## Check code formatting without making changes
	black --check src/ app/ tests/ scripts/
	isort --check-only src/ app/ tests/ scripts/

docker-build: ## Build Docker image
	docker build -t $(DOCKER_IMAGE):$(DOCKER_TAG) -f infrastructure/docker/Dockerfile .

docker-run: ## Run Docker container locally
	docker-compose -f infrastructure/docker/docker-compose.yml up --build

docker-stop: ## Stop Docker containers
	docker-compose -f infrastructure/docker/docker-compose.yml down

terraform-init: ## Initialize Terraform
	cd $(TERRAFORM_DIR) && terraform init

terraform-plan: ## Plan Terraform changes
	cd $(TERRAFORM_DIR) && terraform plan

terraform-apply: ## Apply Terraform changes
	cd $(TERRAFORM_DIR) && terraform apply

terraform-destroy: ## Destroy Terraform infrastructure
	cd $(TERRAFORM_DIR) && terraform destroy

deploy: ## Deploy to AWS
	bash infrastructure/scripts/deploy.sh

setup-aws: ## Set up AWS environment
	bash infrastructure/scripts/setup_aws.sh

seed-kb: ## Seed the knowledge base with policy documents
	$(PYTHON) scripts/seed_knowledge_base.py

generate-data: ## Generate synthetic test data
	$(PYTHON) scripts/generate_synthetic_data.py

evaluate: ## Run the evaluation suite
	$(PYTHON) scripts/evaluate_agents.py

local-setup: ## Set up local development environment
	bash scripts/local_setup.sh

clean: ## Clean generated files
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .eggs/ .tox/ .nox/ .coverage htmlcov/ .pytest_cache/
	rm -rf .mypy_cache/ .dmypy.json
	rm -rf data/synthetic/*.json data/synthetic/*.csv
	rm -rf evaluation/results/ evaluation/reports/
