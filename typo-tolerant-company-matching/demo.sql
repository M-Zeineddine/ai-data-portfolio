\set ON_ERROR_STOP on
\encoding UTF8
\pset pager off
SET search_path = lei_project, public;
SET pg_trgm.similarity_threshold = 0.30;
\set example 'NET ZERO 20550'
\echo Normalized exact result
SELECT lei, nom FROM entity WHERE name_key = normalize_name(:'example') ORDER BY lei LIMIT 1;
\echo Trigram result
\ir search.sql
\echo Expected LEI from the supplied test set
SELECT saisie, lei_attendu FROM noisy_query WHERE saisie = :'example';

