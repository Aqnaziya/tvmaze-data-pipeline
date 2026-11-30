import json
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

styles=getSampleStyleSheet()
metrics=Path('data/metrics.json')
m=json.loads(metrics.read_text()) if metrics.exists() else None
story=[]
def p(t,style='BodyText'): story.append(Paragraph(escape(str(t)),styles[style])); story.append(Spacer(1,7))
def section(n,title,body): p(f'{n}. {title}','Heading2'); p(body)
p('TV Series Ratings Analysis','Title'); p('SIS 2 | Data Collection & Preparation','Heading2'); p('Group members: [complete before submission]'); p('Group number and submission date: [complete]'); p('Execution report' if m else 'DRAFT — pipeline has not yet been executed'); story.append(PageBreak())
section(2,'Introduction','The project collects television show metadata and examines user ratings by genre and premiere year using a reproducible streaming pipeline.')
section(3,'Data Source and Collection','TVmaze public show index: https://api.tvmaze.com/shows?page=4 through page=7. HTTP requests use timeouts, retries and status checks. The original JSON snapshot is retained. Numeric fields include rating and runtime; categorical fields include genre and language; premiered is a date. The sample is ID-based, not random.')
section(4,'Pipeline Architecture','TVmaze API → raw JSON → Kafka Producer → Kafka topic → Kafka Consumer → Pandera → pandas / NumPy → SQLite → EDA. Invalid records are saved separately. Each full run uses a unique topic.')
section(5,'Apache Kafka Implementation','Apache Kafka 3.9.1 runs in Docker in KRaft mode. One partition, one replica, JSON serialization, acknowledged sends and finite consumption with timeout. Payload equality is checked.')
section(6,'Pandera Validation','Rules: positive integer ID, nonempty name, list of string genres, rating within 0–10, positive runtime, valid premiere date, permitted status. Missing ratings, dates and runtime are allowed. Three separate test records contain a negative ID, excessive rating and invalid date.')
section(7,'Data Cleaning and Transformation','Duplicate IDs are removed. Text is stripped and language normalized. Missing language and genres become Unknown; numeric and date nulls are retained. NumPy converts ratings to a 100-point scale. Analysis filters rating >= 8 and runtime >= 30, groups by genre/language and pivots ratings by year and genre.')
section(8,'SQLite3 Database Implementation','The shows table uses id as primary key. INSERT ON CONFLICT DO NOTHING is executed twice, and sorted full rows are compared. SQL queries verify counts, language aggregates and high ratings.')
section(9,'Exploratory Data Analysis','Ratings are analyzed only where available. Genre membership overlaps; a show may contribute to several genre groups. Year averages are descriptive, not evidence of causal trends.')
if m:
    p(m['eda']);
    for name,caption in [('ratings','Rating distribution'),('genres','Mean ratings by common genre'),('years','Mean rating by premiere year')]:
        story.append(Image('figures/'+name+'.png',width=430,height=246)); p(caption)
    p('Add your interpretation of each chart and sample-size limitations before submission.')
else: p('Pending actual execution; no figures or statistics are claimed.')
section(10,'Pipeline Testing and Verification','Actual execution metrics follow.' if m else 'Pending: API, Kafka, validation, cleaning and storage counts; idempotency results. Add actual terminal screenshots and encountered errors.')
if m:
    for key,value in m.items(): p(f'{key}: {value}')
section(11,'Conclusions',('The executed sample has '+str(m['eda']['rated'])+' rated shows with mean rating '+str(round(m['eda']['mean_rating'],2))+'.') if m else 'Pending real execution. No analytical conclusion is claimed.'); p('Limitations: ID-based sample, missing ratings, changing API data, overlapping genres and a single local Kafka broker.')
section(12,'Individual Contributions','[Enter each member and their actual implementation responsibilities.]')
section(13,'References','TVmaze: https://www.tvmaze.com/api (CC BY-SA data); Apache Kafka: https://kafka.apache.org/; Pandera: https://pandera.readthedocs.io/; pandas: https://pandas.pydata.org/docs/; NumPy: https://numpy.org/doc/; SQLite: https://docs.python.org/3/library/sqlite3.html.')
Path('report').mkdir(exist_ok=True)
SimpleDocTemplate('report/project_report.pdf',pagesize=A4).build(story)
