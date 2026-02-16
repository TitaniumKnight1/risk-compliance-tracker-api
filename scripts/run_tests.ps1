param(
    [string]$TestDatabaseUrl = "postgresql+psycopg://app:app@localhost:5432/app_test"
)

$env:TEST_DATABASE_URL = $TestDatabaseUrl
$env:DATABASE_URL = $TestDatabaseUrl

Write-Host "Running tests with TEST_DATABASE_URL=$TestDatabaseUrl"
python -m app.scripts.create_test_db
pytest -q
