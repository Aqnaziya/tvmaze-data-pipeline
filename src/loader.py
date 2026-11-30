import sqlite3
from pathlib import Path
import pandas as pd

COLS = ['id','name','language','genres','rating','runtime','premiered','status','year','rating_percent']
def load(df, path='data/output.db'):
    frame = df[COLS].copy()
    frame['premiered'] = frame['premiered'].dt.strftime('%Y-%m-%d')
    rows = frame.astype(object).where(frame.notna(),None).values.tolist()
    with sqlite3.connect(path) as db:
        db.executescript(Path('sql/schema.sql').read_text())
        # Repeated loads use the same primary keys.
        query = 'INSERT INTO shows VALUES (?,?,?,?,?,?,?,?,?,?) ON CONFLICT(id) DO NOTHING'
        db.executemany(query, rows)
        first = db.execute('SELECT * FROM shows ORDER BY id').fetchall()
        db.executemany(query, rows)
        second = db.execute('SELECT * FROM shows ORDER BY id').fetchall()
        assert first == second and len(second)==len(df), 'Database differs from current snapshot; use a fresh database'
        assert {r[0] for r in second} == set(df.id)
        results = []
        for query in Path('sql/verification.sql').read_text().split(';'):
            if query.strip():
                cur = db.execute(query)
                results.append(str([c[0] for c in cur.description])+'\n'+str(cur.fetchall()))
        Path('data/sql_results.txt').write_text('\n\n'.join(results),encoding='utf-8')
    return {'first_load':len(first),'second_load':len(second),'identical':True}
