from collections import defaultdict

from src.utils.helpers import GOLD_DIR, SILVER_DIR, ensure_dirs, read_jsonl, write_jsonl


def _daily_sales(orders):
    totals = defaultdict(lambda: {"orders": 0, "revenue_usd": 0.0})
    for row in orders:
        order_date = row.get("order_date")
        if not order_date:
            continue
        day = order_date[:10]
        totals[day]["orders"] += 1
        totals[day]["revenue_usd"] += float(row.get("total_amount", 0))

    output = []
    for day, metrics in sorted(totals.items()):
        output.append({
            "sales_date": day,
            "order_count": metrics["orders"],
            "revenue_usd": round(metrics["revenue_usd"], 2),
        })
    return output


def _status_summary(orders):
    counts = defaultdict(int)
    revenue = defaultdict(float)
    for row in orders:
        status = row.get("status", "unknown")
        counts[status] += 1
        revenue[status] += float(row.get("total_amount", 0))
    return [
        {
            "status": status,
            "order_count": counts[status],
            "revenue_usd": round(revenue[status], 2),
        }
        for status in sorted(counts)
    ]


def _top_products(order_items, limit=10):
    metrics = defaultdict(lambda: {"quantity": 0, "revenue": 0.0, "name": None, "category": None})
    for row in order_items:
        pid = row.get("product_id")
        if pid is None:
            continue
        metrics[pid]["quantity"] += int(row.get("quantity", 0))
        metrics[pid]["revenue"] += float(row.get("line_total", 0))
        metrics[pid]["name"] = row.get("product_name")
        metrics[pid]["category"] = row.get("category")

    ranked = sorted(metrics.items(), key=lambda item: item[1]["revenue"], reverse=True)[:limit]
    return [
        {
            "product_id": pid,
            "product_name": agg["name"],
            "category": agg["category"],
            "quantity_sold": agg["quantity"],
            "revenue_usd": round(agg["revenue"], 2),
        }
        for pid, agg in ranked
    ]


def run_gold() -> dict:
    ensure_dirs()
    orders = read_jsonl(SILVER_DIR / "orders_silver.jsonl")
    order_items = read_jsonl(SILVER_DIR / "order_items_silver.jsonl")

    daily = _daily_sales(orders)
    status = _status_summary(orders)
    top_products = _top_products(order_items)

    write_jsonl(GOLD_DIR / "daily_sales_gold.jsonl", daily)
    write_jsonl(GOLD_DIR / "order_status_gold.jsonl", status)
    write_jsonl(GOLD_DIR / "top_products_gold.jsonl", top_products)

    return {
        "daily_sales_gold.jsonl": len(daily),
        "order_status_gold.jsonl": len(status),
        "top_products_gold.jsonl": len(top_products),
    }


if __name__ == "__main__":
    print(run_gold())
