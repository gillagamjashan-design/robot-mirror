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

web: check-venv ## Run the web server application
	@echo "$(BLUE)Starting Robot Mirror Web Server...$(NC)"
	@echo "$(YELLOW)Open http://localhost:5000 in your browser$(NC)"
	@$(PYTHON_VENV) web_server.py

web-direct: ## Run web server without virtual environment
	@echo "$(BLUE)Starting Robot Mirror Web Server (system Python)...$(NC)"
	@echo "$(YELLOW)Open http://localhost:5000 in your browser$(NC)"
	@$(PYTHON) web_server.py

live: check-venv ## Run the LIVE tracking server (real-time webcam, HTTP mode)
	@echo "$(BLUE)Starting Robot Mirror Live Tracking Server (HTTP)...$(NC)"
	@echo "$(GREEN)✨ Real-time webcam streaming with robot mirroring$(NC)"
	@echo "$(YELLOW)Server will auto-select an available port if 5000 is busy$(NC)"
	@echo "$(RED)⚠️  Camera access from network devices requires HTTPS$(NC)"
	@echo "$(YELLOW)For network access, use: make live-https$(NC)"
	@$(PYTHON_VENV) live_server.py

live-https: check-venv ## Run the LIVE tracking server with HTTPS (⭐ RECOMMENDED for network access)
	@echo "$(BLUE)Starting Robot Mirror Live Tracking Server (HTTPS)...$(NC)"
	@echo "$(GREEN)✨ HTTPS enabled - Camera works from any device on network$(NC)"
	@echo "$(YELLOW)Server will auto-select an available port if 5000 is busy$(NC)"
	@$(PYTHON_VENV) live_server.py --https

setup-safe: ## 🔒 ONE-COMMAND SETUP: Install mkcert + generate trusted certs (NO warnings!)
	@./setup_safe_https.sh

setup-ssl: check-venv ## Generate SSL certificates for HTTPS (tries mkcert first)
	@echo "$(BLUE)Generating SSL certificates...$(NC)"
	@$(PYTHON_VENV) generate_ssl_cert.py

install-mkcert: ## Install mkcert for locally-trusted certificates
	@echo "$(BLUE)Installing mkcert...$(NC)"
	@if command -v brew >/dev/null 2>&1; then \
		echo "$(GREEN)Using Homebrew...$(NC)"; \
		brew install mkcert; \
		brew install nss; \
	elif command -v apt-get >/dev/null 2>&1; then \
		echo "$(GREEN)Using apt (Debian/Ubuntu)...$(NC)"; \
		sudo apt-get update && sudo apt-get install -y libnss3-tools; \
		curl -JLO "https://dl.filippo.io/mkcert/latest?for=linux/amd64"; \
		chmod +x mkcert-v*-linux-amd64; \
		sudo mv mkcert-v*-linux-amd64 /usr/local/bin/mkcert; \
	elif command -v yum >/dev/null 2>&1; then \
		echo "$(GREEN)Using yum (Fedora/CentOS)...$(NC)"; \
		sudo yum install -y nss-tools; \
		curl -JLO "https://dl.filippo.io/mkcert/latest?for=linux/amd64"; \
		chmod +x mkcert-v*-linux-amd64; \
		sudo mv mkcert-v*-linux-amd64 /usr/local/bin/mkcert; \
	else \
		echo "$(RED)Error: Package manager not supported$(NC)"; \
		echo "$(YELLOW)Please install mkcert manually:$(NC)"; \
		echo "  https://github.com/FiloSottile/mkcert"; \
		exit 1; \
	fi
	@echo "$(GREEN)✓ mkcert installed$(NC)"
	@echo "$(YELLOW)Now run: make setup-ssl$(NC)"

show-ca: ## Show mkcert CA certificate location
	@if command -v mkcert >/dev/null 2>&1; then \
		echo "$(BLUE)mkcert CA Root Directory:$(NC)"; \
		mkcert -CAROOT; \
		echo ""; \
		echo "$(YELLOW)CA Certificate: $$(mkcert -CAROOT)/rootCA.pem$(NC)"; \
		echo "$(YELLOW)CA Key: $$(mkcert -CAROOT)/rootCA-key.pem$(NC)"; \
		echo ""; \
		echo "$(BLUE)To install on mobile devices:$(NC)"; \
		echo "  1. Copy rootCA.pem to your device"; \
		echo "  2. Install:"; \
		echo "     iOS: Settings → General → VPN & Device Management"; \
		echo "     Android: Settings → Security → Install from storage"; \
	else \
		echo "$(RED)mkcert not installed$(NC)"; \
		echo "$(YELLOW)Run: make install-mkcert$(NC)"; \
	fi

live-direct: ## Run live server without virtual environment (HTTP)
	@echo "$(BLUE)Starting Robot Mirror Live Tracking Server (system Python)...$(NC)"
	@echo "$(GREEN)✨ Real-time webcam streaming with robot mirroring$(NC)"
	@echo "$(YELLOW)Server will auto-select an available port if 5000 is busy$(NC)"
	@$(PYTHON) live_server.py

