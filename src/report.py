"""Plain PDF report (Times 12 pt, black, no fills). All figures come from the query results."""
from xml.sax.saxutils import escape

from reportlab import rl_config
rl_config.canvas_basefontname = "Times-Roman"
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (CondPageBreak, KeepTogether, Paragraph, SimpleDocTemplate, Spacer,
                                Table, TableStyle)

from run_queries import OUT

body = ParagraphStyle("b", fontName="Times-Roman", fontSize=12, leading=15, spaceAfter=6,
                      bulletFontName="Times-Roman", bulletFontSize=12)
head = ParagraphStyle("h", parent=body, fontName="Times-Bold", spaceBefore=10, keepWithNext=True)
code = ParagraphStyle("c", parent=body, leftIndent=18, leading=14, spaceBefore=2)
bullet = ParagraphStyle("u", parent=body, leftIndent=18, bulletIndent=4, spaceAfter=3)

NOTES = {
    "Q01": "Every one of the ten largest orders is for five units.",
    "Q02": "Equality conditions joined with AND isolate one product and one status.",
    "Q03": "A numeric threshold isolates the high-value orders.",
    "Q04": "LIKE 'SAVE%' matches any coupon code that begins with SAVE.",
    "Q05": "Baseline figures for the whole table.",
    "Q06": "COUNT(*) counts every row. COUNT(column) and AVG skip NULLs, so the two averages differ.",
    "Q07": "Chair and Printer lead on gross value; Phone is lowest.",
    "Q08": "Cancelled is the largest status by value.",
    "Q09": "Instagram brings the most orders and value.",
    "Q10": "Online has the most orders; Credit Card has the highest average order value.",
    "Q11": "Average order value is similar with and without a coupon.",
    "Q12": "Average order value rises with each extra unit.",
    "Q13": "The same six months are compared because 2025 has no data after June.",
    "Q14": "Monthly totals move up and down sharply.",
    "Q15": "Very few customers ordered more than once.",
    "Q16": "WHERE removes rows before grouping; HAVING removes groups after totals are calculated.",
    "Q17": "Percentage contribution uses a subquery for the grand total.",
    "Q18": "Shares of order count and of value, side by side.",
    "Q19": "A CASE expression inside SUM counts cancelled and returned orders per product.",
    "Q20": "WHERE uses the column name; ORDER BY can use the alias.",
    "Q21": "Numbers in the comments show the order in which the database applies each clause.",
}


def fmt(column, value):
    if value is None:
        return "NULL"
    if column in ("quantity", "order_year", "order_month"):
        return str(value)
    money = any(k in column for k in ("price", "value", "order", "rev")) and column not in (
        "orders", "lost_orders", "completed_orders", "order_id", "order_status", "order_date")
    if money and isinstance(value, (int, float)) and "pct" not in column:
        return f"{value:,.2f}"
    if isinstance(value, int):
        return f"{value:,}"
    if isinstance(value, float):
        return f"{value:,.1f}" if "pct" in column else f"{value:,.2f}"
    return str(value)


