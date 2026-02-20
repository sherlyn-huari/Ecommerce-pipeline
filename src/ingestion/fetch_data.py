import requests
import json
import random
from faker import Faker
from datetime import datetime

fake = Faker()


def fetch_products():
    response = requests.get("https://fakestoreapi.com/products")
    products = response.json()
    with open("data/raw/products.jsonl", "w") as f:
        for p in products:
            f.write(json.dumps(p) + "\n")
    print(f"Fetched {len(products)} products from API")
    return products

def fetch_users():
    response = requests.get("https://fakestoreapi.com/users")
    users = response.json()
    with open("data/raw/users.jsonl", "w") as f:
        for u in users:
            f.write(json.dumps(u) + "\n")
    print(f"Fetched {len(users)} users from API")
    return users

def fetch_exchange_rates():
    response = requests.get("https://open.er-api.com/v6/lastest/USD")
    rates = response.json()
    with open("data/raw/exchange_rates.jsonl", "w") as f:
        f.write(json.dumps({
            "timestamp": datetime.now().isoformat(),
            "base": "USD",
            "rates": rates["rates"]
        }) + "\n")
    print("Fetched live exchange rates")
    return rates["rates"]

def generate_orders(products, users, n=100):
    statuses = ["completed", "pending", "cancelled", "refunded"]
    orders = []

    for i in range(1, n+1):
        user = random.choice(users)
        selected = random.sample(products, random.randint(1,3))
        items = [{
            "product_id": p["id"],
            "name": p["title"],
            "category": p["category"],
            "unit_price": p["price"],
            "quantity": random.randint(1,4)
        } for p in selected]

        total = sum(i["unit_price"] * i["quantity"] for i in items)

        orders.append({
            "order_id": f"ORD_{datetime.now().strftime('%Y%m%d')}_{i:04d}",
            "order_date": datetime.now().isoformat(),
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
    with open("data/raw/orders.jsonl", "a") as f:
        for order in orders:
            f.write(json.dumps(order) + "\n")
    
    print(f"Generated {len(orders)} new orders")


if __name__ == "__main__":
    products = fetch_products()
    users = fetch_users()
    fetch_exchange_rates()
    generate_orders(products, users)