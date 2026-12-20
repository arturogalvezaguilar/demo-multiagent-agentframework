import asyncio
import sys

from agent_framework import MCPStdioTool

def print_result(label: str, result):
    print(f"\n{label}")

    for item in result:
        if getattr(item, "text", None):
            print(item.text)
        else:
            print(item)

async def main():

    print("Iniciando conexión con BankingDemoMCP...")

    mcp_tool = MCPStdioTool(
        name="banking_demo",
        command=sys.executable,
        args=[
            "-m",
            "src.mcp_server.server"
        ],
        description="Herramientas de consulta bancaria"
    )

    async with mcp_tool:

        print("\nConexión MCP establecida.")

        print("\nHerramientas disponibles:")

        for function in mcp_tool.functions:
            print("-", function.name)

        print("\n1. Consultando cliente...")

        customer = await mcp_tool.call_tool(
            "get_customer",
            dni="12345678"
        )

        print_result("Datos del cliente:", customer)

        print("\n2. Consultando ingresos...")

        income = await mcp_tool.call_tool(
            "get_income",
            dni="12345678"
        )

        print_result("Ingresos:", income)

        print("\n3. Consultando deudas...")

        debts = await mcp_tool.call_tool(
            "get_debts",
            dni="12345678"
        )

        print_result("Deudas:", debts)

        print("\nPrueba MCP finalizada.")


if __name__ == "__main__":
    asyncio.run(main())