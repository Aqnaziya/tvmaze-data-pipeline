import argparse
import json
from pathlib import Path
from uuid import uuid4
from src.api_client import collect
from src.producer import publish
from src.consumer import consume
from src.validator import validate,test_records
from src.cleaner import clean
from src.loader import load
from src.analysis import analyze

def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--refresh',action='store_true'); args=parser.parse_args()
    for folder in ['data','figures','report']: Path(folder).mkdir(exist_ok=True)
    Path('data/metrics.json').unlink(missing_ok=True)
    rows=collect(args.refresh)
    topic='tvmaze-'+uuid4().hex
    published=publish(rows,topic)
    received=consume(topic,published)
    assert rows==received, 'Kafka payload mismatch'
    valid,errors=validate(received)
    tests=test_records()
    cleaned,quality=clean(valid)
    # New database for each complete pipeline run; loader tests repeated inserts within it.
    Path('data/output.db').unlink(missing_ok=True)
    storage=load(cleaned)
    eda=analyze(cleaned)
    metrics={'topic':topic,'collected':len(rows),'published':published,'consumed':len(received),'valid':len(valid),'invalid':len(errors),'invalid_tests_detected':tests,'cleaned':len(cleaned),'storage':storage,'quality':quality,'eda':eda}
    Path('data/metrics.json').write_text(json.dumps(metrics,indent=2,default=int))
    print(json.dumps(metrics,indent=2,default=int))
if __name__=='__main__': main()
