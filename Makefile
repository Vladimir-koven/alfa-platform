
.DEFAULT_GOAL := help

.PHONY: help install run test lint format format-check check clean

help: ## Show available commands
	@powershell -NoProfile -Command "Select-String -Path Makefile -Pattern '^[a-zA-Z_-]+:.*##' | ForEach-Object { $$parts = $$_.Line -split ':.*##'; Write-Output ('  {0,-15} {1}' -f $$parts[0], $$parts[1]) }"

install: ## Install project dependencies
	poetry install

run: ## Run development server
	poetry run uvicorn alfa_platform.main:app --reload

test: ## Run tests
	poetry run pytest -v

lint: ## Run Ruff linter
	poetry run ruff check .

format: ## Format code and fix lint issues
	poetry run ruff format .
	poetry run ruff check . --fix

format-check: ## Check formatting without modifying files
	poetry run ruff format --check .
	poetry run ruff check .

check: ## Run all quality checks
	poetry run ruff check .
	poetry run ruff format --check .
	poetry run pytest -v
	poetry check

clean: ## Remove Python cache files
	powershell -NoProfile -Command "Get-ChildItem -Path . -Directory -Recurse -Force | Where-Object { $$_.Name -in @('__pycache__', '.pytest_cache', '.ruff_cache') } | Remove-Item -Recurse -Force"
