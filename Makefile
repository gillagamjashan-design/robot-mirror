.PHONY: help install run clean format lint test venv check-venv

# Default Python interpreter
PYTHON := python3
VENV := venv
VENV_BIN := $(VENV)/bin
PIP := $(VENV_BIN)/pip
PYTHON_VENV := $(VENV_BIN)/python

# Main script
MAIN_SCRIPT := robot_mirror.py

# Colors for output
BLUE := \033[0;34m
GREEN := \033[0;32m
YELLOW := \033[0;33m
RED := \033[0;31m
NC := \033[0m # No Color

##@ General

help: ## Display this help message
	@echo "$(BLUE)Robot Mirror - Makefile Commands$(NC)"
	@echo "=================================="
	@awk 'BEGIN {FS = ":.*##"; printf "\n"} /^[a-zA-Z_-]+:.*?##/ { printf "  $(GREEN)%-15s$(NC) %s\n", $$1, $$2 } /^##@/ { printf "\n$(YELLOW)%s$(NC)\n", substr($$0, 5) } ' $(MAKEFILE_LIST)
	@echo ""

##@ Setup

venv: ## Create Python virtual environment
	@echo "$(BLUE)Creating virtual environment...$(NC)"
	@$(PYTHON) -m venv $(VENV)
	@echo "$(GREEN)✓ Virtual environment created at ./$(VENV)$(NC)"
	@echo "$(YELLOW)Run 'source $(VENV_BIN)/activate' to activate it$(NC)"

install: venv ## Install project dependencies
	@echo "$(BLUE)Installing dependencies...$(NC)"
	@$(PIP) install --upgrade pip
	@$(PIP) install -r requirements.txt
	@echo "$(GREEN)✓ All dependencies installed successfully$(NC)"

##@ Running

run: check-venv ## Run the robot mirror application
	@echo "$(BLUE)Starting Robot Mirror...$(NC)"
	@$(PYTHON_VENV) $(MAIN_SCRIPT)

run-direct: ## Run without virtual environment (uses system Python)
	@echo "$(BLUE)Starting Robot Mirror (system Python)...$(NC)"
	@$(PYTHON) $(MAIN_SCRIPT)

##@ Development

format: check-venv ## Format code with black (requires black installed)
	@if [ -f "$(VENV_BIN)/black" ]; then \
		echo "$(BLUE)Formatting code with black...$(NC)"; \
		$(VENV_BIN)/black $(MAIN_SCRIPT); \
		echo "$(GREEN)✓ Code formatted$(NC)"; \
	else \
		echo "$(YELLOW)black not installed. Install with: $(VENV_BIN)/pip install black$(NC)"; \
	fi

lint: check-venv ## Lint code with pylint (requires pylint installed)
	@if [ -f "$(VENV_BIN)/pylint" ]; then \
		echo "$(BLUE)Linting code with pylint...$(NC)"; \
		$(VENV_BIN)/pylint $(MAIN_SCRIPT) || true; \
	else \
		echo "$(YELLOW)pylint not installed. Install with: $(VENV_BIN)/pip install pylint$(NC)"; \
	fi

check: check-venv ## Run basic code checks
	@echo "$(BLUE)Checking Python syntax...$(NC)"
	@$(PYTHON_VENV) -m py_compile $(MAIN_SCRIPT)
	@echo "$(GREEN)✓ Syntax check passed$(NC)"

##@ Cleanup

clean: ## Remove Python cache files and virtual environment
	@echo "$(BLUE)Cleaning up...$(NC)"
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf .pytest_cache .mypy_cache .coverage htmlcov 2>/dev/null || true
	@echo "$(GREEN)✓ Cache files cleaned$(NC)"

clean-all: clean ## Remove cache files AND virtual environment
	@echo "$(BLUE)Removing virtual environment...$(NC)"
	@rm -rf $(VENV)
	@echo "$(GREEN)✓ Virtual environment removed$(NC)"

##@ Information

info: ## Show project information
	@echo "$(BLUE)Robot Mirror - Project Information$(NC)"
	@echo "===================================="
	@echo "Main script:    $(MAIN_SCRIPT)"
	@echo "Python:         $(shell $(PYTHON) --version 2>&1)"
	@echo "Virtual env:    $(VENV)"
	@if [ -d "$(VENV)" ]; then \
		echo "Venv status:    $(GREEN)Created$(NC)"; \
		echo "Python (venv):  $(shell $(PYTHON_VENV) --version 2>&1)"; \
	else \
		echo "Venv status:    $(YELLOW)Not created (run 'make install')$(NC)"; \
	fi
	@echo ""

deps: check-venv ## List installed dependencies
	@echo "$(BLUE)Installed Python packages:$(NC)"
	@$(PIP) list

##@ Internal

check-venv: ## Check if virtual environment exists (internal target)
	@if [ ! -d "$(VENV)" ]; then \
		echo "$(RED)Error: Virtual environment not found!$(NC)"; \
		echo "$(YELLOW)Run 'make install' first to create it$(NC)"; \
		exit 1; \
	fi
