import json
import sys
from pathlib import Path
from kafka import KafkaConsumer

def consume(topic, expected):
    consumer = KafkaConsumer(topic, bootstrap_servers='localhost:9092',
                             auto_offset_reset='earliest', enable_auto_commit=False,
                             consumer_timeout_ms=30000)
    rows = []
    try:
        for message in consumer:
            rows.append(json.loads(message.value.decode()))
            if len(rows) == expected:
                break
    finally:
        consumer.close()
    if len(rows) != expected:
        raise RuntimeError(f'Expected {expected}, received {len(rows)}')
    Path('data/consumed.json').write_text(json.dumps(rows, indent=2), encoding='utf-8')
    print('Consumed:', len(rows))
    return rows

if __name__ == '__main__':
    consume(sys.argv[1], int(sys.argv[2]))
