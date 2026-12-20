import json

from src.config import CUSTOMERS_FILE


def load_customers() -> list[dict]:
    with open(CUSTOMERS_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def find_customer_by_dni(dni: str) -> dict | None:
    customers = load_customers()

    for customer in customers:
        if customer["dni"] == dni:
            return customer

    return None