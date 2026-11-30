import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

def analyze(df):
    df.describe(include='all').to_csv('data/descriptive_statistics.csv')
    df.dtypes.astype(str).to_csv('data/dtypes.csv')
    rated = df.dropna(subset=['rating']).copy()
    if rated.empty: raise ValueError('No rated shows for EDA')
    genres = rated.assign(genre=rated.genres.map(json.loads)).explode('genre')
    grouped = genres.groupby('genre').rating.agg(['count','mean']).sort_values('count',ascending=False)
    grouped.to_csv('data/genre_statistics.csv')
    df.groupby('language').rating.agg(['count','mean']).to_csv('data/language_statistics.csv')
    genres.pivot_table(index='year',columns='genre',values='rating',aggfunc='mean').to_csv('data/rating_pivot.csv')
    filtered = rated[(rated.rating>=8)&(rated.runtime>=30)]
    filtered.to_csv('data/high_rated_long_shows.csv',index=False)
    def save(name,title,x,y):
        plt.title(title); plt.xlabel(x); plt.ylabel(y); plt.tight_layout(); plt.savefig('figures/'+name+'.png',dpi=150); plt.close()
    plt.figure(figsize=(7,4)); plt.hist(rated.rating,bins=15); save('ratings','Distribution of show ratings','Rating (0–10)','Shows')
    top = grouped[grouped['count']>=5].head(10)
    if top.empty: top=grouped.head(10)
    plt.figure(figsize=(7,4)); top['mean'].sort_values().plot.barh(); plt.xlim(0,10); save('genres','Mean ratings by common genre','Mean rating','Genre')
    yearly = rated.groupby('year').rating.mean()
    plt.figure(figsize=(7,4)); yearly.plot(marker='o'); save('years','Mean rating by premiere year','Year','Mean rating')
    return {'rated':len(rated),'mean_rating':float(rated.rating.mean()),'median_rating':float(rated.rating.median()),'filtered':len(filtered),'most_common_rated_genre':str(grouped.index[0]),'genre_mean':float(grouped.iloc[0]['mean']),'year_groups':len(yearly)}
