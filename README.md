# Valdate Report

uv run python scripts/validate_report.py \
 reports/review-001.json \
 --scope samples/python-payment-api

uv run python -m pytest tests/unit -v
