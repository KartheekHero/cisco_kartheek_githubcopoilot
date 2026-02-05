Sales Analytics — Flask API (optimized)

Overview

This project provides an in-memory Flask REST API for sales transactions with an emphasis on time/space complexity improvements (hash-indexed storage and incremental aggregates). It mirrors the structure and features of several example repositories.

Features

- CRUD transactions (POST/GET/PUT/DELETE)
- Analytics endpoints: sales per product, top customers, filtered transactions
- In-memory store with indexes for O(1) lookups and fast aggregates
- Unit tests using Flask test client and pytest

Quick start

1. Create and activate a virtualenv:

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the API:

```bash
python app_optimized.py
```

4. Run tests:

```bash
pytest -q
```

Files

- `app_optimized.py` — optimized Flask app (create_app())
- `models.py` — small Transaction dataclass
- `test_api.py` — pytest tests for CRUD + analytics
- `requirements.txt` — deps
- `run.sh` — helper to run the app

Notes

This scaffold keeps everything in-memory for simplicity. For production, swap the store for a persistent DB.
