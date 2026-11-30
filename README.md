# TV Series Ratings Analysis — SIS 2
Data Collection & Preparation. Public TVmaze show index, pages 4–7 (up to 1000 records). No token required. Source: https://www.tvmaze.com/api. Data attribution: TVmaze, CC BY-SA. This is a nonrandom ID-based sample; ratings are a snapshot and not representative of all television.

## Run (Python 3.11/3.12, Docker Desktop)
From repository root in PowerShell:
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
docker compose up -d
docker compose ps
python main.py
python make_report.py
python -m pytest -q
```
Wait until Kafka is ready before main.py. If port 9092 is occupied, stop the conflicting service. If activation is blocked, use `.venv\Scripts\python.exe` instead of `python` for each command. Internet required for first collection and Docker image download. `python main.py --refresh` replaces the raw snapshot; otherwise the original snapshot is reused. Each complete run uses a new one-partition topic and fresh SQLite database; the loader inserts the same data twice and checks full row equality. Kafka messages are acknowledged individually, then consumed from earliest offset until the expected count or timeout. A failed run raises an error rather than inventing metrics. Stop Kafka with `docker compose down`.

## Separate producer and consumer
After a successful collection (or `python -c "from src.api_client import collect; collect()"`), run `python -m src.producer tvmaze-demo-1` then `python -m src.consumer tvmaze-demo-1 N` where N is the actual published count. Use a new topic name for each demonstration. The full main.py also verifies exact payload equality.

## Outputs
`data/raw_data.json` original snapshot; `consumed.json` Kafka output; `validation_errors.csv`, `invalid_records.csv`, `validation_tests.json`; `cleaned_data.csv`; `output.db`; `sql_results.txt`; descriptive statistics, genre/language statistics, pivot and filtered CSV; `metrics.json`; three PNG figures; `report/project_report.pdf`. Missing ratings/runtime/dates are retained as null, excluded only where needed for analysis. Multiple genres are exploded for genre analysis, so genre counts can overlap. Three deliberately invalid records are tested separately, never published or loaded. SQL verification queries are in sql/verification.sql. Review the generated report, fill group details, add screenshots of actual execution and individual contributions before submission. No execution evidence is supplied until a real run succeeds.
