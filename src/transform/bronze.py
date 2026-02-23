from src.utils.helpers import RAW_DIR, BRONZE_DIR, append_run_metadata, ensure_dirs, read_jsonl, write_jsonl


RAW_TO_BRONZE = {
    "products.jsonl": "products_bronze.jsonl",
    "users.jsonl": "users_bronze.jsonl",
    "orders.jsonl": "orders_bronze.jsonl",
    "exchange_rates.jsonl": "exchange_rates_bronze.jsonl",
}


def run_bronze() -> dict:
    ensure_dirs()
    summary = {}

    for raw_name, bronze_name in RAW_TO_BRONZE.items():
        source_path = RAW_DIR / raw_name
        rows = read_jsonl(source_path)
        enriched = list(append_run_metadata(rows, raw_name))
        write_jsonl(BRONZE_DIR / bronze_name, enriched)
        summary[bronze_name] = len(enriched)

    return summary


if __name__ == "__main__":
    print(run_bronze())
