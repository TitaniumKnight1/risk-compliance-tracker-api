run:
	uvicorn app.main:app --reload

test:
	pytest -q

lint:
	ruff check .

format:
	black .

typecheck:
	mypy app

migrate:
	alembic upgrade head
