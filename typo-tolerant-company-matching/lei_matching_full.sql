-- 1. Create tables in a fresh database.
BEGIN;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS unaccent;
CREATE SCHEMA lei_project;
SET search_path = lei_project, public;

CREATE FUNCTION normalize_name(input text) RETURNS text
LANGUAGE sql STABLE STRICT AS $$
  SELECT btrim(regexp_replace(lower(public.unaccent(input)), '[^[:alnum:]]+', ' ', 'g'))
$$;

CREATE TABLE entity (
  lei text PRIMARY KEY, nom text NOT NULL, ville text, pays text, name_key text
);
CREATE TABLE noisy_query (
  query_id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  saisie text NOT NULL, lei_attendu text NOT NULL REFERENCES entity(lei), name_key text
);
COMMIT;

-- Import the two CSVs (run psql from the folder containing them).
SET search_path = lei_project, public;
\copy entity (lei, nom, ville, pays) FROM 'lei_noms.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy noisy_query (saisie, lei_attendu) FROM 'requetes_bruitees.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')

-- 2. Run after importing the two CSVs.
SET search_path = lei_project, public;
UPDATE entity SET name_key = normalize_name(nom);
UPDATE noisy_query SET name_key = normalize_name(saisie);
CREATE INDEX entity_exact_idx ON entity (name_key, lei);
ANALYZE entity;
ANALYZE noisy_query;
SELECT (SELECT count(*) FROM entity) AS entities,
       (SELECT count(*) FROM noisy_query) AS test_queries;

-- 3A. Demo: normalized exact match, zero rows.
SET search_path = lei_project, public;
SELECT lei, nom FROM entity WHERE name_key = normalize_name('NET ZERO 20550');

-- 3B. Demo: trigram match. Also use as the warm-up before and after creating GIN.
SET search_path = lei_project, public;
SET pg_trgm.similarity_threshold = 0.30;
SELECT e.lei, e.nom, similarity(e.name_key, normalize_name('NET ZERO 20550')) AS score
FROM entity e
WHERE e.name_key % normalize_name('NET ZERO 20550')
ORDER BY score DESC, e.lei
LIMIT 1;

-- 4. Record three Execution Time values. After section 5, warm up with 3B and repeat section 4 three times.
SET search_path = lei_project, public;
SET pg_trgm.similarity_threshold = 0.30;
EXPLAIN (ANALYZE, BUFFERS)
SELECT e.lei, e.nom, similarity(e.name_key, normalize_name('NET ZERO 20550')) AS score
FROM entity e
WHERE e.name_key % normalize_name('NET ZERO 20550')
ORDER BY score DESC, e.lei
LIMIT 1;

-- 5. Create the GIN index once, after recording the before measurements.
SET search_path = lei_project, public;
CREATE INDEX entity_name_gin ON entity USING gin (name_key gin_trgm_ops);
SELECT pg_relation_size('entity_name_gin') AS gin_bytes,
       pg_size_pretty(pg_relation_size('entity_name_gin')) AS gin_size;

-- 6. Evaluate all 1,000 queries.
SET search_path = lei_project, public;
SET pg_trgm.similarity_threshold = 0.30;
WITH predictions AS (
SELECT q.query_id, q.saisie, q.lei_attendu, x.lei AS exact_lei,
       f.lei AS fuzzy_lei, f.score
FROM noisy_query q
LEFT JOIN LATERAL (
  SELECT e.lei FROM entity e WHERE e.name_key = q.name_key ORDER BY e.lei LIMIT 1
) x ON true
LEFT JOIN LATERAL (
  SELECT e.lei, similarity(e.name_key, q.name_key) AS score
  FROM entity e WHERE e.name_key % q.name_key
  ORDER BY score DESC, e.lei LIMIT 1
) f ON true
)

SELECT method, count(*) AS total,
       count(*) FILTER (WHERE predicted = lei_attendu) AS correct,
       count(*) FILTER (WHERE predicted <> lei_attendu) AS wrong,
       count(*) FILTER (WHERE predicted IS NULL) AS no_match,
       round(100.0 * count(*) FILTER (WHERE predicted = lei_attendu) / count(*), 2) AS accuracy_pct
FROM predictions
CROSS JOIN LATERAL (VALUES ('exact',exact_lei),('trigram',fuzzy_lei)) m(method,predicted)
GROUP BY method ORDER BY method;
