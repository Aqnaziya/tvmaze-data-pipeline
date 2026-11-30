# Data dictionary
Source: https://api.tvmaze.com/shows?page=4 (pages 4–7). One record per show. TVmaze data is licensed CC BY-SA; attribute TVmaze and retain applicable license terms when redistributing.

| Field | Type | Meaning / missing policy |
|---|---|---|
| id | integer | TVmaze show identifier; positive primary key |
| name | text | Nonempty show name |
| language | text | Original language; Unknown if missing |
| genres | JSON text | List of genres; Unknown if empty |
| rating | real | Average user rating, 0–10; null if unrated |
| runtime | real | Average episode duration in minutes, fallback to runtime; null if unknown |
| premiered | ISO date | First premiere date; null if unknown |
| status | text | TVmaze lifecycle status |
| year | integer | Premiere year derived from date |
| rating_percent | real | Rating multiplied by ten; not a probability |
