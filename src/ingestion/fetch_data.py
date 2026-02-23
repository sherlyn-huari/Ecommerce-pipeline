import json
import random
from datetime import datetime
from pathlib import Path

import requests
RAW_DIR = Path("data/raw")


def _ensure_raw_dir():
    RAW_DIR.mkdir(parents=True, exist_ok=True)


def _write_jsonl(path: Path, records, mode="w"):
    with path.open(mode, encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")


def fetch_products():
    _ensure_raw_dir()
    response = requests.get("https://fakestoreapi.com/products", timeout=30)
    response.raise_for_status()
    products = response.json()
    _write_jsonl(RAW_DIR / "products.jsonl", products)
    print(f"Fetched {len(products)} products from API")
    return products


def fetch_users():
    _ensure_raw_dir()
    response = requests.get("https://fakestoreapi.com/users", timeout=30)
    response.raise_for_status()
    users = response.json()
    _write_jsonl(RAW_DIR / "users.jsonl", users)
    print(f"Fetched {len(users)} users from API")
    return users


def fetch_exchange_rates():
    _ensure_raw_dir()
    response = requests.get("https://open.er-api.com/v6/latest/USD", timeout=30)
    response.raise_for_status()
    rates = response.json()
    payload = {
        "timestamp": datetime.now().isoformat(),
        "base": "USD",
        "rates": rates.get("rates", {}),
    }
    _write_jsonl(RAW_DIR / "exchange_rates.jsonl", [payload])
    print("Fetched live exchange rates")
    return payload["rates"]


def _next_order_sequence() -> int:
    path = RAW_DIR / "orders.jsonl"
    if not path.exists():
        return 1

    latest_seq = 0
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            order = json.loads(line)
            order_id = order.get("order_id", "")
            try:
                latest_seq = max(latest_seq, int(order_id.split("_")[-1]))
            except (ValueError, IndexError):
                continue
    return latest_seq + 1

def generate_orders(products, users, n=100):
    _ensure_raw_dir()
    statuses = ["completed", "pending", "cancelled", "refunded"]
    orders = []
    next_seq = _next_order_sequence()
    run_ts = datetime.now()

    for idx in range(n):
        user = random.choice(users)
        selected = random.sample(products, random.randint(1, 3))
        items = [{
            "product_id": p["id"],
            "name": p["title"],
            "category": p["category"],
            "unit_price": p["price"],
            "quantity": random.randint(1, 4)
        } for p in selected]

        total = sum(i["unit_price"] * i["quantity"] for i in items)
        order_num = next_seq + idx

        orders.append({
            "order_id": f"ORD_{run_ts.strftime('%Y%m%d')}_{order_num:04d}",
            "order_date": run_ts.isoformat(),
            "status": random.choice(statuses),
            "customer": {
                "customer_id": user["id"],
                "name": f"{user['name']['firstname']} {user['name']['lastname']}",
                "email": user['email'],
                "address": {
                    "city":  user["address"]["city"],
                    "zipcode": user["address"]["zipcode"]
                }
            },
            "items": items,
            "payment": {
                "method": random.choice(["credit_card", "apple_pay"]),
                "total_amount": round(total, 2),
                "currency": "USD"
            }
        })
    _write_jsonl(RAW_DIR / "orders.jsonl", orders, mode="a")

    print(f"Generated {len(orders)} new orders")
    return orders


if __name__ == "__main__":
    products = fetch_products()
    users = fetch_users()
    fetch_exchange_rates()
    generate_orders(products, users)
