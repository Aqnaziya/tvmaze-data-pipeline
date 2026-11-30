SELECT COUNT(*) AS total, COUNT(DISTINCT id) AS unique_ids FROM shows;
SELECT language, COUNT(*) AS shows, AVG(rating) AS avg_rating FROM shows GROUP BY language ORDER BY shows DESC;
SELECT id, name, rating FROM shows WHERE rating >= 8 ORDER BY rating DESC LIMIT 10;