def table(rows, header=True):
    t = Table(rows, hAlign="LEFT", repeatRows=1 if header else 0)
    style = [("FONT", (0, 0), (-1, -1), "Times-Roman", 12),
             ("GRID", (0, 0), (-1, -1), 0.5, colors.black),
             ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        style.append(("FONT", (0, 0), (-1, 0), "Times-Bold", 12))
    t.setStyle(TableStyle(style))
    return t


def result_table(r):
    cols, rows = r["columns"], r["rows"]
    if len(rows) == 1:  # one-row results read better as a two-column list
        return table([["Measure", "Value"]] + [[c, fmt(c, v)] for c, v in zip(cols, rows[0])])
    return table([cols] + [[fmt(c, v) for c, v in zip(cols, row)] for row in rows[:10]])


def sql_block(sql):
    lines = []
    for line in sql.splitlines():
        line = line.rstrip()
        indent = len(line) - len(line.lstrip())
        text = " ".join(line.split())
        lines.append("&nbsp;" * indent + escape(text))
    return Paragraph("<br/>".join(lines), code)


def lookup(results, qid, key_col, key):
    r = results[qid]
    for row in r["rows"]:
        rec = dict(zip(r["columns"], row))
        if rec[key_col] == key:
            return rec
    raise KeyError(key)


def findings(res):
    total = dict(zip(res["Q05"]["columns"], res["Q05"]["rows"][0]))
    lost = [lookup(res, "Q08", "order_status", s) for s in ("Cancelled", "Returned")]
    n_lost = sum(x["orders"] for x in lost)
    v_lost = sum(x["gross_value"] for x in lost)
    share = res["Q17"]["rows"]
    y23, y25 = (lookup(res, "Q13", "order_year", y)["gross_value"] for y in ("2023", "2025"))
    q1, q5 = (lookup(res, "Q12", "quantity", q)["avg_order_value"] for q in (1, 5))
    src = res["Q09"]["rows"][0]
    return [
        f"{total['orders']:,} orders from {total['customers']:,} customers, gross value "
        f"${total['gross_value']:,.0f}, average order ${total['avg_order_value']:,.2f} (Q05).",
        f"{n_lost} orders ({100 * n_lost / total['orders']:.1f}%) were cancelled or returned, "
        f"worth ${v_lost:,.0f} or {100 * v_lost / total['gross_value']:.1f}% of gross value (Q08, Q18).",
        f"{share[0][0]} and {share[1][0]} are the top products at {share[0][2]}% and {share[1][2]}% "
        f"of gross value; {share[-1][0]} is last at {share[-1][2]}% (Q17).",
        f"January to June gross value fell from ${y23:,.0f} in 2023 to ${y25:,.0f} in 2025, "
        f"a drop of {100 * (y23 - y25) / y23:.1f}% (Q13).",
        f"Five-unit orders average ${q5:,.0f} against ${q1:,.0f} for one unit (Q12).",
        f"{src[0]} is the largest referral source with {src[1]} orders and ${src[2]:,.0f} (Q09).",
        f"Only {len(res['Q15']['rows'])} customers placed more than one order (Q15).",
    ]


def build(res, plan):
    doc = SimpleDocTemplate(str(OUT / "SQL_Analysis_Report.pdf"), pagesize=A4,
                            leftMargin=inch, rightMargin=inch, topMargin=inch, bottomMargin=inch,
                            title="SQL Data Analysis - Project 3", author="", creator="", producer="")

    def number(canvas, d):
        canvas.setFont("Times-Roman", 12)
        canvas.drawCentredString(A4[0] / 2, 0.5 * inch, str(d.page))

    P = lambda t, s=body: Paragraph(t, s)
    B = lambda t: Paragraph(t, bullet, bulletText="\u2022")
    story = [P("SQL Data Analysis: Project 3", head),
             P("Objective", head),
             P("Use SQL to filter, sort, group and summarise 1,200 order records and turn the "
               "results into business findings."),
             P("Method: Input, Process, Output", head),
             B("Input: the cleaned dataset from Project 1, loaded into one table named orders "
               "(SQLite), and 21 SELECT queries."),
             B("Process: WHERE filters rows, GROUP BY builds buckets, COUNT, SUM and AVG "
               "summarise them, HAVING filters the buckets and ORDER BY sorts the output."),
             B("Output: the result tables below, also saved as CSV files and one Excel workbook."),
             P("Key findings", head)]
    story += [B(f) for f in findings(res)]
    story += [P("Recommendations", head),
              B("Find out why orders are cancelled or returned before spending more on acquiring "
                "orders. The dataset records no reason, so start by capturing one."),
              B("Test bundles or multi-buy offers. Larger quantities go with larger orders, but "
                "these queries do not show that an offer would cause customers to buy more."),
              B("Track January to June value each year to see whether the decline continues."),
              B("Do not move marketing budget on referral differences alone: the sources are "
                "close and no channel costs are recorded."),
              P("Queries and results", head),
              P("Long results show the first 10 rows. The full output is in the results folder.")]
    for qid, r in res.items():
        story.append(CondPageBreak(3 * inch))
        story.append(P(f"{qid}. {escape(r['title'])}", head))
        story.append(sql_block(r["sql"]))
        story.append(result_table(r))
        count = len(r["rows"])
        shown = f"Showing 10 of {count} rows. " if count > 10 else ""
        story += [Spacer(1, 4), P(shown + escape(NOTES[qid]))]
    story += [CondPageBreak(3 * inch), P("Execution order and the alias trap", head),
              P("SQL is written starting with SELECT but is applied in this order: FROM, WHERE, "
                "GROUP BY, HAVING, SELECT, ORDER BY. A name created in SELECT therefore does not "
                "exist when WHERE runs."),
              sql_block("SELECT total_price AS rev FROM orders WHERE rev > 3000;"),
              P("PostgreSQL rejects this statement because column rev does not exist. SQLite "
                "accepts it as its own extension, so a query that works there can fail elsewhere. "
                "Q20 shows the portable version."),
              P("Query plan", head),
              P("The database chooses how to run a query. SQLite reports this plan for Q07:")]
    story += [B(escape(step)) for step in plan]
    story += [P("Limits", head),
              B("Gross value includes cancelled, returned and pending orders. It is not revenue."),
              B("The currency is not stated in the data; dollars are assumed."),
              B("2025 contains January to June only."),
              B("The NULL demonstration (Q06) recreates NULLs from the NO_COUPON label added "
                "during cleaning."),
              B("Product prices vary very widely within each product, which suggests the data "
                "is simulated.")]
    story[-6:] = [KeepTogether(story[-6:])]
    doc.build(story, onFirstPage=number, onLaterPages=number)
