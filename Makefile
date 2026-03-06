.PHONY: install dev db-up db-down seed reset api frontend test lint format clean

install:
	uv sync

dev:
	uv sync --all-groups

db-up:
	docker compose up db -d

db-down:
	docker compose down

seed:
	uv run python -m scripts.seed_db

reset:
	uv run python -m scripts.reset_db

api:
	uv run uvicorn app.main:app --reload --port 8000

frontend:
	uv run streamlit run frontend/streamlit_app.py

test:
	uv run pytest -v

lint:
	uv run ruff check .

format:
	uv run ruff format .

clean:
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null; true
	rm -rf .pytest_cache .ruff_cache htmlcov .coverage
