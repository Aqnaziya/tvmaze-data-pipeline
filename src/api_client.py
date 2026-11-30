import json
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

RAW = Path('data/raw_data.json')
def collect(refresh=False):
    if RAW.exists() and not refresh:
        rows = json.loads(RAW.read_text(encoding='utf-8'))
    else:
        rows = []
        with requests.Session() as session:
            session.mount('https://', HTTPAdapter(max_retries=Retry(total=4, backoff_factor=1, status_forcelist=[429,500,502,503,504])))
            for page in range(4, 8):
                response = session.get('https://api.tvmaze.com/shows', params={'page':page}, timeout=30)
                response.raise_for_status()
                batch = response.json()
                if not isinstance(batch, list):
                    raise ValueError('Expected a list of shows')
                rows.extend(batch)
        if len(rows) < 200:
            raise ValueError('At least 200 records required')
        RAW.parent.mkdir(exist_ok=True)
        RAW.write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding='utf-8')
    if len(rows) < 200:
        raise ValueError('Snapshot has fewer than 200 records')
    print('Collected:', len(rows))
    return rows
