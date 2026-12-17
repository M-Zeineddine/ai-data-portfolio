\set ON_ERROR_STOP on
\encoding UTF8
\pset pager off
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
\copy entity(lei,nom,ville,pays) FROM 'data/lei_noms.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
\copy noisy_query(saisie,lei_attendu) FROM 'data/requetes_bruitees.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')
UPDATE entity SET name_key = normalize_name(nom);
UPDATE noisy_query SET name_key = normalize_name(saisie);
CREATE INDEX entity_exact_idx ON entity (name_key, lei);
ANALYZE entity;
ANALYZE noisy_query;
COMMIT;

SELECT version();
\dx
SELECT (SELECT count(*) FROM entity) AS entities,
       (SELECT count(*) FROM noisy_query) AS test_queries,
       (SELECT count(*) FROM (SELECT name_key FROM entity GROUP BY name_key HAVING count(*) > 1) d) AS duplicate_name_keys;

SET pg_trgm.similarity_threshold = 0.30;
\set example 'NET ZERO 20550'
SELECT e.lei, e.nom FROM entity e WHERE e.name_key = normalize_name(:'example');
\ir search.sql
SELECT q.saisie, e.nom AS intended_name, q.lei_attendu
FROM noisy_query q JOIN entity e ON e.lei = q.lei_attendu WHERE q.saisie = :'example';
\echo Before GIN (warm-up then three measured executions)
\ir search.sql
\ir explain.sql
\ir explain.sql
\ir explain.sql

CREATE INDEX entity_name_gin ON entity USING gin (name_key gin_trgm_ops);
SELECT pg_relation_size('entity_name_gin') AS gin_bytes,
       pg_size_pretty(pg_relation_size('entity_name_gin')) AS gin_size;
\echo After GIN (warm-up then three measured executions)
\ir search.sql
\ir explain.sql
\ir explain.sql
\ir explain.sql

CREATE TEMP TABLE predictions AS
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
) f ON true;

SELECT method, count(*) AS total,
       count(*) FILTER (WHERE predicted = lei_attendu) AS correct,
       count(*) FILTER (WHERE predicted <> lei_attendu) AS wrong,
       count(*) FILTER (WHERE predicted IS NULL) AS no_match,
       round(100.0 * count(*) FILTER (WHERE predicted = lei_attendu) / count(*), 2) AS accuracy_pct
FROM predictions
CROSS JOIN LATERAL (VALUES ('exact',exact_lei),('trigram',fuzzy_lei)) m(method,predicted)
GROUP BY method ORDER BY method;

SELECT p.query_id,p.saisie,t.nom AS expected_name,f.nom AS returned_name,p.score
FROM predictions p JOIN entity t ON t.lei=p.lei_attendu
LEFT JOIN entity f ON f.lei=p.fuzzy_lei
WHERE p.fuzzy_lei IS DISTINCT FROM p.lei_attendu ORDER BY p.query_id LIMIT 8;

\copy (SELECT * FROM predictions ORDER BY query_id) TO 'evidence/predictions.csv' WITH (FORMAT csv, HEADER true, ENCODING 'UTF8')

