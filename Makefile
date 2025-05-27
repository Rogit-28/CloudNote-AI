.PHONY: dev build test clean docker-up docker-down

# Development
dev:
	@echo "Starting development services..."
	docker compose up -d postgres qdrant minio
	@echo "Infrastructure ready. Start services manually:"
	@echo "  Server:   cd server && cargo run"
	@echo "  Sidecar:  cd ai-sidecar && python -m cloudnote_ai.main"
	@echo "  Frontend: cd web && npm run dev"

# Build all
build:
	cd server && cargo build --release
	cd ai-sidecar && pip install -e .
	cd web && npm run build

# Test all
test:
	cd server && cargo test
	cd ai-sidecar && pytest tests/ -v
	cd web && npx svelte-check --threshold warning

# Lint all
lint:
	cd server && cargo clippy -- -D warnings
	cd ai-sidecar && ruff check src/ tests/
	cd web && npx svelte-check --threshold warning

# Docker
docker-up:
	docker compose up -d

docker-down:
	docker compose down

docker-build:
	docker compose build

# Clean
clean:
	cd server && cargo clean
	rm -rf web/node_modules web/build
	rm -rf ai-sidecar/__pycache__ ai-sidecar/src/*.egg-info

# Database
db-migrate:
	cd server && sqlx migrate run

db-reset:
	docker compose down -v postgres
	docker compose up -d postgres
	sleep 3
	cd server && sqlx migrate run
