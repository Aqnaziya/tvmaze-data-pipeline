import json
import sys
from pathlib import Path
from kafka import KafkaProducer
from kafka.admin import KafkaAdminClient, NewTopic
from kafka.errors import TopicAlreadyExistsError

def publish(records, topic):
    admin = KafkaAdminClient(bootstrap_servers='localhost:9092')
    try:
        try:
            admin.create_topics([NewTopic(topic, 1, 1)])
        except TopicAlreadyExistsError:
            pass
    finally:
        admin.close()
    producer = KafkaProducer(bootstrap_servers='localhost:9092', acks='all',
                             value_serializer=lambda x: json.dumps(x).encode())
    try:
        for row in records:
            producer.send(topic, row).get(timeout=30)
        producer.flush()
    finally:
        producer.close()
    print('Published:', len(records))
    return len(records)

if __name__ == '__main__':
    publish(json.loads(Path('data/raw_data.json').read_text(encoding='utf-8')), sys.argv[1])
