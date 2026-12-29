## Dashboard

The Metabase dashboard has 3 pages:

1. **Retail sales summary:** sales, orders, monthly trend, order status, city and category
2. **Products & Customers:** top products, brands, cities and revenue per customer
3. **Returns:** return rate, reasons, categories, cities and top returned products

See the [dashboard PDF](Retail_Sales_Report.pdf). Page 1 includes all order statuses. Page 2 shows delivered orders only.

## Results with sample data

| Measure | Value |
|---|---|
| Orders | 3,150 |
| Sales rows | 4,828 |
| Delivered revenue | 23,861,324 |

## Project structure

```
retail-gcp-pipeline/
├── Sampledata/
│   ├── batch_1/
│   └── batch_2/
├── dags/
│   └── Retail.py
├── notebooks/
│   ├── 01_discard.ipynb
│   ├── 02_load_to_bronz.ipynb
│   ├── 03_bronz_to_silver.ipynb
│   ├── 04_silver_to_gold.ipynb
│   └── 05_archive.ipynb
├── README.md
└── Retail_Sales_Report.pdf
```

## What I learned

- Building a Bronze, Silver and Gold data model
- Loading data incrementally with timestamps and `MERGE`
- Running BigQuery notebooks from Airflow
- Finding and fixing failed Airflow tasks using logs
- Using service accounts with only the access they need

## Next steps

- Add the SQL that creates the tables and views
