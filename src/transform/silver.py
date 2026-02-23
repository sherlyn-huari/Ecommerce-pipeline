from collections import defaultdict

from src.utils.helpers import BRONZE_DIR, SILVER_DIR, ensure_dirs, read_jsonl, write_jsonl


def _flatten_orders(order_rows):
    flat_orders = []
    flat_order_items = []
    seen_order_ids = set()

    for row in order_rows:
        order_id = row.get("order_id")
        if not order_id or order_id in seen_order_ids:
            continue
        seen_order_ids.add(order_id)

        customer = row.get("customer", {})
        payment = row.get("payment", {})
        items = row.get("items", [])

        flat_orders.append({
            "order_id": order_id,
            "order_date": row.get("order_date"),
            "status": row.get("status"),
            "customer_id": customer.get("customer_id"),
            "customer_name": customer.get("name"),
            "customer_email": customer.get("email"),
            "city": (customer.get("address") or {}).get("city"),
            "zipcode": (customer.get("address") or {}).get("zipcode"),
            "payment_method": payment.get("method"),
            "currency": payment.get("currency", "USD"),
            "total_amount": float(payment.get("total_amount", 0)),
            "_ingested_at": row.get("_ingested_at"),
        })

        for item in items:
            qty = int(item.get("quantity", 0))
            unit_price = float(item.get("unit_price", 0))
            flat_order_items.append({
                "order_id": order_id,
                "product_id": item.get("product_id"),
                "product_name": item.get("name"),
                "category": item.get("category"),
                "quantity": qty,
                "unit_price": unit_price,
                "line_total": round(qty * unit_price, 2),
                "_ingested_at": row.get("_ingested_at"),
            })

    return flat_orders, flat_order_items


def _clean_products(product_rows):
    products = []
    for row in product_rows:
        products.append({
            "product_id": row.get("id"),
            "title": row.get("title"),
            "price": float(row.get("price", 0)),
            "category": row.get("category"),
            "rating_rate": float((row.get("rating") or {}).get("rate", 0)),
            "rating_count": int((row.get("rating") or {}).get("count", 0)),
            "_ingested_at": row.get("_ingested_at"),
        })
    return products


def _clean_users(user_rows):
    users = []
    for row in user_rows:
        name = row.get("name") or {}
        address = row.get("address") or {}
        users.append({
            "customer_id": row.get("id"),
            "full_name": f"{name.get('firstname', '')} {name.get('lastname', '')}".strip(),
            "email": row.get("email"),
            "username": row.get("username"),
            "city": address.get("city"),
            "zipcode": address.get("zipcode"),
            "_ingested_at": row.get("_ingested_at"),
        })
    return users


def _clean_exchange_rates(rate_rows):
    flattened = []
    for row in rate_rows:
        for currency, value in (row.get("rates") or {}).items():
            flattened.append({
                "timestamp": row.get("timestamp"),
                "base": row.get("base", "USD"),
                "currency": currency,
                "rate": float(value),
                "_ingested_at": row.get("_ingested_at"),
            })
    return flattened


def run_silver() -> dict:
    ensure_dirs()
    summary = {}

    products = _clean_products(read_jsonl(BRONZE_DIR / "products_bronze.jsonl"))
    users = _clean_users(read_jsonl(BRONZE_DIR / "users_bronze.jsonl"))
    rates = _clean_exchange_rates(read_jsonl(BRONZE_DIR / "exchange_rates_bronze.jsonl"))
    orders, order_items = _flatten_orders(read_jsonl(BRONZE_DIR / "orders_bronze.jsonl"))

    write_jsonl(SILVER_DIR / "products_silver.jsonl", products)
    write_jsonl(SILVER_DIR / "users_silver.jsonl", users)
    write_jsonl(SILVER_DIR / "exchange_rates_silver.jsonl", rates)
    write_jsonl(SILVER_DIR / "orders_silver.jsonl", orders)
    write_jsonl(SILVER_DIR / "order_items_silver.jsonl", order_items)

    summary["products_silver.jsonl"] = len(products)
    summary["users_silver.jsonl"] = len(users)
    summary["exchange_rates_silver.jsonl"] = len(rates)
    summary["orders_silver.jsonl"] = len(orders)
    summary["order_items_silver.jsonl"] = len(order_items)
    return summary


if __name__ == "__main__":
    print(run_silver())
