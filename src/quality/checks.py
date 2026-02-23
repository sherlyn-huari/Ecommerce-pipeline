from src.utils.helpers import GOLD_DIR, SILVER_DIR, read_jsonl


def _check_non_empty(name, rows, errors):
    if not rows:
        errors.append(f"{name} is empty")


def _check_required_fields(name, rows, required_fields, errors):
    for idx, row in enumerate(rows, start=1):
        missing = [field for field in required_fields if row.get(field) in (None, "")]
        if missing:
            errors.append(f"{name} row {idx} missing fields: {', '.join(missing)}")
            if len(errors) >= 20:
                return


def _check_unique(name, rows, key, errors):
    seen = set()
    for idx, row in enumerate(rows, start=1):
        value = row.get(key)
        if value in seen:
            errors.append(f"{name} duplicate {key}: {value} at row {idx}")
            if len(errors) >= 20:
                return
        seen.add(value)


def run_quality_checks():
    errors = []

    orders = read_jsonl(SILVER_DIR / "orders_silver.jsonl")
    order_items = read_jsonl(SILVER_DIR / "order_items_silver.jsonl")
    daily_sales = read_jsonl(GOLD_DIR / "daily_sales_gold.jsonl")

    _check_non_empty("orders_silver", orders, errors)
    _check_non_empty("order_items_silver", order_items, errors)
    _check_non_empty("daily_sales_gold", daily_sales, errors)

    _check_required_fields("orders_silver", orders, ["order_id", "customer_id", "total_amount", "status"], errors)
    _check_required_fields("order_items_silver", order_items, ["order_id", "product_id", "quantity", "line_total"], errors)
    _check_unique("orders_silver", orders, "order_id", errors)

    total_orders_revenue = round(sum(float(r.get("total_amount", 0)) for r in orders), 2)
    total_daily_revenue = round(sum(float(r.get("revenue_usd", 0)) for r in daily_sales), 2)
    if total_orders_revenue != total_daily_revenue:
        errors.append(
            f"Revenue mismatch: orders_silver={total_orders_revenue} vs daily_sales_gold={total_daily_revenue}"
        )

    if errors:
        return {"status": "failed", "errors": errors}
    return {
        "status": "passed",
        "metrics": {
            "orders": len(orders),
            "order_items": len(order_items),
            "daily_sales_rows": len(daily_sales),
            "total_revenue_usd": total_orders_revenue,
        },
    }


if __name__ == "__main__":
    result = run_quality_checks()
    print(result)
    if result["status"] != "passed":
        raise SystemExit(1)
