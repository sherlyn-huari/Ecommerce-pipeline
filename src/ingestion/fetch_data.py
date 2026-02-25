import json
import random
import uuid
from datetime import datetime, timedelta
import requests
from pathlib import Path
from faker import Faker

fake = Faker()

BASE_DIR = Path(__file__).resolve().parent
RAW_DIR = BASE_DIR / "data" / "raw"


def _ensure_raw_dir():
    RAW_DIR.mkdir(parents=True, exist_ok=True)


def _write_jsonl(path, records, mode="w"):
    with path.open(mode, encoding="utf-8") as f:
        for record in records:
            f.write(json.dumps(record) + "\n")


def fetch_products(limit=20):
    _ensure_raw_dir()
    response = requests.get("https://fakestoreapi.com/products", timeout=30)
    response.raise_for_status()
    products = response.json()

    if limit is not None:
        products = products[:limit]
   
    _write_jsonl(RAW_DIR / "products.jsonl", products)
    print(f"Fetched {len(products)} products from API")
    return products


def fetch_customers():
    _ensure_raw_dir()
    response = requests.get("https://fakestoreapi.com/users", timeout=30)
    response.raise_for_status()
    customers = response.json()
    _write_jsonl(RAW_DIR / "users.jsonl", customers)
    print(f"Fetched {len(customers)} users from API")
    return customers


def generate_suppliers(n: int = 20):
    suppliers = []
    for i in range(1, n + 1):
        suppliers.append(
            {
                "supplier_id": i,
                "company_name": fake.company(),
                "address": fake.street_address(),
                "city": fake.city(),
                "region": fake.state_abbr(),
                "postal_code": fake.postcode(),
                "country": fake.country(),
            }
        )
    return suppliers


def generate_categories(products):
    categories = []
    seen = {}
    for product in products:
        category_name = product["category"]
        if category_name in seen:
            continue
        category_id = len(categories) + 1
        seen[category_name] = category_id
        categories.append(
            {
                "category_id": category_id,
                "category_name": category_name,
                "description": product["description"],
            }
        )
    return categories


def generate_products(suppliers, products, categories):
    generated_products = []
    for p in products:
        supplier = random.choice(suppliers)
        category_name = p["category"]
        category_id = None
        for category in categories:
            if category["category_name"] == category_name:
                category_id = category["category_id"]
                break

        if category_id is None:
            continue

        generated_products.append(
            {
                "product_id": p["id"],
                "product_name": p["title"],
                "supplier_id": supplier["supplier_id"],
                "category_id": category_id,
                "unit_price": p["price"],
                "units_in_stock": random.randint(0, 500),
                "units_on_order": random.randint(0, 120),
                "discontinued": random.random() < 0.08,
            }
        )
    return generated_products


def generate_orders(products, customers, n=100):
    _ensure_raw_dir()
    if not products or not customers:
        return []
    statuses = ["completed", "pending", "cancelled", "refunded"]
    status_weights = [60, 34, 3, 3]
    orders = []
    run_ts = datetime.now()

    for idx in range(n):
        customer = random.choice(customers)
        selected = random.sample(products, random.randint(1, min(3, len(products))))
        items = [{
            "product_id": p["id"],
            "name": p["title"],
            "category": p["category"],
            "unit_price": p["price"],
            "quantity": random.randint(1, 4),
            "discount": round(random.choice([0, 0.05, 0.1, 0.15, 0.2]), 2)
        } for p in selected]

        total = sum(i["unit_price"] * i["quantity"] for i in items)
        orders.append({
            "order_id": str(uuid.uuid4()),
            "order_date": run_ts.isoformat(),
            "status": random.choices(statuses, weights=status_weights, k=1)[0],
            "customer": {
                "customer_id": customer["id"],
                "name": f"{customer['name']['firstname']} {customer['name']['lastname']}",
                "email": customer['email'],
                "country": fake.country(),
                "region": fake.state_abbr(),
                "city":  customer["address"]["city"],
                "address": fake.street_address()
            },
            "items": items,
            "payment": {
                "method": random.choice(["credit_card", "apple_pay"]),
                "total_amount": round(total, 2),
                "currency": "USD"
            }
        })

    _write_jsonl(RAW_DIR / "orders.jsonl", orders, mode="w")

    print(f"Generated {len(orders)} new orders")
    return orders


def generate_orders_shipment(orders):
    orders_shipment = []
    days_shipment = [3, 5, 7]
    days_shipment_weights = [0.1, 0.7, 0.2]

    for order in orders:
        if order["status"] == "pending":
            shipped_date = None
        else:
            order_dt = datetime.fromisoformat(order["order_date"])
            shipped_date = (
                order_dt
                + timedelta(
                    days=random.choices(
                        days_shipment, weights=days_shipment_weights, k=1
                    )[0]
                )
            ).isoformat()
        orders_shipment.append(
            {
                "order_id": order["order_id"],
                "shipped_date": shipped_date,
                "ship_via": random.choice([1, 2, 3]),
                "ship_region": order["customer"]["region"],
                "ship_country": order["customer"]["country"],
                "ship_city": order["customer"]["city"],
                "ship_address": order["customer"]["address"],
            }
        )
    return orders_shipment


if __name__ == "__main__":
    products = fetch_products()
    users = fetch_customers()
    generate_orders(products, users)
