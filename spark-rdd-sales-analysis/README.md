# Spark RDD Sales Analysis (in progress)

> **Status: not finished yet.** This folder holds the lab brief and data; the notebook/solution will be added once the lab is complete.

ECE M2 Big Data Infrastructures final lab: first steps with Apache Spark and RDDs, using PySpark in a Docker/Jupyter environment (`jupyter/pyspark-notebook`).

## Goal
Work with RDDs (create, transform, act) on a sales dataset: map/filter/flatMap/reduceByKey/sortBy/distinct/join, lazy evaluation, partitions, and a performance comparison on a larger dataset (`sales_big.csv`, 100k rows) using the Spark Web UI (port 4040).

## Data
- `data/regions.csv` — region reference table (region, chef_lieu, pays)
- `data/sales.csv` — 200 sales records (id, date, produit, categorie, quantite, prix_unitaire, region)
- `data/sales_big.csv` — 100,000-row version of the sales data, for performance/partitioning experiments

## Stack
PySpark, Docker, Jupyter

## To do
- [ ] Complete the RDD transformations/actions exercises
- [ ] Add the notebook with the full solution
- [ ] Add results/benchmarks (e.g. partition counts, execution times from Spark UI)
