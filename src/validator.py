import json
from numbers import Integral, Real
from pathlib import Path
import pandas as pd
import pandera.pandas as pa
from pandera import Check, Column

schema = pa.DataFrameSchema({
    'id': Column(int, Check.gt(0)),
    'name': Column(str, Check(lambda s: s.str.strip().str.len() > 0)),
    'language': Column(str, nullable=True),
    'genres': Column(object, Check(lambda x: isinstance(x,list) and all(isinstance(g,str) for g in x), element_wise=True)),
    'rating': Column(float, Check.in_range(0,10), nullable=True),
    'runtime': Column(float, Check.gt(0), nullable=True),
    'premiered': Column(str, Check(lambda s: pd.to_datetime(s, format='%Y-%m-%d', errors='coerce').notna()), nullable=True),
    'status': Column(str, Check.isin(['Ended','Running','To Be Determined','In Development']))
})

def flatten(rows):
    return pd.DataFrame([{'id':r.get('id'), 'name':r.get('name'), 'language':r.get('language'), 'genres':r.get('genres'), 'rating':(r.get('rating') or {}).get('average'), 'runtime':r.get('averageRuntime') if r.get('averageRuntime') is not None else r.get('runtime'), 'premiered':r.get('premiered'), 'status':r.get('status')} for r in rows])

def validate(rows, save=True):
    df = flatten(rows)
    # Numeric widening preserves missing values; invalid strings remain invalid.
    for col in ['rating','runtime']:
        if pd.api.types.is_numeric_dtype(df[col]) or df[col].isna().all():
            df[col] = df[col].astype(float)
    bad = set()
    errors = []
    # Row-level checks prevent one malformed record from rejecting the entire batch.
    for idx in df.index:
        row = df.loc[[idx]].copy()
        for col in ['id','rating','runtime']:
            value = row[col].iloc[0]
            if col == 'id' and isinstance(value, Integral): row[col] = row[col].astype(int)
            if col != 'id' and (pd.isna(value) or isinstance(value,Real)): row[col] = row[col].astype(float)
        try:
            schema.validate(row, lazy=True)
        except pa.errors.SchemaErrors as exc:
            bad.add(idx)
            errors.append({'row':int(idx),'id':str(row['id'].iloc[0]),'errors':exc.failure_cases.to_json(orient='records')})
    valid = df.drop(index=list(bad))
    if save:
        pd.DataFrame(errors, columns=['row','id','errors']).to_csv('data/validation_errors.csv',index=False)
        df.loc[sorted(bad)].to_csv('data/invalid_records.csv',index=False)
        print('Valid:',len(valid),'Invalid:',len(bad))
    return valid, errors

def test_records():
    base = {'id':1,'name':'TEST','language':'English','genres':['Drama'],'rating':{'average':7.0},'runtime':45,'premiered':'2020-01-01','status':'Ended'}
    rows = [dict(base,id=-1),dict(base,rating={'average':12}),dict(base,premiered='2020-99-99')]
    valid, errors = validate(rows, save=False)
    assert len(valid)==0 and len(errors)==3
    Path('data/validation_tests.json').write_text(json.dumps(errors,indent=2))
    return len(errors)
