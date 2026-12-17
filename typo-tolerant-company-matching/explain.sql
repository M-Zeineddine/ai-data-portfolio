EXPLAIN (ANALYZE, BUFFERS)
SELECT e.lei, e.nom, similarity(e.name_key, normalize_name(:'example')) AS score
FROM entity e
WHERE e.name_key % normalize_name(:'example')
ORDER BY score DESC, e.lei
LIMIT 1;

