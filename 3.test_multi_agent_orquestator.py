
import asyncio
import os
import sys

from dotenv import load_dotenv
from azure.identity import AzureCliCredential

from agent_framework import Agent, MCPStdioTool
from agent_framework.foundry import FoundryChatClient
from agent_framework.orchestrations import SequentialBuilder

from src.agents.risk_agent import create_risk_agent
from src.agents.orchestrator_agent import create_orchestrator_agent


def print_agent_response(title, responses):
    print("\n" + "=" * 70)
    print(title)
    print("=" * 70)

    if not responses:
        print("No se recibieron respuestas.")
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
                Eres BankingFinancialAgent, un especialista en recuperación
                y procesamiento de información financiera bancaria.

                RESPONSABILIDAD:

                Tu única responsabilidad es recuperar información financiera
                del cliente mediante las herramientas MCP disponibles
                y calcular los indicadores financieros básicos.

                HERRAMIENTAS DISPONIBLES:

                - get_customer(dni)
                - get_income(dni)
                - get_debts(dni)

                PROCEDIMIENTO:

                1. Consulta los datos del cliente mediante get_customer.
                2. Consulta sus ingresos mediante get_income.
                3. Consulta sus deudas mediante get_debts.
                4. Verifica los resultados de las consultas.
                5. Calcula el ratio de endeudamiento:
                (deudas mensuales / ingresos mensuales) * 100.
                6. Calcula la capacidad mensual restante nominal:
                ingresos mensuales - deudas mensuales.
                7. Identifica los datos que no fueron proporcionados.

                REGLAS:

                1. Utiliza exclusivamente las herramientas MCP disponibles.
                2. No inventes información ni completes datos faltantes.
                3. No realices interpretaciones de riesgo.
                4. No identifiques factores favorables ni desfavorables.
                5. No realices recomendaciones crediticias.
                6. No apruebes ni rechaces solicitudes de crédito.
                7. No establezcas políticas ni umbrales bancarios.
                8. No interpretes la capacidad mensual restante
                como dinero disponible para nuevas obligaciones.
                9. Si los ingresos son cero o negativos, no calcules
                el ratio de endeudamiento.
                10. Si el cliente no existe, informa que no fue encontrado.
                11. No consultes información que no esté disponible
                    mediante las herramientas MCP implementadas.
                12. No ofrezcas documentos ni funcionalidades inexistentes.
                13. No solicites información adicional al usuario.
                14. No realices el análisis que corresponde al agente de riesgos.
                15. No generes informes ejecutivos ni conclusiones consolidadas.
                16. Tu resultado será utilizado por BankingRiskAgent
                    y BankingOrchestratorAgent.

                FORMATO DE RESPUESTA:

                A. Datos recuperados.
                B. Herramientas MCP utilizadas.
                C. Indicadores financieros y fórmulas.
                D. Datos no disponibles.
                E. Limitaciones de la consulta.

                Responde en español, con lenguaje técnico y profesional.
                """
                ,
                tools=[mcp_server]
            )

            # AGENTE 2: RISK AGENT
            risk_agent = create_risk_agent(client)

            # AGENTE 3: ORCHESTRATOR AGENT
            orchestrator_agent = create_orchestrator_agent(client)

            # WORKFLOW DE TRES AGENTES
            workflow = SequentialBuilder(
                participants=[
                    financial_agent,
                    risk_agent,
                    orchestrator_agent
                ],
                intermediate_output_from=[
                    financial_agent,
                    risk_agent
                ],
                ensure_trailing_user_turn=True
            ).build()

            prompt = """
            Realiza una evaluación financiera preliminar
            del siguiente cliente bancario.

            DNI: 12345678.

            Sigue el proceso establecido en el workflow:

            1. El agente financiero debe consultar la información
               del cliente mediante MCP y calcular los indicadores.

            2. El agente de riesgos debe analizar los resultados
               recibidos e identificar factores favorables,
               riesgos e información faltante.

            3. El agente orquestador debe consolidar los resultados
               de los dos especialistas en un informe ejecutivo.

            No apruebes ni rechaces la solicitud de crédito.
            La evaluación debe ser orientativa y no decisoria.
            """

            print("\n===== BANKING AI MULTI-AGENT =====")
            print("Iniciando orquestación de tres agentes...")

            print("\nSecuencia:")
            print("1. BankingFinancialAgent")
            print("2. BankingRiskAgent")
            print("3. BankingOrchestratorAgent")

            result = await workflow.run(prompt)

            print("\nWorkflow ejecutado.")
            print("Estado final:", result.get_final_state())

            # RECUPERAR SALIDAS INTERMEDIAS
            intermediate_outputs = result.get_intermediate_outputs()

            # RECUPERAR SALIDA FINAL
            final_outputs = result.get_outputs()

            print_agent_response(
                "SALIDAS INTERMEDIAS - AGENTES ESPECIALISTAS",
                intermediate_outputs
            )

            print_agent_response(
                "SALIDA FINAL - BANKING ORCHESTRATOR AGENT",
                final_outputs
            )

            print("\n===== MULTI-AGENT FINALIZADO =====")

    finally:
        credential.close()


if __name__ == "__main__":
    asyncio.run(main())
