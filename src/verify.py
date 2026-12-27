"""Recompute every query with pandas (no SQL) and compare with the SQL results."""
import pandas as pd

from run_queries import ROOT, build_db, run_all

df = pd.read_csv(ROOT / "data" / "Cleaned_Dataset.csv")
df.columns = ["order_id", "order_date", "customer_id", "product", "quantity", "unit_price",
              "shipping_address", "payment_method", "order_status", "tracking_number",
              "items_in_cart", "coupon_code", "referral_source", "total_price"]
df["order_year"] = df.order_date.str[:4]
df["order_month"] = df.order_date.str[:7]
df["lost"] = df.order_status.isin(["Cancelled", "Returned"]).astype(int)
done = df[df.order_status.isin(["Delivered", "Shipped"])]
total = df.total_price.sum()


def grp(key, frame=df):
    g = frame.groupby(key)
    return pd.DataFrame({"orders": g.size(), "units": g.quantity.sum(),
                         "gross_value": g.total_price.sum(),
                         "completed_value": g.total_price.sum(),
                         "avg_order_value": g.total_price.mean(),
                         "lost_orders": g.lost.sum()}).reset_index()


def top(frame, by, ascending):
    return frame.sort_values(by, ascending=ascending, kind="stable")


def expected():
    big = top(df, ["total_price", "order_id"], [False, True])
    yield "Q01", big.head(10)
    yield "Q02", big[(big["product"] == "Laptop") & (big.order_status == "Cancelled")]
    yield "Q03", big[big.total_price >= 3000]
    yield "Q04", top(df[df.coupon_code.str.startswith("SAVE")],
                     ["order_date", "order_id"], [False, True]).head(15)
    yield "Q05", pd.DataFrame([{"orders": len(df), "customers": df.customer_id.nunique(),
                                "gross_value": total, "avg_order_value": df.total_price.mean(),
                                "avg_quantity": df.quantity.mean(),
                                "smallest_order": df.total_price.min(),
                                "largest_order": df.total_price.max()}])
    used = df[df.coupon_code != "NO_COUPON"]
    yield "Q06", pd.DataFrame([{"all_rows": len(df), "rows_with_coupon": len(used),
                                "rows_without_coupon": len(df) - len(used),
                                "avg_all_orders": df.total_price.mean(),
                                "avg_coupon_orders_only": used.total_price.mean()}])
    for qid, key, by, asc in [
            ("Q07", "product", ["gross_value", "product"], [False, True]),
            ("Q08", "order_status", ["gross_value", "order_status"], [False, True]),
            ("Q09", "referral_source", ["gross_value", "referral_source"], [False, True]),
            ("Q10", "payment_method", ["orders", "payment_method"], [False, True]),
            ("Q11", "coupon_code", ["orders", "coupon_code"], [False, True]),
            ("Q12", "quantity", ["quantity"], [True]),
            ("Q14", "order_month", ["order_month"], [True])]:
        yield qid, top(grp(key), by, asc)
    yield "Q13", grp("order_year", df[df.order_date.str[5:7] <= "06"])
    c = grp("customer_id")
    yield "Q15", top(c[c.orders > 1], ["gross_value", "customer_id"], [False, True])
    p = grp("product", done)
    yield "Q16", top(p[p.completed_value > 70000], ["completed_value", "product"], [False, True])
    p = grp("product")
    p["pct_of_total"] = 100 * p.gross_value / total
    yield "Q17", top(p, ["gross_value", "product"], [False, True])
    s = grp("order_status")
    s["pct_of_orders"] = 100 * s.orders / len(df)
    s["pct_of_value"] = 100 * s.gross_value / total
    # sort on the rounded share (as the query does), but compare unrounded values
    s["rank"] = s.pct_of_value.round(1)
    yield "Q18", top(s, ["rank", "order_status"], [False, True])
    p["lost_rate_pct"] = (100 * p.lost_orders / p.orders).round(1)
    yield "Q19", top(p, ["lost_rate_pct", "product"], [False, True])
    r = top(df[df.total_price > 3000], ["total_price", "order_id"], [False, True])
    yield "Q20", r.assign(rev=r.total_price)
    g = grp("referral_source", done)
    g["completed_orders"] = g.orders
    yield "Q21", top(g[g.orders >= 80], ["completed_value", "referral_source"], [False, True])


def same(a, b, column):
    if isinstance(a, str):
        return a == b
    # values rounded in SQL may differ from the unrounded figure by half a unit
    tol = 0.051 if "pct" in column else 0.0051
    return abs(float(a) - float(b)) <= tol


def main():
    results = run_all(build_db())
    checked, failed = 0, []
    for qid, exp in expected():
        r = results[qid]
        got = r["rows"]
        want = exp[r["columns"]].values.tolist()
        ok = len(got) == len(want) and all(
            same(a, b, c) for g, w in zip(got, want) for a, b, c in zip(g, w, r["columns"]))
        checked += 1
        if not ok:
            failed.append(qid)
    print(f"{checked} of {len(results)} queries checked, {len(failed)} mismatches {failed}")
    raise SystemExit(1 if failed or checked != len(results) else 0)


if __name__ == "__main__":
    main()
