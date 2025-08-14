.PHONY: help install install-dev test test-cov lint format clean build publish

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

install: ## Install package dependencies
	pip install -r requirements.txt

install-dev: ## Install development dependencies
	pip install -e ".[dev]"
	pip install black pylint pytest pytest-cov pytest-asyncio

test: ## Run unit tests (exclude integration tests)
	pytest tests/test_client.py tests/test_missing_coverage.py tests/test_webhook_server.py -v

test-all: ## Run all tests including integration tests
	pytest tests/ -v

test-integration: ## Run only integration tests
	pytest tests/test_integration.py -v

test-external: ## Run external integration tests with mock server
	@echo "To run external tests, use the separate test environment:"
	@echo "cd ../lava_public_api_sdk_python_examples && ./run_tests.sh"

test-integration-simple: ## Run simple integration tests with mock server
	pytest tests/test_integration_simple.py -v -s

test-with-coverage: ## Run all tests with detailed coverage
	pytest tests/test_client.py tests/test_integration_simple.py tests/test_missing_coverage.py --cov=src --cov-report=term-missing --cov-report=html --cov-report=xml

test-cov: ## Run tests with coverage
	pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

lint: ## Run linting (pylint)
	pylint src/lava_top_sdk/ --disable=C0114,C0115,C0116

format: ## Format code with black
	black src/lava_top_sdk/ tests/ examples/

format-check: ## Check code formatting
	black --check src/lava_top_sdk/ tests/ examples/

clean: ## Clean build artifacts
	rm -rf build/
	rm -rf dist/
	rm -rf *.egg-info/
	rm -rf .pytest_cache/
	rm -rf htmlcov/
	find . -type d -name __pycache__ -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

build: clean ## Build package
	python -m build

publish-test: build ## Publish to test PyPI
	twine upload --repository testpypi dist/*

publish: build ## Publish to PyPI
	twine upload dist/*

check: ## Check package
	twine check dist/*

dev-setup: install-dev ## Setup development environment
	pre-commit install

ci: format-check lint test ## Run CI checks

.DEFAULT_GOAL := help
