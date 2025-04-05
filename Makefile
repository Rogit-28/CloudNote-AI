# CloudNote AI - Development Commands
# Use 'make help' to see available commands

.PHONY: help setup dev dev-server dev-ai dev-web build clean

# Default target
help:
	@echo "CloudNote AI - Development Commands"
	@echo ""
	@echo "Setup:"
	@echo "  make setup          - Install all dependencies"
	@echo "  make setup-server   - Install Rust server dependencies"
	@echo "  make setup-ai       - Create Python venv and install AI sidecar dependencies"
	@echo "  make setup-web      - Install Node.js dependencies for web frontend"
	@echo ""
	@echo "Development:"
	@echo "  make dev            - Run all services in development mode"
	@echo "  make dev-server     - Run Rust server only"
	@echo "  make dev-ai         - Run AI sidecar only"
	@echo "  make dev-web        - Run web frontend only"
	@echo ""
	@echo "Build:"
	@echo "  make build          - Build all services"
	@echo "  make build-server   - Build Rust server"
	@echo "  make build-ai       - Build AI sidecar"
	@echo "  make build-web      - Build web frontend"
	@echo ""
	@echo "Other:"
	@echo "  make clean          - Clean build artifacts"
	@echo "  make check          - Run all checks (lint, typecheck, test)"

# Setup commands
setup: setup-server setup-ai setup-web
	@echo "All dependencies installed!"

setup-server:
	cd server && cargo fetch

setup-ai:
	cd ai-sidecar && python -m venv .venv && .venv/Scripts/pip install -e ".[dev]"

setup-web:
	cd web && npm install

# Development commands
dev:
	@echo "Starting all services..."
	@echo "Run these commands in separate terminals:"
	@echo "  make dev-server  (port 3001)"
	@echo "  make dev-ai      (port 3002)"
	@echo "  make dev-web     (port 3000)"

dev-server:
	cd server && cargo run

dev-ai:
	cd ai-sidecar && .venv/Scripts/python -m uvicorn cloudnote_ai.main:app --reload --port 3002

dev-web:
	cd web && npm run dev

# Build commands
build: build-server build-ai build-web
	@echo "All services built!"

build-server:
	cd server && cargo build --release

build-ai:
	@echo "AI sidecar is interpreted Python - no build needed"

build-web:
	cd web && npm run build

# Clean commands
clean:
	cd server && cargo clean
	cd web && rm -rf node_modules .svelte-kit build
	cd ai-sidecar && rm -rf .venv __pycache__ .ruff_cache .pytest_cache

# Check commands
check: check-server check-ai check-web
	@echo "All checks passed!"

check-server:
	cd server && cargo check && cargo clippy

check-ai:
	cd ai-sidecar && .venv/Scripts/python -m ruff check . && .venv/Scripts/python -m mypy src

check-web:
	cd web && npm run check