live-port: check-venv ## Run live server on custom port (usage: make live-port PORT=5001)
	@if [ -z "$(PORT)" ]; then \
		echo "$(RED)Error: PORT not specified$(NC)"; \
		echo "$(YELLOW)Usage: make live-port PORT=5001$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Starting Robot Mirror Live Tracking Server on port $(PORT)...$(NC)"
	@echo "$(GREEN)✨ Real-time webcam streaming with robot mirroring$(NC)"
	@echo "$(YELLOW)Open http://localhost:$(PORT) in your browser$(NC)"
	@$(PYTHON_VENV) live_server.py --port $(PORT)

live-port-https: check-venv ## Run live server on custom port with HTTPS (usage: make live-port-https PORT=8443)
	@if [ -z "$(PORT)" ]; then \
		echo "$(RED)Error: PORT not specified$(NC)"; \
		echo "$(YELLOW)Usage: make live-port-https PORT=8443$(NC)"; \
		exit 1; \
	fi
	@echo "$(BLUE)Starting Robot Mirror Live Tracking Server on port $(PORT) (HTTPS)...$(NC)"
	@echo "$(GREEN)✨ HTTPS enabled - Camera works from any device on network$(NC)"
	@echo "$(YELLOW)Open https://localhost:$(PORT) in your browser$(NC)"
	@$(PYTHON_VENV) live_server.py --https --port $(PORT)

kill-port: ## Kill process using port 5000 (or custom: make kill-port PORT=5000)
	@PORT=$${PORT:-5000}; \
	echo "$(BLUE)Checking for processes on port $$PORT...$(NC)"; \
	PID=$$(lsof -ti:$$PORT 2>/dev/null); \
	if [ -z "$$PID" ]; then \
		echo "$(GREEN)✓ No process found using port $$PORT$(NC)"; \
	else \
		echo "$(YELLOW)Found process $$PID using port $$PORT$(NC)"; \
		kill -9 $$PID 2>/dev/null && echo "$(GREEN)✓ Process killed successfully$(NC)" || echo "$(RED)Failed to kill process$(NC)"; \
	fi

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
	@$(PYTHON_VENV) -m py_compile web_server.py
	@$(PYTHON_VENV) -m py_compile live_server.py
	@echo "$(GREEN)✓ Syntax check passed$(NC)"

##@ Cleanup

clean: ## Remove Python cache files
	@echo "$(BLUE)Cleaning up...$(NC)"
	@find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name "*.pyc" -delete 2>/dev/null || true
	@find . -type f -name "*.pyo" -delete 2>/dev/null || true
	@find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	@rm -rf .pytest_cache .mypy_cache .coverage htmlcov 2>/dev/null || true
	@echo "$(GREEN)✓ Cache files cleaned$(NC)"

clean-videos: ## Remove uploaded and generated videos
	@echo "$(BLUE)Removing video files...$(NC)"
	@rm -rf uploads/* outputs/* 2>/dev/null || true
	@echo "$(GREEN)✓ Video files removed$(NC)"

clean-all: clean clean-videos ## Remove cache files, videos, AND virtual environment
	@echo "$(BLUE)Removing virtual environment...$(NC)"
	@rm -rf $(VENV)
	@echo "$(GREEN)✓ Virtual environment removed$(NC)"

##@ Information

info: ## Show project information
	@echo "$(BLUE)Robot Mirror - Project Information$(NC)"
	@echo "===================================="
	@echo "Main script:    $(MAIN_SCRIPT)"
	@echo "Web server:     web_server.py"
	@echo "Python:         $(shell $(PYTHON) --version 2>&1)"
	@echo "Virtual env:    $(VENV)"
	@if [ -d "$(VENV)" ]; then \
		echo "Venv status:    $(GREEN)Created$(NC)"; \
		echo "Python (venv):  $(shell $(PYTHON_VENV) --version 2>&1)"; \
	else \
		echo "Venv status:    $(YELLOW)Not created (run 'make install')$(NC)"; \
	fi
	@echo ""

network-ip: ## Show network IP address for accessing web server
	@echo "$(BLUE)Network Access Information$(NC)"
	@echo "============================"
	@echo "Local access:   http://localhost:5000"
	@echo "Network access: http://$$(hostname -I | awk '{print $$1}'):5000"
	@echo ""
	@echo "$(YELLOW)Share the network URL with other devices on your network$(NC)"

deps: check-venv ## List installed dependencies
	@echo "$(BLUE)Installed Python packages:$(NC)"
	@$(PIP) list

check-port: ## Check what's using a port (usage: make check-port PORT=5000)
	@PORT=$${PORT:-5000}; \
	echo "$(BLUE)Checking port $$PORT...$(NC)"; \
	if lsof -i:$$PORT 2>/dev/null | grep -q LISTEN; then \
		echo "$(YELLOW)Port $$PORT is IN USE:$(NC)"; \
		lsof -i:$$PORT 2>/dev/null; \
	else \
		echo "$(GREEN)✓ Port $$PORT is available$(NC)"; \
	fi

##@ Internal

check-venv: ## Check if virtual environment exists (internal target)
	@if [ ! -d "$(VENV)" ]; then \
		echo "$(RED)Error: Virtual environment not found!$(NC)"; \
		echo "$(YELLOW)Run 'make install' first to create it$(NC)"; \
		exit 1; \
	fi
