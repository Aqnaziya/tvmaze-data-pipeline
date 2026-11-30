import json
import numpy as np
import pandas as pd

def clean(df):
    missing = df.isna().sum().to_dict()
    duplicates = int(df.duplicated('id').sum())
    df = df.drop_duplicates('id').copy()
    for col in ['name','language','status']:
        df[col] = df[col].fillna('Unknown').str.strip()
    df['language'] = df['language'].str.title().replace('', 'Unknown')
    df['premiered'] = pd.to_datetime(df['premiered'], errors='coerce')
    df['year'] = df['premiered'].dt.year.astype('Int64')
    df['rating'] = pd.to_numeric(df['rating']).astype(float)
    df['runtime'] = pd.to_numeric(df['runtime']).astype(float)
    df['rating_percent'] = np.round(df['rating'].to_numpy()*10, 2)
    df['genres'] = df['genres'].map(lambda x: json.dumps(sorted(set(g.strip() for g in x if g.strip())) or ['Unknown'],ensure_ascii=False))
    df.to_csv('data/cleaned_data.csv',index=False)
    return df, {'missing_before':missing,'duplicates_removed':duplicates,'missing_after':df.isna().sum().to_dict()}
