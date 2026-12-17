# AI & Data Portfolio

A collection of AI/ML and data management projects, from university coursework and personal work.

| Project | Description | Stack |
|---|---|---|
| [emotion-mlp-fer2013](emotion-mlp-fer2013/) | Facial emotion classification on FER2013 with PCA + MLPs (1 vs 2 hidden layers), tracked with MLflow and orchestrated with Airflow | PyTorch, scikit-learn, MLflow, Airflow, Docker |
| [technova-sales-dashboard](technova-sales-dashboard/) | Guided mini-project: sales data analysis and visualization for TechNova, with exploratory charts and an interactive regional view | Python, pandas, matplotlib/plotly, Jupyter |
| [bandejaclub-powerbi](bandejaclub-powerbi/) | BandejaClub sales dashboard and data quality report built in Power BI, with supporting management memo and technical appendix | Power BI, Excel |
| [typo-tolerant-company-matching](typo-tolerant-company-matching/) | Team project: matched noisy, hand-typed company names to official LEIs across 14,229 entities using PostgreSQL trigram similarity, reaching 87.2% top-1 accuracy vs 12.4% for exact matching, with a GIN index benchmark (~276x speedup) | PostgreSQL, pg_trgm |
| [spark-rdd-sales-analysis](spark-rdd-sales-analysis/) *(in progress)* | RDD transformations/actions on a sales dataset, with a performance comparison on a 100k-row dataset | PySpark, Docker |

Each project folder has its own README with details on the dataset, approach, and results.
