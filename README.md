# Project 3: SQL Data Analysis

SQL queries that filter, group and summarise 1,200 order records.

## Folder map
| Path | Contents |
|---|---|
| `sql/00_schema.sql` | Table definition |
| `sql/01_select_where_order.sql` | SELECT, WHERE, LIKE, ORDER BY (Q01-Q04) |
| `sql/02_aggregations.sql` | COUNT, SUM, AVG and NULL handling (Q05-Q06) |
| `sql/03_group_by.sql` | GROUP BY analysis (Q07-Q14) |
| `sql/04_having_and_share.sql` | HAVING and percentage contribution (Q15-Q19) |
| `sql/05_execution_order.sql` | Execution order and the alias trap (Q20-Q21) |
| `src/` | Loader, report builder and result check (Python) |
| `data/Cleaned_Dataset.csv` | Input, from Project 1 |
| `shop.db` | SQLite database with the data already loaded |
| `outputs/SQL_Analysis_Report.pdf` | Findings, queries and results |
| `outputs/Query_Results.xlsx`, `outputs/results/` | Full query output |

## Run the queries
To try a query, open `shop.db` in DB Browser for SQLite and paste it in.

To rebuild everything:

    pip install -r requirements.txt
    python src/run_queries.py
    python src/verify.py

`verify.py` recalculates every result with pandas and reports any mismatch.

The queries use SQL that also runs on PostgreSQL.

## Words used
- **Gross value**: the sum of all order totals, including cancelled and returned orders.
- **NULL**: a missing value.
- **Alias**: a new name given to a column in a query.
