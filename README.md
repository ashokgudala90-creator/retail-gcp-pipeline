# Retail Data Pipeline on GCP

An end-to-end data engineering practice project. It loads retail CSV files into BigQuery, cleans them in layers, and shows the results in a Metabase dashboard. All data is generated sample data.

## Architecture

```mermaid
flowchart LR
    A[CSV files] --> B[Cloud Storage]
    B --> C[Bronze]
    C --> D[Silver]
    D --> E[Gold]
    E --> F[Metabase]
    G[Airflow] -. runs every 10 minutes .-> C
```

## Tools

| Tool | Purpose |
|---|---|
| Cloud Storage | Stores incoming CSV files |
| BigQuery | Data warehouse and notebooks |
| Airflow (Cloud Composer) | Schedules and runs the pipeline |
| Python and SQL | Loading and transformation |
| Metabase (Docker) | Dashboard |

## How it works

| Step | Notebook | What it does |
|---|---|---|
| 1 | `01_discard` | Moves files with a wrong name or wrong columns to `Discard/` |
| 2 | `02_load_to_bronz` | Loads new files as raw data, with load time and file name |
| 3 | `03_bronz_to_silver` | Cleans the data and merges it by ID |
| 4 | `04_silver_to_gold` | Joins the tables into `sales_details` for reporting |
| 5 | `05_archive` | Moves loaded files to `Archive/` |

Before these steps, Airflow checks for new files. It skips the run if there are none, or if a file was uploaded in the last 5 minutes.

## Data layers

| Layer | Dataset | Contents |
|---|---|---|
| Bronze | `retail_bronze` | Raw data, including duplicates and bad rows |
| Silver | `retail_silver` | Clean data with no duplicate IDs |
| Gold | `retail_gold` | `sales_details` table and 5 reporting views |

**Source tables:** customers, products, orders, order_items, payments, returns

**Gold views:** daily_sales, product_sales, customer_sales, payment_summary, return_summary

## Key features

- **Incremental loads:** only files uploaded after the last load are processed
- **No duplicates:** `MERGE` updates existing records and inserts new ones
- **File checks:** invalid files are kept apart from good files
- **Traceability:** every Bronze row stores its source file and load time

## Dashboard

The Sales Overview page in Metabase shows revenue, orders, units sold, average order value, monthly revenue, order status and revenue by category. It has date, city and category filters.

## Results with sample data

| Measure | Value |
|---|---|
| Orders | 3,150 |
| Sales rows | 4,828 |
| Delivered revenue | 23,861,324 |

## Project structure

```
retail-gcp-pipeline/
├── dags/
│   └── Retail.py
├── notebooks/
│   ├── 01_discard.ipynb
│   ├── 02_load_to_bronz.ipynb
│   ├── 03_bronz_to_silver.ipynb
│   ├── 04_silver_to_gold.ipynb
│   └── 05_archive.ipynb
└── README.md
```

## What I learned

- Building a Bronze, Silver and Gold data model
- Loading data incrementally with timestamps and `MERGE`
- Running BigQuery notebooks from Airflow
- Finding and fixing failed Airflow tasks using logs
- Using service accounts with only the access they need

## Next steps

- Add the Products and Payments dashboard pages
- Add the SQL that creates the tables and views
