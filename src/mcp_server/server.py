from mcp.server import MCPServer

from src.mcp_server.customer_repository import (
    find_customer_by_dni
)

mcp = MCPServer(
    "BankingDemoMCP",
    version="1.0.0"
)


@mcp.tool()
def get_customer(dni: str) -> dict:
    """
    Obtiene los datos generales de un cliente por su DNI.
    """
    customer = find_customer_by_dni(dni)

    if customer is None:
        return {
            "found": False,
            "message": "Cliente no encontrado"
        }

    return {
        "found": True,
        "customer_id": customer["customer_id"],
        "name": customer["name"],
        "employment_type": customer["employment_type"],
        "employment_months": customer["employment_months"]
    }


@mcp.tool()
def get_income(dni: str) -> dict:
    """
    Consulta los ingresos mensuales de un cliente.
    """
    customer = find_customer_by_dni(dni)

    if customer is None:
        return {
            "found": False,
            "message": "Cliente no encontrado"
        }

    return {
        "found": True,
        "monthly_income": customer["monthly_income"],
        "currency": customer["currency"]
    }


@mcp.tool()
def get_debts(dni: str) -> dict:
    """
    Consulta las deudas mensuales de un cliente.
    """
    customer = find_customer_by_dni(dni)

    if customer is None:
        return {
            "found": False,
            "message": "Cliente no encontrado"
        }

    return {
        "found": True,
        "monthly_debts": customer["monthly_debts"],
        "currency": customer["currency"]
    }


if __name__ == "__main__":
    mcp.run(transport="stdio")