"""Build shop.db from the cleaned CSV, run every query in sql/, save the results."""
import csv
import re
import sqlite3
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font

ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / "shop.db"
OUT = ROOT / "outputs"
CSV_COLUMNS = ["OrderID", "Date", "CustomerID", "Product", "Quantity", "UnitPrice",
               "ShippingAddress", "PaymentMethod", "OrderStatus", "TrackingNumber",
               "ItemsInCart", "CouponCode", "ReferralSource", "TotalPrice"]


def build_db():
    with open(ROOT / "data" / "Cleaned_Dataset.csv", newline="", encoding="utf-8-sig") as f:
        rows = [[r[c] for c in CSV_COLUMNS] for r in csv.DictReader(f)]
    con = sqlite3.connect(DB)
    con.executescript((ROOT / "sql" / "00_schema.sql").read_text())
    con.executemany(f"INSERT INTO orders VALUES ({','.join('?' * len(CSV_COLUMNS))})", rows)
    con.commit()
    return con


def load_queries():
    """Return [(id, title, sql, file)] from the '-- name: ID | title' blocks."""
    queries = []
    for path in sorted((ROOT / "sql").glob("0[1-9]_*.sql")):
        parts = re.split(r"^-- name: (\w+) \| (.+)$", path.read_text(), flags=re.M)
        for qid, title, body in zip(parts[1::3], parts[2::3], parts[3::3]):
            sql = body[: body.rindex(";") + 1]
            # a comment can follow the semicolon on the same line
            tail = body[len(sql):].split("\n", 1)[0]
            queries.append((qid, title.strip(), (sql + tail).strip(), path.name))
    return queries


def run_all(con):
    results = {}
    for qid, title, sql, file in load_queries():
        cur = con.execute(sql)
        results[qid] = {"title": title, "sql": sql, "file": file,
                        "columns": [d[0] for d in cur.description], "rows": cur.fetchall()}
    return results


def save(results):
    (OUT / "results").mkdir(parents=True, exist_ok=True)
    wb = Workbook()
    wb.remove(wb.active)
    for qid, r in results.items():
        with open(OUT / "results" / f"{qid}.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(r["columns"])
            w.writerows(r["rows"])
        ws = wb.create_sheet(qid)
        ws.append([r["title"]])
        ws.append(r["columns"])
        for row in r["rows"]:
            ws.append(list(row))
        for cell in ws[1] + ws[2]:
            cell.font = Font(bold=True)
        for i, name in enumerate(r["columns"]):
            ws.column_dimensions[chr(65 + i)].width = max(14, len(name) + 3)
        ws.freeze_panes = "A3"
    wb.save(OUT / "Query_Results.xlsx")


def main():
    con = build_db()
    results = run_all(con)
    save(results)
    plan = con.execute("EXPLAIN QUERY PLAN " + results["Q07"]["sql"]).fetchall()
    con.close()
    from report import build
    build(results, [row[-1] for row in plan])
    print(f"Ran {len(results)} queries. Results are in {OUT}")


if __name__ == "__main__":
    main()
