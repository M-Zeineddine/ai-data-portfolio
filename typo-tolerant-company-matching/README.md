# Typo-Tolerant Company Name Matching

Team project (Advanced Databases) matching noisy, hand-typed company names to their official entity IDs (LEI) across 14,000+ entities in PostgreSQL.

- **87% matching accuracy**, vs **12%** for exact string matching
- Uses PostgreSQL fuzzy/similarity matching (see `lei_matching_full.sql`) against a reference list of official company names (`lei_noms.csv`)
- Evaluated against a set of noisy, hand-typed test queries (`requetes_bruitees.csv`)
- `matching_results.csv`: sample of typed input vs expected vs matched company name, with a similarity score
- `LEI-matching.pdf` / `.pptx`: project presentation

## Stack
PostgreSQL, SQL (fuzzy string matching / trigram similarity)
