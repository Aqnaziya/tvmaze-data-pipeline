CREATE TABLE IF NOT EXISTS shows (
 id INTEGER PRIMARY KEY, name TEXT NOT NULL, language TEXT NOT NULL,
 genres TEXT NOT NULL, rating REAL CHECK(rating BETWEEN 0 AND 10),
 runtime REAL CHECK(runtime > 0), premiered TEXT, status TEXT NOT NULL,
 year INTEGER, rating_percent REAL
);
