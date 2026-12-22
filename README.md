# Mini LIMS

A small practice project: a Django app for tracking sequencing samples in a lab.

- Register samples and move them through a fixed workflow (received → QC → library prep → sequenced)
- Upload FASTQ files; a Celery task calculates read count, GC % and mean quality
- Dashboard with status counts, search, organism filter and CSV export
- Sequencing run pages that show which samples were on which run
- REST API for samples and sequencing runs
- PostgreSQL and S3-compatible storage, or SQLite and local files for quick development

This is a learning project, not production software.

## Run locally

```
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Without any environment variables this uses SQLite, stores files in `media/` and runs Celery tasks directly in the web process.

## Settings

| Variable | Effect |
| --- | --- |
| `POSTGRES_HOST`, `POSTGRES_DB`, `POSTGRES_USER`, `POSTGRES_PASSWORD` | Use PostgreSQL |
| `CELERY_BROKER_URL` | Send tasks to a worker, started with `celery -A config worker` |
| `S3_BUCKET`, `S3_ENDPOINT_URL` | Store uploads in S3 (credentials from the usual `AWS_*` variables) |
| `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS` | Standard Django settings |

## API

Log in first (session authentication).

| Request | Purpose |
| --- | --- |
| `GET /api/samples/?status=qc` | List samples |
| `POST /api/samples/` | Create a sample |
| `POST /api/samples/<id>/move/` with `{"status": "qc"}` | Move to the next step |
| `GET /api/runs/` | List sequencing runs |

## Tests

```
python manage.py test
```
