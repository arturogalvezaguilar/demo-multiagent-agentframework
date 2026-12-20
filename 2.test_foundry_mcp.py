
import asyncio
import os
import sys

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import Agent, MCPStdioTool
from agent_framework.foundry import FoundryChatClient


async def main():

    load_dotenv()

    endpoint = os.getenv("FOUNDRY_PROJECT_ENDPOINT")
    deployment = os.getenv("FOUNDRY_MODEL")

    if not endpoint or not deployment:
        raise ValueError(
            "Faltan FOUNDRY_PROJECT_ENDPOINT o FOUNDRY_MODEL en .env"
        )

    credential = AzureCliCredential()

    try:
        client = FoundryChatClient(
            project_endpoint=endpoint,
            model=deployment,
            credential=credential
        )

        instructions = """
        Eres un agente financiero bancario especializado
        en evaluación preliminar de solicitudes de crédito.

        Debes utilizar las herramientas MCP disponibles para
        recuperar la información del cliente.

        Reglas:
        1. Primero consulta get_customer.
        2. Si el cliente existe, consulta get_income.
        3. Consulta get_debts.
        4. No inventes información.
        5. Calcula el ratio de endeudamiento:
           deudas mensuales / ingresos mensuales * 100.
        6. Calcula la diferencia entre ingresos y deudas.
        7. Explica los resultados en español.
        8. No apruebes ni rechaces créditos.
        9. Presenta únicamente una evaluación preliminar.
        10. No ofrezcas funcionalidades que no estén implementadas.
        11. No afirmes que puedes generar archivos PDF.
        12. No solicites información adicional si no es necesaria
            para responder la solicitud actual.
        13. Distingue los datos recuperados de las inferencias.

        Si el cliente no existe, no continúes con el análisis.
        """

        agent = Agent(
            client=client,
            name="BankingFinancialAgent",
            instructions=instructions
        )

        async with MCPStdioTool(
            name="BankingDemoMCP",
            command=sys.executable,
            args=["-m", "src.mcp_server.server"],
            description="Consulta de información bancaria ficticia"
        ) as mcp_server:

            print("\nConexión MCP establecida.")
            print("Herramientas disponibles:")

            for function in mcp_server.functions:
                print("-", function.name)

            prompt = """
            Realiza una evaluación financiera preliminar
            del cliente con DNI 12345678.

            Consulta sus datos mediante las herramientas MCP.
            Explica los ingresos, las deudas, el ratio de
            endeudamiento y la capacidad mensual restante.
            """

            print("\nEnviando solicitud a GPT-5 mini...\n")

            response = await agent.run(
                prompt,
                tools=mcp_server
            )

            print("\n===== RESPUESTA DEL AGENTE =====\n")
            print(response.text)

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
