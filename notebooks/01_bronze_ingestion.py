from src.ingestion.fetch_data import fetch_exchange_rates, fetch_products, fetch_users, generate_orders
from src.transform.bronze import run_bronze


if __name__ == "__main__":
    products = fetch_products()
    users = fetch_users()
    fetch_exchange_rates()
    generate_orders(products, users, n=100)
    print(run_bronze())
