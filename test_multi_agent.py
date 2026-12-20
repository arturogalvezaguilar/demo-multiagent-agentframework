
import asyncio
import os
import sys

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import Agent, MCPStdioTool
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder

from src.agents.risk_agent import create_risk_agent


def print_agent_response(title, responses):
    print("\n" + "=" * 65)
    print(title)
    print("=" * 65)

    if not responses:
        print("No se recibieron respuestas para este participante.")
        return

    for index, response in enumerate(responses, start=1):
        print(f"\nRespuesta: {index}")

        messages = getattr(response, "messages", [])

        for message in messages:
            author = getattr(message, "author_name", None)
            role = getattr(message, "role", None)
            content = getattr(message, "text", None)

            print(f"\nAutor: {author}")
            print(f"Rol: {role}")

            if content:
                print("\nContenido:")
                print(content)

            # Mostrar llamadas a herramientas si existen.
            elif role == "tool":
                print("Mensaje de herramienta MCP.")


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

        # Mantener MCP activo durante toda la ejecución.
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

            # AGENTE 1: FINANCIAL AGENT
            financial_agent = Agent(
                client=client,
                name="BankingFinancialAgent",
                instructions="""
                Eres BankingFinancialAgent, especialista en recuperación
                y procesamiento de información financiera bancaria.

                Tu responsabilidad es recuperar datos mediante MCP
                y calcular indicadores financieros.

                Debes:
                1. Consultar get_customer mediante MCP.
                2. Si existe el cliente, consultar get_income.
                3. Consultar get_debts.
                4. Calcular el ratio de endeudamiento:
                   deudas / ingresos * 100.
                5. Calcular la capacidad mensual restante:
                   ingresos - deudas.
                6. Mostrar los datos recuperados y las fórmulas.
                7. Identificar los datos que no están disponibles.

                RESTRICCIONES:
                - No realices análisis de riesgo crediticio.
                - No clasifiques el riesgo del cliente.
                - No recomiendes aprobar o rechazar créditos.
                - No inventes políticas bancarias.
                - No simules respuestas de otros agentes.
                - No redactes conclusiones combinadas.
                - No ofrezcas funcionalidades no implementadas.

                Entrega únicamente los datos recuperados,
                los cálculos y las limitaciones de información.

                Tu respuesta será utilizada por el agente de riesgos.

                Responde en español.
                """,
                tools=[mcp_server]
            )

            # AGENTE 2: RISK AGENT
            risk_agent = create_risk_agent(client)

            # WORKFLOW SECUENCIAL
            workflow = SequentialBuilder(
                participants=[
                    financial_agent,
                    risk_agent
                ],
                intermediate_output_from=[
                    financial_agent
                ],
                ensure_trailing_user_turn=True
            ).build()

            prompt = """
            Realiza una evaluación financiera preliminar
            del cliente con DNI 12345678.

            El agente financiero debe consultar los datos
            mediante las herramientas MCP y calcular
            los indicadores financieros.

            Posteriormente, el agente de riesgos debe utilizar
            los resultados financieros recibidos para realizar
            su propio análisis especializado.

            No apruebes ni rechaces el crédito.
            Distingue los datos de las interpretaciones.
            """

            print("\n===== BANKING AI MULTI-AGENT =====")
            print("Iniciando orquestación...")

            print("\nSecuencia:")
            print("1. BankingFinancialAgent")
            print("2. BankingRiskAgent")

            # Ejecutar el workflow una sola vez.
            result = await workflow.run(prompt)

            print("\nWorkflow ejecutado.")
            print("Estado final:", result.get_final_state())

            # Recuperar salida intermedia del agente financiero.
            financial_outputs = result.get_intermediate_outputs()

            # Recuperar salida final del agente de riesgos.
            risk_outputs = result.get_outputs()

            # Mostrar los resultados por separado.
            print_agent_response(
                "SALIDA INTERMEDIA - FINANCIAL AGENT",
                financial_outputs
            )

            print_agent_response(
                "SALIDA FINAL - RISK AGENT",
                risk_outputs
            )

            print("\n===== MULTI-AGENT FINALIZADO =====")

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
