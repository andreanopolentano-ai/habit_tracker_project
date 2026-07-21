$ErrorActionPreference = "Stop"
poetry run python manage.py check
poetry run python manage.py makemigrations --check
poetry run python manage.py test
poetry run coverage erase
poetry run coverage run manage.py test
poetry run coverage report --fail-under=80
poetry run ruff check .
poetry run python manage.py spectacular --file schema.yml --validate --fail-on-warn
Remove-Item schema.yml -Force -ErrorAction SilentlyContinue
Write-Host "Все проверки пройдены."
